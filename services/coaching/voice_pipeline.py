# import time
# import streamlit as st


# class VoicePipeline:
#     def __init__(self, llm, tts):
#         self.llm = llm
#         self.tts = tts
#         self.last_spoken_at = 0

#     def _find_form_issue(self, exercise, metrics):
#         if "issue" in metrics:
#             return metrics["issue"]

#         if exercise == "Squats":
#             depth = metrics.get("depth_status", "")
#             back_angle = metrics.get("back_angle", 180)
            
#             if depth == "TOO HIGH":
#                 return "The user's squat is not deep enough — knees are not bending sufficiently."

#             if isinstance(back_angle, (int, float)) and back_angle < 130:
#                 return "The user is leaning too far forward during the squat."

#         elif exercise == "Push-ups":
#             alignment = metrics.get("body_alignment", "")
#             hip_status = metrics.get("hip_status", "")
            
#             if alignment == "Poor Form":
#                 return "The user's body is not straight during the push-up."

#             if hip_status == "SAGGING":
#                 return "The user's hips are sagging down during the push-up."

#             if hip_status == "PIKED UP":
#                 return "The user's hips are too high — lower them to form a straight line."

#         elif exercise == "Biceps Curls (Dumbbell)":
#             swing = metrics.get("swing_status", "")
#             shoulder = metrics.get("shoulder_status", "")
            
#             if swing == "SWINGING":
#                 return "The user is swinging their torso during the curl — keep the body still."

#             if shoulder == "ELBOW DRIFTING":
#                 return "The user's elbow is drifting away from their side during the curl."

#         elif exercise == "Shoulder Press":
#             back_arch = metrics.get("back_arch_status", "")
#             extension = metrics.get("extension_status", "")
            
#             if back_arch == "Excessive Arch":
#                 return "The user is arching their lower back excessively during the press."

#             if back_arch == "Slight Arch":
#                 return "Slight back arch detected — encourage the user to brace their core."

#         elif exercise == "Lunges":
#             balance = metrics.get("balance_status", "")
            
#             if balance == "OFF BALANCE":
#                 return "The user is losing balance during the lunge — feet should be hip-width apart."

#         return None

#     def process_event(self, event, exercise, metrics):
#         issue = self._find_form_issue(exercise, metrics)

#         now = time.time()

#         is_major_issue = event in ["workout_started", "set_completed", "workout_completed"]

#         if not is_major_issue:
#             if not issue:
#                 return None
            
#             if now - self.last_spoken_at < 5:
#                 return None
            
#         text = self.llm.give_feedback(event, issue)
#         voice = self.tts.speak(text)

#         self.last_spoken_at = now

#         return voice, text
    

# def autoplay_audio(audio_bytes):
#     if not audio_bytes:
#         return
    
#     st.markdown("<style>[data-testid='stAudio'] {display: none;}</style>", unsafe_allow_html=True)
    
#     st.audio(audio_bytes, format="audio/mp3", autoplay=True)





import time
import streamlit as st


class VoicePipeline:
    def __init__(self, llm, tts):
        self.llm = llm
        self.tts = tts
        self.last_spoken_at = 0

        # 1111111111111111111111111111111111111111
        # FIX-15: Separate cooldowns for corrections
        # and motivational feedback

        self.form_cooldown = 5
        self.encouragement_cooldown = 15

        # END FIX-15
        # 1111111111111111111111111111111111111111

    # 1111111111111111111111111111111111111111
    # FIX-16: Reset coaching state for a new workout

    def reset(self):
        self.last_spoken_at = 0
        self.llm.history.clear()

    # END FIX-16
    # 1111111111111111111111111111111111111111

    def _find_form_issue(self, exercise, metrics):
        if "issue" in metrics:
            return metrics["issue"]

        if exercise == "Squats":
            depth = metrics.get("depth_status", "")
            back_angle = metrics.get("back_angle", 180)

            if depth == "TOO HIGH":
                return "The user's squat is not deep enough — knees are not bending sufficiently."

            # 1111111111111111111111111111111111111111
            # FIX-17: Ignore invalid or uninitialized back angle

            if (
                isinstance(back_angle, (int, float))
                and 0 < back_angle < 130
            ):
                return "The user is leaning too far forward during the squat."

            # END FIX-17
            # 1111111111111111111111111111111111111111

        elif exercise == "Push-ups":
            alignment = metrics.get("body_alignment", "")
            hip_status = metrics.get("hip_status", "")

            if alignment == "Poor Form":
                return "The user's body is not straight during the push-up."

            if hip_status == "SAGGING":
                return "The user's hips are sagging down during the push-up."

            if hip_status == "PIKED UP":
                return "The user's hips are too high — lower them to form a straight line."

        elif exercise == "Biceps Curls (Dumbbell)":
            swing = metrics.get("swing_status", "")
            shoulder = metrics.get("shoulder_status", "")

            if swing == "SWINGING":
                return "The user is swinging their torso during the curl — keep the body still."

            if shoulder == "ELBOW DRIFTING":
                return "The user's elbow is drifting away from their side during the curl."

        elif exercise == "Shoulder Press":
            back_arch = metrics.get("back_arch_status", "")
            extension = metrics.get("extension_status", "")

            if back_arch == "Excessive Arch":
                return "The user is arching their lower back excessively during the press."

            if back_arch == "Slight Arch":
                return "Slight back arch detected — encourage the user to brace their core."

        elif exercise == "Lunges":
            balance = metrics.get("balance_status", "")

            if balance == "OFF BALANCE":
                return "The user is losing balance during the lunge — feet should be hip-width apart."

        return None

    # 1111111111111111111111111111111111111111
    # FIX-18: Fallback feedback if Groq fails
    # Used only when AI-generated feedback is unavailable

    def _fallback_feedback(self, event, issue):
        if event == "workout_started":
            return "Let's start strong, stay focused, and make every repetition count!"

        if event == "set_completed":
            return "Excellent work completing that set! Keep your energy and focus strong."

        if event == "workout_completed":
            return "Great work today! Take a moment to recover and celebrate your progress."

        if event == "no_pose_detected":
            return "Please step into the camera frame so I can guide your workout."

        if issue:
            return "Pause briefly, check your posture, and continue with controlled, comfortable movement."

        return "Keep going, maintain your form, and make every repetition count!"

    # END FIX-18
    # 1111111111111111111111111111111111111111

    def process_event(self, event, exercise, metrics):

        # FIX-19: Correct event handling and cooldown logic

        metrics = metrics or {}

        now = time.monotonic()

        is_major_issue = event in [
            "workout_started",
            "set_completed",
            "workout_completed"
        ]

        if is_major_issue:
            issue = None
        else:
            issue = self._find_form_issue(exercise, metrics)

        if event == "no_pose_detected":
            issue = "No pose detected! Please step into the camera frame."

        if not is_major_issue:

            if issue:
                cooldown = self.form_cooldown

            else:
                if event != "ongoing_form_check":
                    return None

                if not metrics.get("pose_detected", False):
                    return None

                if (metrics.get("reps", 0) or 0) <= 0:
                    return None

                cooldown = self.encouragement_cooldown

            if now - self.last_spoken_at < cooldown:
                return None

        # END FIX-19

        # FIX-20: Safely handle LLM and TTS generation failures

        # 1111111111111111111111111111111111111111
        # Measure LLM generation time

        llm_start = time.monotonic()

        print(f"[LLM] Started: {event}", flush=True)

        try:
            text = self.llm.give_feedback(event, issue)

        except Exception as error:
            print(
                f"[VoicePipeline] LLM failed: "
                f"{type(error).__name__}: {error}",
                flush=True
            )
            text = ""

        finally:
            print(
                f"[LLM TIME] {time.monotonic() - llm_start:.2f}s",
                flush=True
            )

        # 1111111111111111111111111111111111111111

        text = (text or "").strip()

        if not text:
            print("[LLM] Using fallback feedback", flush=True)
            text = self._fallback_feedback(event, issue)

        print(f"[COACH TEXT] {text}", flush=True)

        # 2222222222222222222222222222222222222222
        # Measure TTS audio generation time

        tts_start = time.monotonic()

        print(f"[TTS] Started: {event}", flush=True)

        try:
            voice = self.tts.speak(text)

        except Exception as error:
            print(
                f"[VoicePipeline] TTS failed: "
                f"{type(error).__name__}: {error}",
                flush=True
            )
            voice = None

        finally:
            print(
                f"[TTS TIME] {time.monotonic() - tts_start:.2f}s",
                flush=True
            )

        print(
            f"[AUDIO SIZE] {len(voice or b'')} bytes",
            flush=True
        )

        print(
            f"[TOTAL VOICE TIME] {time.monotonic() - llm_start:.2f}s",
            flush=True
        )

        # 2222222222222222222222222222222222222222

        self.last_spoken_at = time.monotonic()

        # END FIX-20

        return voice, text


def autoplay_audio(audio_bytes):
    if not audio_bytes:
        return

    st.markdown(
        "<style>[data-testid='stAudio'] {display: none;}</style>",
        unsafe_allow_html=True
    )

    st.audio(audio_bytes, format="audio/mp3", autoplay=True)