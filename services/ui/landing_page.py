"""Public landing page for Apna AI Coach. No workout state is modified."""
from html import escape
from pathlib import Path

import streamlit as st

DEMO_DIR = Path(__file__).resolve().parents[2] / "static" / "demo"
IMAGE_TYPES = {".png", ".jpg", ".jpeg", ".webp"}
VIDEO_TYPES = {".mp4", ".webm"}

CSS = """
<style>
.lp-hero,.lp-card,.lp-stack,.lp-stat,.lp-foot,.lp-heading,.lp-eyebrow {
  box-sizing:border-box;
}
.lp-hero {
  padding:42px 25px 32px; text-align:center; border:1px solid #28354b;
  border-radius:24px; background:radial-gradient(ellipse at 50% 0%,
  #14334a 0%, transparent 70%),linear-gradient(130deg,#101a2a,#10101e);
}
.lp-eyebrow {
  display:inline-block; color:#65dfff; font-size:11px; font-weight:750;
  letter-spacing:2.1px; text-transform:uppercase; margin-bottom:14px;
}
.lp-hero h1 {
  margin:8px 0 14px; padding:0; color:#f3f7ff; line-height:1.08;
  letter-spacing:-1.6px; font-size:clamp(34px,5.5vw,57px); font-weight:800;
}
.lp-hero h1 span {color:#57caff; background:linear-gradient(100deg,#45dcff,#8d83ff);
  background-clip:text;-webkit-background-clip:text;-webkit-text-fill-color:transparent;}
.lp-hero p {margin:0 auto;max-width:560px;color:#bac7da;font-size:16px;line-height:1.65;}
.lp-small {font-size:12px;color:#98a8c0;line-height:1.6;text-align:center;}
.lp-heading {margin:36px 0 14px;}
.lp-heading .lp-eyebrow {margin:0 0 6px;}
.lp-heading h2 {margin:0 0 6px;padding:0;color:#eaf1ff;font-size:26px;letter-spacing:-.5px;}
.lp-heading p {margin:0;color:#a9b8ce;font-size:14px;line-height:1.6;}
.lp-grid {display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;}
.lp-stats {display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin:16px 0;}
.lp-stat,.lp-card,.lp-stack {background:linear-gradient(145deg,#131e2e,#0e1522);
  border:1px solid #28384e;border-radius:14px;}
.lp-stat {padding:16px 8px;text-align:center;}
.lp-stat strong {display:block;color:#69d4ff;font-size:27px;line-height:1.1;}
.lp-stat span {display:block;margin-top:7px;color:#aebdd2;font-size:12px;}
.lp-card,.lp-stack {padding:18px;}
.lp-card h3,.lp-stack h3 {margin:0 0 8px;padding:0;color:#e8effc;font-size:17px;}
.lp-card p,.lp-stack p {margin:0;color:#aebcd1;line-height:1.55;font-size:13px;}
.lp-num {color:#64d4ff;font-size:11px;font-weight:700;letter-spacing:1px;margin-bottom:8px;}
.lp-chips {display:flex;flex-wrap:wrap;gap:6px;margin:10px 0;}
.lp-chip {border:1px solid #334c68;color:#b8e3ff;background:#14273a;
  padding:4px 9px;border-radius:7px;font-size:12px;line-height:1.4;}
.lp-flow {display:flex;flex-wrap:wrap;align-items:center;gap:7px;margin:15px 0;}
.lp-flow span {background:#142337;border:1px solid #2e405a;border-radius:8px;
  color:#c8e6ff;padding:9px 11px;font-size:12px;}
.lp-flow b {color:#8199ba;font-size:13px;}
.lp-foot {margin:30px 0 5px;padding:18px 4px;border-top:1px solid #29384e;
  color:#a3b2c8;font-size:12px;line-height:1.7;text-align:center;}
.lp-foot strong {color:#e4efff;}
@media(max-width:600px){.lp-grid{grid-template-columns:1fr}.lp-hero{padding:30px 14px;}
.lp-stat strong{font-size:22px}.lp-stat span{font-size:10px}.lp-heading h2{font-size:23px;}}
</style>
"""

FEATURES = [
    ("01 / COMPUTER VISION", "Live pose detection", "MediaPipe landmarks and joint angles track your movement through the camera."),
    ("02 / COACHING", "AI voice guidance", "Exercise-specific corrections and motivational cues generated from workout events."),
    ("03 / TRACKING", "Automatic sets & reps", "Track total repetitions, current-set progress and completed sets."),
    ("04 / ANALYTICS", "Workout history", "Review saved sets, repetitions and recorded exercise duration."),
]
EXERCISES = [
    ("01", "Squats", "Knee angle · Back angle · Depth status"),
    ("02", "Push-ups", "Elbow angle · Body alignment · Hip position"),
    ("03", "Biceps Curls (Dumbbell)", "Elbow angle · Shoulder stability · Swing detection"),
    ("04", "Shoulder Press", "Elbow angle · Arm extension · Back arch"),
    ("05", "Lunges", "Front knee angle · Torso angle · Balance"),
]
STACK = [
    ("Computer vision", ("MediaPipe", "OpenCV", "NumPy"), "Pose landmarks, image processing and joint-based exercise tracking."),
    ("Real-time streaming", ("streamlit-webrtc", "PyAV", "WebRTC"), "Live browser camera frames and video processing."),
    ("Generative AI & speech", ("Groq", "GPT-OSS", "gTTS"), "Context-aware coaching text and text-to-speech audio."),
    ("Application layer", ("Python", "Streamlit", "concurrent.futures"), "Interactive dashboard, state management and background voice processing."),
    ("Persistence & analytics", ("SQLite", "pandas"), "Workout records and exercise-wise history aggregation."),
    ("Configuration", ("python-dotenv", "HTML", "CSS"), "Environment-based configuration and custom UI styling."),
]


def _heading(number, title, subtitle):
    st.html(f'<div class="lp-heading"><div class="lp-eyebrow">{escape(number)}</div>'
            f'<h2>{escape(title)}</h2><p>{escape(subtitle)}</p></div>')


def _cards(items):
    blocks = []
    for label, title, description in items:
        blocks.append(f'<article class="lp-card"><div class="lp-num">{escape(label)}</div>'
                      f'<h3>{escape(title)}</h3><p>{escape(description)}</p></article>')
    st.html('<div class="lp-grid">' + ''.join(blocks) + '</div>')


def _start_button(key):
    if st.button("Start Training →", key=key, type="primary", width="stretch"):
        st.session_state.landing_seen = True
        st.rerun()


def _image(name, caption):
    path = DEMO_DIR / name
    if path.is_file():
        st.image(str(path), caption=caption, width="stretch")


def _additional_media():
    """Adding media locally needs no changes to Python code."""
    if not DEMO_DIR.is_dir():
        return
    reserved = {"live-tracking.jpg", "completed-progress.jpg", "coach-feedback.jpg", "tracking-demo.mp4"}
    extra = [p for p in sorted(DEMO_DIR.iterdir()) if p.is_file()
             and p.name not in reserved and p.suffix.lower() in IMAGE_TYPES | VIDEO_TYPES]
    if not extra:
        return
    _heading("Demo gallery", "More from the application", "Additional screenshots and recordings.")
    for path in extra:
        caption = path.stem.replace("_", " ").replace("-", " ").capitalize()
        if path.suffix.lower() in IMAGE_TYPES:
            st.image(str(path), caption=caption, width="stretch")
        else:
            st.video(str(path))
            st.caption(caption)


def render_landing_page():
    st.html(CSS)
    st.html("""
    <section class="lp-hero">
      <div class="lp-eyebrow">Apna AI Coach · Intelligent fitness</div>
      <h1>Train smarter.<br><span>Move with confidence.</span></h1>
      <p>A camera-powered fitness companion that tracks your movements,
      counts your reps and delivers AI coaching during your workout.</p>
    </section>
    """)
    _, middle, _ = st.columns([1, 2, 1])
    with middle:
        _start_button("landing_start_training")
    st.html('<p class="lp-small">Choose an exercise · Enable your camera · Follow your coach</p>')
    st.html("""
    <div class="lp-stats">
      <div class="lp-stat"><strong>05</strong><span>Supported exercises</span></div>
      <div class="lp-stat"><strong>33</strong><span>Pose landmarks</span></div>
      <div class="lp-stat"><strong>Live</strong><span>Workout tracking</span></div>
    </div>""")

    _heading("01 / Product preview", "See the coach in action", "Real footage from the project's local development builds.")
    _image("live-tracking.jpg", "Shoulder Press — actual MediaPipe tracking and coach feedback.")
    demo = DEMO_DIR / "tracking-demo.mp4"
    if demo.is_file():
        st.video(str(demo))
        st.caption("Recorded shoulder-press demo · 8-second silent preview. Not a live camera feed.")
    elif not (DEMO_DIR / "live-tracking.jpg").is_file():
        st.info("Application demo media will appear here when added to static/demo/.")

    _heading("02 / Core experience", "Built for every repetition", "Four capabilities available in the current application.")
    _cards(FEATURES)
    _heading("03 / Product screenshots", "Track, listen and finish", "Actual dashboard output from a completed test session.")
    left, right = st.columns([1, 2])
    with left:
        _image("completed-progress.jpg", "Completed rep and set counters.")
    with right:
        _image("coach-feedback.jpg", "Generated coach message and audio player.")
    _additional_media()

    _heading("04 / Exercise library", "Five dedicated exercise trackers", "Select your exercise manually before starting a workout.")
    _cards(EXERCISES)
    _heading("05 / How it works", "From camera to coaching", "Plan your sets, allow camera access, perform the exercise, and review saved progress.")
    st.html('<div class="lp-flow"><span>Workout plan</span><b>→</b><span>Camera frames</span><b>→</b><span>Pose landmarks</span><b>→</b><span>Rep tracking</span><b>→</b><span>AI feedback</span></div>')

    _heading("06 / Engineering", "Technology behind the coach", "A modular Python system combining computer vision, streaming, generative AI and data analytics.")
    blocks = []
    for title, tools, description in STACK:
        chips = ''.join(f'<span class="lp-chip">{escape(tool)}</span>' for tool in tools)
        blocks.append(f'<article class="lp-stack"><h3>{escape(title)}</h3><div class="lp-chips">{chips}</div><p>{escape(description)}</p></article>')
    st.html('<div class="lp-grid">' + ''.join(blocks) + '</div>')

    _heading("Ready to train?", "Make your next rep count.", "Try the current AI-assisted workout experience.")
    _, middle, _ = st.columns([1, 2, 1])
    with middle:
        _start_button("landing_start_training_bottom")
        st.link_button("Developer on GitHub", "https://github.com/sudeb374", width="stretch")
    st.html("""<div class="lp-foot"><strong>APNA AI COACH</strong><br>
    Designed &amp; developed by Sudeb Kundu<br>
    AI-assisted exercise guidance is not a substitute for professional fitness or medical advice.</div>""")
