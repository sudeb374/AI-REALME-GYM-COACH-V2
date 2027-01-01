import socket

_original_getaddrinfo = socket.getaddrinfo

def _ipv4_preferred(host, port, family=0, *args, **kwargs):
    if family == 0 and host and ":" not in str(host):
        try:
            return _original_getaddrinfo(host, port, socket.AF_INET, *args, **kwargs)
        except socket.gaierror:
            pass
    return _original_getaddrinfo(host, port, family, *args, **kwargs)

socket.getaddrinfo = _ipv4_preferred


import os
import time
from collections import deque
from concurrent.futures import ThreadPoolExecutor

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from groq import Groq
from streamlit_webrtc import webrtc_streamer, WebRtcMode

load_dotenv()

from services.auth.login_wall import render_login_wall
from services.state.session_defaults import initial_session_defaults, reset_workout_session_state
from services.config.workout_config import EXERCISE_OPTIONS
from services.ui.style_loader import load_css, inject_local_font, inject_webrtc_styles
from services.persistence.exercise_repository import init_db, get_users_exercises
from services.vision.exercise_video_processor import VideoProcessorClass
from services.tracking.metrics import sync_metrics_update
from services.coaching.llm import LLMCoach
from services.coaching.tts import TextToSpeech, detect_audio_format
from services.coaching.voice_pipeline import VoicePipeline
# 1111111111111111111111111111111111111111

from services.ui.landing_page import render_landing_page

# 1111111111111111111111111111111111111111

# 1111111111111111111111111111111111111111
# FIX-48: Run existing VoicePipeline on ONE background worker.
# All adapter methods except _generate run on the Streamlit script thread.
# metrics.py can keep calling process_event() without waiting for Groq/gTTS.

class AsyncVoicePipeline:
    _gym_async_voice = True
    MAJOR_EVENTS = {
        "workout_started",
        "set_completed",
        "workout_completed"
    }

    def __init__(self, pipeline):
        self.pipeline = pipeline
        self.executor = ThreadPoolExecutor(
            max_workers=1,
            thread_name_prefix="gym-coach"
        )
        self.pending = deque()
        self.future = None
        self.current_event = None
        self.closing = False
        self.closed = False
        self.last_attempt = 0.0

    def _generate(self, event, exercise, metrics):
        # No st.* or Session State access in this worker.

        started = time.monotonic()

        print(f"[Coach] Generating {event}", flush=True)

        result = self.pipeline.process_event(
            event,
            exercise,
            metrics
        )

        if result:
            audio, text = result

            print(
                f"[Coach] {event}: "
                f"{len(audio or b'')} bytes; "
                f"{time.monotonic() - started:.2f}s",
                flush=True
            )

        return result

    def _submit_next(self):

        if (
            self.closed
            or self.future is not None
            or not self.pending
        ):
            return

        event, exercise, metrics = self.pending.popleft()

        self.current_event = event

        self.future = self.executor.submit(
            self._generate,
            event,
            exercise,
            metrics
        )

    def process_event(self, event, exercise, metrics):

        if self.closed or self.closing:
            return None

        item = (
            event,
            exercise,
            dict(metrics or {})
        )

        if event == "workout_completed":

            # Closing feedback supersedes outdated corrections.
            self.closing = True
            self.pending.clear()
            self.pending.append(item)

        elif event in self.MAJOR_EVENTS:

            self.pending.append(item)

        else:

            # Never accumulate frame-by-frame coaching requests.
            now = time.monotonic()

            if (
                self.future is not None
                or self.pending
                or now - self.last_attempt < 0.5
            ):
                return None

            self.last_attempt = now
            self.pending.append(item)

        self._submit_next()

        # Preserve the existing metrics.py caller contract.
        return None

    def poll(self):

        result = None

        if self.future is not None and self.future.done():

            event = self.current_event

            try:

                value = self.future.result()

                # Do not display an old correction after End Workout.
                if value and (
                    not self.closing
                    or event == "workout_completed"
                ):
                    result = value

            except Exception as error:

                print(
                    f"[Coach] Worker failed: "
                    f"{type(error).__name__}: {error}",
                    flush=True
                )

            finally:

                self.future = None
                self.current_event = None

        self._submit_next()

        if (
            self.closing
            and self.future is None
            and not self.pending
        ):
            self.close()

        return result

    def has_work(self):

        return not self.closed and (
            self.future is not None
            or bool(self.pending)
        )

    def close(self):

        if not self.closed:

            self.closed = True
            self.pending.clear()

            # Running network calls may finish,
            # but their results are discarded.
            self.executor.shutdown(
                wait=False,
                cancel_futures=True
            )


# END FIX-48
# 1111111111111111111111111111111111111111


# 2222222222222222222222222222222222222222
# FIX-49: Keep workout transitions free of network calls.

def dispose_voice():

    worker = st.session_state.pop(
        "voice_pipeline",
        None
    )

    if getattr(worker, "_gym_async_voice", False):
        worker.close()


def handle_start_workout():

    exercise = st.session_state.get(
        "plan_exercise",
        "Squats"
    )

    sets = int(
        st.session_state.get("plan_sets", 3)
    )

    reps = int(
        st.session_state.get("plan_reps", 10)
    )

    if sets < 1 or reps < 1:
        return

    dispose_voice()

    reset_workout_session_state()

    st.session_state.exercise_type = exercise
    st.session_state.target_sets = sets
    st.session_state.reps_per_set = reps

    st.session_state.workout_started = True

    st.session_state.set_cycle_started_at = time.time()

    st.session_state.workout_session_id = (
        st.session_state.get("workout_session_id", 0) + 1
    )

    st.session_state.pending_coach_event = (
        "workout_started",
        exercise
    )

    st.session_state.voice_status = ""


def handle_end_workout():

    if not st.session_state.get("workout_started", False):
        return

    st.session_state.workout_started = False

    st.session_state.audio_to_play = None
    st.session_state.coach_feedback = ""

    st.session_state.pending_coach_event = (
        "workout_completed",
        st.session_state.get("exercise_type", "Squats")
    )


def handle_logout():

    dispose_voice()

    st.session_state.workout_started = False

    reset_workout_session_state()

    st.session_state.target_sets = 0
    st.session_state.reps_per_set = 0

    st.session_state.pending_coach_event = None
    st.session_state.voice_status = ""

    for key in (
        "user_id",
        "username",
        "exercise_type"
    ):
        st.session_state.pop(key, None)

    # Do not delete WebRTC component/context keys
    # or clear Session State.


@st.cache_resource(show_spinner=False)
def _warmup_pose_landmarker():
    """Warm up MediaPipe PoseLandmarker once per process so WebRTC offer handshake stays fast."""
    try:
        from mediapipe.tasks import python as mp_python
        from mediapipe.tasks.python import vision as mp_vision

        model_path = os.path.join(os.getcwd(), "ml_models", "pose_landmarker_full.task")
        options = mp_vision.PoseLandmarkerOptions(
            base_options=mp_python.BaseOptions(model_asset_path=model_path),
            running_mode=mp_vision.RunningMode.VIDEO,
            min_pose_detection_confidence=0.7,
            min_pose_presence_confidence=0.7,
            min_tracking_confidence=0.7,
            output_segmentation_masks=False,
        )
        landmarker = mp_vision.PoseLandmarker.create_from_options(options)
        landmarker.close()
        return True
    except Exception as error:
        print(f"[Vision] Warmup skipped: {type(error).__name__}", flush=True)
        return False


def _read_config_value(key):
    """Read a non-empty config value from environment variables or Streamlit secrets."""
    value = os.environ.get(key, "")
    if value:
        return value
    try:
        return str(st.secrets.get(key, "") or "")
    except Exception:
        return ""


@st.cache_data(ttl=1800, show_spinner=False)
def _fetch_metered_ice_servers(domain, api_key):
    """Fetch dynamic ICE/TURN servers from Metered.ca without exposing credentials."""
    import json
    import urllib.parse
    import urllib.request

    clean_domain = domain.replace("https://", "").replace("http://", "").strip("/")
    query = urllib.parse.urlencode({"apiKey": api_key})
    url = f"https://{clean_domain}/api/v1/turn/credentials?{query}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=5) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        return data if isinstance(data, list) else []


def _get_rtc_configuration():
    """Build WebRTC ICE servers supporting Metered TURN, custom TURN, Twilio/HF, and multi-STUN."""
    ice_servers = []

    metered_domain = _read_config_value("METERED_DOMAIN")
    metered_key = _read_config_value("METERED_API_KEY")
    if metered_domain and metered_key:
        try:
            metered_servers = _fetch_metered_ice_servers(metered_domain, metered_key)
            if metered_servers:
                ice_servers.extend(metered_servers)
        except Exception as error:
            print(f"[WebRTC] Metered TURN lookup failed: {type(error).__name__}", flush=True)

    turn_url = _read_config_value("TURN_SERVER_URL")
    turn_username = _read_config_value("TURN_USERNAME")
    turn_password = _read_config_value("TURN_PASSWORD")
    if turn_url and turn_username and turn_password:
        ice_servers.append(
            {
                "urls": [u.strip() for u in turn_url.split(",") if u.strip()],
                "username": turn_username,
                "credential": turn_password,
            }
        )

    for env_key in ("TWILIO_ACCOUNT_SID", "TWILIO_AUTH_TOKEN", "HF_TOKEN"):
        if not os.environ.get(env_key):
            secret_val = _read_config_value(env_key)
            if secret_val:
                os.environ[env_key] = secret_val

    if os.environ.get("HF_TOKEN") or (
        os.environ.get("TWILIO_ACCOUNT_SID") and os.environ.get("TWILIO_AUTH_TOKEN")
    ):
        try:
            from streamlit_webrtc.credentials import get_available_ice_servers

            available = get_available_ice_servers()
            if available:
                ice_servers.extend(available)
        except Exception as error:
            print(f"[WebRTC] TURN lookup fallback: {type(error).__name__}", flush=True)

    try:
        _original_getaddrinfo("stun.l.google.com", 19302, socket.AF_INET, socket.SOCK_DGRAM)
        ice_servers.append(
            {
                "urls": [
                    "stun:stun.l.google.com:19302",
                    "stun:stun1.l.google.com:19302",
                    "stun:stun.cloudflare.com:3478",
                ]
            }
        )
    except OSError:
        pass

    return {"iceServers": ice_servers}


def prepare_voice():

    if getattr(
        st.session_state.get("voice_pipeline"),
        "_gym_async_voice",
        False
    ):
        return

    # Do not retry every polling tick.
    # New workouts retry initialization.

    if (
        not st.session_state.get("workout_started")
        and not st.session_state.get("pending_coach_event")
    ):
        return

    try:

        api_key = os.environ.get("GROQ_API_KEY", "")

        if not api_key:
            try:
                api_key = st.secrets.get("GROQ_API_KEY", "")
            except Exception:
                api_key = ""

        client = Groq(api_key=api_key) if api_key else None

        pipeline = VoicePipeline(
            LLMCoach(client) if client else LLMCoach(type("OfflineClient", (), {})()),
            TextToSpeech()
        )

        st.session_state.voice_pipeline = AsyncVoicePipeline(
            pipeline
        )

        st.session_state.voice_status = ""

    except Exception as error:

        st.session_state.voice_pipeline = None

        st.session_state.voice_status = (
            "Voice initialization failed. "
            "Check GROQ_API_KEY and terminal."
        )

        print(
            f"[Coach] Initialization failed: "
            f"{type(error).__name__}",
            flush=True
        )


# END FIX-49
# 2222222222222222222222222222222222222222


# 3333333333333333333333333333333333333333
# FIX-50: Render progress using original metric labels
# and latest state.

def render_sidebar_metrics(slot):

    active = st.session_state.get(
        "workout_started",
        False
    )

    complete = st.session_state.get(
        "workout_completed",
        False
    )

    if not active and not complete:

        slot.empty()
        return

    exercise = st.session_state.get("exercise_type")

    reps_per_set = st.session_state.get(
        "reps_per_set",
        0
    )

    target_sets = st.session_state.get(
        "target_sets",
        0
    )

    state = st.session_state

    with slot.container():

        st.divider()

        st.subheader("Progress")

        if complete:
            st.success("Workout Completed!")

        st.metric(
            "Total Reps",
            f"{state.get('reps', 0)} / "
            f"{target_sets * reps_per_set}"
        )

        st.metric(
            "Current Set Reps",
            f"{state.get('current_set_reps', 0)} / "
            f"{reps_per_set}"
        )

        st.metric(
            "Sets Completed",
            f"{state.get('sets_completed', 0)} / "
            f"{target_sets}"
        )

        st.divider()

        if exercise == "Squats":

            st.subheader("Squat Metrics")

            st.metric(
                "Knee Angle",
                f"{state.knee_angle}°"
            )

            st.metric(
                "Back Angle",
                f"{state.back_angle}°"
            )

            st.metric(
                "Depth Status",
                state.depth_status
            )

        elif exercise == "Push-ups":

            st.subheader("Push-up Metrics")

            st.metric(
                "Elbow Angle",
                f"{state.elbow_angle}°"
            )

            st.metric(
                "Body Alignment",
                state.body_alignment
            )

            st.metric(
                "Hip Position",
                state.hip_status
            )

        elif exercise == "Biceps Curls (Dumbbell)":

            st.subheader("Curl Metrics")

            st.metric(
                "Elbow Angle",
                f"{state.elbow_angle}°"
            )

            st.metric(
                "Shoulder Stability",
                state.shoulder_status
            )

            st.metric(
                "Swing Detection",
                state.swing_status
            )

        elif exercise == "Shoulder Press":

            st.subheader("Shoulder Press Metrics")

            st.metric(
                "Elbow Angle",
                f"{state.elbow_angle}°"
            )

            st.metric(
                "Arm Extension",
                state.extension_status
            )

            st.metric(
                "Back Arch",
                state.back_arch_status
            )

        elif exercise == "Lunges":

            st.subheader("Lunge Metrics")

            st.metric(
                "Front Knee Angle",
                f"{state.front_knee_angle}°"
            )

            st.metric(
                "Torso Angle",
                f"{state.torso_angle}°"
            )

            st.metric(
                "Balance Status",
                state.balance_status
            )


def render_history(slot):

    user_id = st.session_state.get("user_id")

    if not isinstance(user_id, int):
        return

    # Only refresh after a newly saved set
    # or a full app render.

    history_rows = get_users_exercises(user_id)

    arr = [
        {
            "Exercise": row['exercise_name'],
            "Reps": row['reps'],
            "Sets": row['sets'],
            "Time (sec)": row['time'],
            "Date": row['created_at']
        }
        for row in history_rows
    ]

    df = pd.DataFrame(arr)

    if df.empty:

        slot.info("No workout history found.")
        return

    df["Date"] = pd.to_datetime(
        df["Date"]
    ).dt.date

    agg_df = df.groupby(
        ["Exercise", "Date"]
    ).agg({
        "Reps": 'sum',
        "Sets": 'sum',
        "Time (sec)": 'sum'
    }).reset_index()

    agg_df.index += 1

    slot.table(
        agg_df,
        border="horizontal"
    )


# END FIX-50
# 3333333333333333333333333333333333333333


def main():

    st.set_page_config(
        page_icon="🏋️‍♀️",
        page_title="AI Real-time GYM Coach",
        initial_sidebar_state="expanded",
        layout="centered"
    )

    load_css(
        os.path.join(
            os.getcwd(),
            "static",
            "style.css"
        )
    )

    inject_local_font(
        os.path.join(
            os.getcwd(),
            "static",
            "AdobeClean.otf"
        ),
        "AdobeClean"
    )

    init_db()

    # 2222222222222222222222222222222222222222

    if st.session_state.get("user_id") is None:

        if not st.session_state.get("landing_seen", False):
            render_landing_page()
            return
    if not render_login_wall():
        return

    initial_session_defaults()

    st.session_state.setdefault(
        "workout_session_id",
        0
    )

    st.session_state.setdefault(
        "pending_coach_event",
        None
    )

    st.session_state.setdefault(
        "voice_status",
        ""
    )

    workout_started = st.session_state.get(
        "workout_started",
        False
    )

    webrtc_key = f"exercise-analysis-{st.session_state.workout_session_id}"
    existing_ctx = st.session_state.get(webrtc_key) if workout_started else None
    sidebar_stream_playing = bool(
        existing_ctx
        and getattr(existing_ctx, "state", None)
        and existing_ctx.state.playing
    )

    prepare_voice()

    # 4444444444444444444444444444444444444444
    # FIX-51: Keep sidebar controls and camera
    # outside the polling fragment.

    with st.sidebar:

        st.title("🏋️‍♂️ Apna AI Coach")

        if st.session_state.get("username"):

            st.caption(
                f"👤 Login as {st.session_state.username}"
            )

            st.button(
                "Log out",
                key="logout_btn",
                width="stretch",
                on_click=handle_logout
            )

        st.divider()

        st.subheader("Workout Plan")

        if not workout_started:

            # Normalize old zero values before creating inputs.

            for key, default in (
                ("plan_sets", 3),
                ("plan_reps", 10)
            ):

                st.session_state[key] = max(
                    1,
                    min(
                        50,
                        int(
                            st.session_state.get(key, default)
                            or default
                        )
                    )
                )

            st.selectbox(
                "Exercise",
                options=EXERCISE_OPTIONS,
                key="plan_exercise"
            )

            st.number_input(
                "Sets",
                min_value=1,
                max_value=50,
                key="plan_sets",
                step=1
            )

            st.number_input(
                "Reps per Set",
                min_value=1,
                max_value=50,
                key="plan_reps",
                step=1
            )

            st.markdown("")

            st.button(
                "Start Workout",
                width="stretch",
                key="start_session_button",
                on_click=handle_start_workout
            )

        else:

            # Preserve the plan when its widgets
            # are temporarily not rendered.

            for key in (
                "plan_exercise",
                "plan_sets",
                "plan_reps"
            ):
                st.session_state[key] = st.session_state[key]

            exercise = st.session_state.get(
                "exercise_type"
            )

            sets = st.session_state.get(
                "target_sets"
            )

            reps = st.session_state.get(
                "reps_per_set"
            )

            st.info(
                f"**{exercise}** -- {sets} Sets / {reps} Reps"
            )

            st.button(
                "End Workout",
                key="end_session_button",
                width="stretch",
                on_click=handle_end_workout
            )

        if st.session_state.voice_status:

            st.warning(
                st.session_state.voice_status
            )

        @st.fragment(
            run_every=0.5 if sidebar_stream_playing else None
        )
        def poll_sidebar_metrics():
            render_sidebar_metrics(st.empty())

        poll_sidebar_metrics()

    st.title("AI Real-time GYM Coach")

    st.markdown(
        "#### Real-time pose detection with proactive AI voice coaching"
    )

    # Deliberately visible native player during this test,
    # with manual Play fallback.
    #
    # Do not call the old autoplay_audio():
    # it injects display:none on stAudio.

    feedback_slot = st.empty()

    audio_slot = st.empty()

    context = None

    if not workout_started:

        st.html(
            """
            <style>

            @keyframes plan-card-glow {
                0%, 100% {
                    box-shadow: 0 0 24px rgba(0, 212, 255, 0.15);
                }
                50% {
                    box-shadow: 0 0 40px rgba(123, 97, 255, 0.3);
                }
            }

            @keyframes plan-card-bounce {
                0%, 100% {
                    transform: translateY(0);
                }
                50% {
                    transform: translateY(-6px);
                }
            }

            .plan-placeholder {
                position: relative;
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 16px;
                padding: 56px 32px;
                text-align: center;
                color: #9aa0ac;
                margin-top: 32px;
                margin-bottom: 32px;

                background: linear-gradient(
                    180deg,
                    rgba(0,212,255,0.05),
                    rgba(123,97,255,0.05)
                );

                animation: plan-card-glow 3s ease-in-out infinite;
            }

            .plan-placeholder::before {
                content: "";
                position: absolute;
                inset: 0;
                border-radius: 16px;
                padding: 1.5px;

                background: linear-gradient(
                    135deg,
                    #00D4FF,
                    #7B61FF
                );

                -webkit-mask:
                    linear-gradient(#fff 0 0) content-box,
                    linear-gradient(#fff 0 0);

                -webkit-mask-composite: xor;
                mask-composite: exclude;
                opacity: 0.35;
                pointer-events: none;
            }

            .plan-placeholder .hand-icon {
                display: inline-block;
                animation: plan-card-bounce 1.8s ease-in-out infinite;
            }

            .plan-placeholder h2 {
                color: #e6e8ec;
                margin-bottom: 10px;
                font-weight: 700;
            }

            .plan-placeholder p {
                font-size: 1.05rem;
            }

            .plan-placeholder strong {

                background: linear-gradient(
                    135deg,
                    #00D4FF,
                    #7B61FF
                );

                -webkit-background-clip: text;
                background-clip: text;
                color: transparent;
            }

            </style>

            <div class="plan-placeholder">

                <h2>
                    <span class="hand-icon">👈</span>
                    Set your workout plan
                </h2>

                <p>
                    Choose your exercise, sets and reps in the sidebar,<br>
                    then click <strong>Start Workout</strong> to activate the camera and AI coach.
                </p>

            </div>
            """
        )

    else:

        _warmup_pose_landmarker()

        context = webrtc_streamer(

            key=f"exercise-analysis-{st.session_state.workout_session_id}",

            mode=WebRtcMode.SENDRECV,

            video_processor_factory=VideoProcessorClass,

            rtc_configuration=_get_rtc_configuration(),

            media_stream_constraints={
                "video": True,
                "audio": False
            },

            async_processing=True
        )

        is_playing = bool(
            context and getattr(context, "state", None) and context.state.playing
        )
        is_signalling = bool(
            context and getattr(context, "state", None) and context.state.signalling
        )
        if not is_playing and not is_signalling:
            inject_webrtc_styles()

    # END FIX-51
    # 4444444444444444444444444444444444444444

    st.divider()

    st.markdown("#### Workout History")

    history_slot = st.empty()

    render_history(history_slot)

    last_rendered_sets = st.session_state.get(
        "last_saved_sets_completed",
        0
    )

    # 5555555555555555555555555555555555555555
    # FIX-52: Poll ONLY metrics and coaching results,
    # never the WebRTC component.
    #
    # Placeholders are outside the fragment
    # and replaced, not appended to.

    worker = st.session_state.get("voice_pipeline")

    pending = st.session_state.pop(
        "pending_coach_event",
        None
    )

    if pending and worker is not None:

        if pending[0] == "workout_started":
            # Generate the initial cue synchronously inside the Start click gesture
            # so browser autoplay has an active gesture and audio mounts immediately.
            try:
                start_res = worker.pipeline.process_event(
                    pending[0],
                    pending[1],
                    {}
                )
                if start_res:
                    audio, text = start_res
                    st.session_state.audio_to_play = audio
                    st.session_state.coach_feedback = text
            except Exception as error:
                print(
                    f"[Coach] Start voice failed: {type(error).__name__}",
                    flush=True
                )
        else:
            worker.process_event(
                pending[0],
                pending[1],
                {}
            )

    if st.session_state.get("coach_feedback"):

        feedback_slot.success(
            f"🤖 **Coach:** {st.session_state.coach_feedback}"
        )

    if st.session_state.get("audio_to_play"):

        audio_bytes = st.session_state.audio_to_play
        audio_slot.audio(
            audio_bytes,
            format=detect_audio_format(audio_bytes),
            autoplay=True
        )

    is_playing = bool(
        context and getattr(context, "state", None) and context.state.playing
    )
    is_signalling = bool(
        context and getattr(context, "state", None) and context.state.signalling
    )

    poll_interval = (
        0.5
        if (
            is_playing
            or (not is_signalling and worker and worker.has_work())
        )
        else None
    )

    @st.fragment(run_every=poll_interval)
    def poll_live_updates():

        nonlocal last_rendered_sets

        active = st.session_state.get(
            "workout_started",
            False
        )

        worker = st.session_state.get("voice_pipeline")

        if active and context is not None:

            try:

                # VoicePipeline adapter returns immediately;
                # no Groq/gTTS wait here.

                sync_metrics_update(context)

            except Exception as error:

                print(
                    f"[Metrics] {type(error).__name__}: {error}",
                    flush=True
                )

                st.error(
                    "Live metrics update failed. "
                    "See terminal for details."
                )

        saved_sets = st.session_state.get(
            "last_saved_sets_completed",
            0
        )

        if saved_sets != last_rendered_sets:

            render_history(history_slot)

            last_rendered_sets = saved_sets

            print(
                f"[Metrics] Reps={st.session_state.get('reps', 0)}, "
                f"sets={saved_sets}",
                flush=True
            )

        if worker is not None:

            result = worker.poll()

            if result is not None:

                audio, text = result

                st.session_state.audio_to_play = audio
                st.session_state.coach_feedback = text

                if text:

                    feedback_slot.success(
                        f"🤖 **Coach:** {text}"
                    )

                if audio:

                    # Render only NEW audio.
                    # Keep player mounted on other ticks.

                    audio_slot.audio(
                        audio,
                        format=detect_audio_format(audio),
                        autoplay=True
                    )

                else:

                    audio_slot.empty()

                    print(
                        "[Coach] Text available but TTS returned no audio",
                        flush=True
                    )

        # Transition out of active UI after publishing/preserving completion state.
        if (
            active
            and not st.session_state.get("workout_started", False)
        ):
            st.rerun()

    poll_live_updates()

    # END FIX-52
    # 5555555555555555555555555555555555555555


if __name__ == "__main__":
    main()