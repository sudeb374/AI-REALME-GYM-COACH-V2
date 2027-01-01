"""Public landing page for Apna AI Coach. No workout state is modified."""
import base64
from html import escape
from pathlib import Path

import streamlit as st

DEMO_DIR = Path(__file__).resolve().parents[2] / "static" / "demo"

CSS = """
<style>
/* Full-width viewport override scoped strictly to the landing page render */
[data-testid="stSidebar"],
[data-testid="stSidebarCollapsedControl"],
[data-testid="collapsedControl"] {
  display: none !important;
}

[data-testid="stHeader"] {
  background: transparent !important;
}

[data-testid="stMainBlockContainer"],
section.main .block-container,
.block-container {
  max-width: 100% !important;
  width: 100% !important;
  padding: 1.25rem clamp(1.25rem, 4vw, 4.5rem) 2.5rem !important;
  margin: 0 auto !important;
}

.lp-nav,
.lp-hero-panel,
.lp-preview-card,
.lp-vision-card,
.lp-card,
.lp-ex-card,
.lp-stack,
.lp-stat,
.lp-flow-step,
.lp-cta-banner,
.lp-foot,
.lp-heading {
  box-sizing: border-box;
}

/* Top Navbar */
.lp-nav {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 14px 22px;
  margin-bottom: 22px;
  border-radius: 14px;
  background: rgba(21, 26, 38, 0.78);
  border: 1px solid rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(12px);
}
.lp-brand {
  display: flex;
  align-items: center;
  gap: 12px;
}
.lp-brand-badge {
  width: 34px;
  height: 34px;
  border-radius: 10px;
  background: linear-gradient(135deg, #00D4FF, #7B61FF);
  color: #05070C;
  font-weight: 800;
  font-size: 14px;
  display: grid;
  place-items: center;
  box-shadow: 0 6px 18px rgba(0, 212, 255, 0.25);
}
.lp-brand-title {
  color: #F4F7FF;
  font-weight: 700;
  font-size: 16px;
  letter-spacing: -0.01em;
}
.lp-brand-sub {
  color: #8E9BB3;
  font-size: 12px;
}
.lp-nav-pills {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}
.lp-pill {
  padding: 5px 11px;
  border-radius: 999px;
  font-size: 12px;
  color: #C7D7F2;
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid rgba(255, 255, 255, 0.08);
}

/* Hero Section */
.lp-eyebrow {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 6px 13px;
  border-radius: 999px;
  background: rgba(0, 212, 255, 0.1);
  border: 1px solid rgba(0, 212, 255, 0.28);
  color: #00D4FF;
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  margin-bottom: 18px;
}
.lp-hero-title {
  margin: 0 0 18px !important;
  padding: 0 !important;
  color: #F5F8FF !important;
  font-size: clamp(2.4rem, 4.3vw, 4.1rem) !important;
  font-weight: 800 !important;
  line-height: 1.06 !important;
  letter-spacing: -0.03em !important;
  background: none !important;
  -webkit-text-fill-color: initial !important;
}
.lp-hero-title span {
  background: linear-gradient(135deg, #00D4FF, #7B61FF);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  -webkit-text-fill-color: transparent;
}
.lp-hero-desc {
  margin: 0 0 24px;
  max-width: 640px;
  color: #B4C0D4;
  font-size: 1.08rem;
  line-height: 1.65;
}
.lp-hero-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin: 0 0 24px;
}
.lp-hero-tag {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 7px 12px;
  border-radius: 10px;
  background: #151A26;
  border: 1px solid rgba(255, 255, 255, 0.08);
  color: #DCE6F7;
  font-size: 13px;
}
.lp-dot-cyan {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: #00D4FF;
  box-shadow: 0 0 10px #00D4FF;
}
.lp-dot-violet {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: #7B61FF;
  box-shadow: 0 0 10px #7B61FF;
}
.lp-dot-green {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: #34D399;
  box-shadow: 0 0 10px #34D399;
}

.lp-stats {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 14px;
  margin-top: 20px;
}
.lp-stat {
  background: linear-gradient(145deg, #151A26, #0F1420);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-top: 2px solid #00D4FF;
  border-radius: 14px;
  padding: 18px 16px;
}
.lp-stat:nth-child(2) {
  border-top-color: #469BFF;
}
.lp-stat:nth-child(3) {
  border-top-color: #7B61FF;
}
.lp-stat strong {
  display: block;
  font-size: 1.85rem;
  font-weight: 700;
  line-height: 1.1;
  background: linear-gradient(135deg, #00D4FF, #7B61FF);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
}
.lp-stat span {
  display: block;
  margin-top: 6px;
  color: #9EB0C9;
  font-size: 13px;
}

/* Right Hero Live Vision Preview Card */
.lp-preview-card {
  position: relative;
  padding: 18px;
  border-radius: 20px;
  background: radial-gradient(circle at top right, rgba(123, 97, 255, 0.14), transparent 55%),
              linear-gradient(155deg, #151A26, #0B0F18);
  border: 1px solid rgba(0, 212, 255, 0.25);
  box-shadow: 0 24px 60px rgba(0, 0, 0, 0.45), 0 0 36px rgba(0, 212, 255, 0.08);
}
.lp-preview-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  margin-bottom: 12px;
}
.lp-live-badge {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 4px 10px;
  border-radius: 999px;
  background: rgba(52, 211, 153, 0.12);
  border: 1px solid rgba(52, 211, 153, 0.35);
  color: #34D399;
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.06em;
}
.lp-mode-badge {
  font-size: 12px;
  color: #B9C8DF;
  padding: 4px 10px;
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid rgba(255, 255, 255, 0.08);
}
.lp-coach-banner {
  padding: 10px 14px;
  margin-bottom: 12px;
  border-radius: 10px;
  background: rgba(52, 211, 153, 0.1);
  border: 1px solid #34D399;
  color: #DCFCE7;
  font-size: 13px;
  line-height: 1.45;
}
.lp-coach-banner strong {
  color: #34D399;
}
.lp-preview-frame {
  overflow: hidden;
  border-radius: 12px;
  border: 1px solid rgba(255, 255, 255, 0.1);
  background: #080B12;
}
.lp-preview-frame img {
  display: block;
  width: 100%;
  max-height: 390px;
  object-fit: cover;
  object-position: center 20%;
}
.lp-telemetry-row {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 10px;
  margin-top: 12px;
}
.lp-telemetry-box {
  padding: 10px 12px;
  border-radius: 10px;
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid rgba(255, 255, 255, 0.08);
}
.lp-telemetry-box small {
  display: block;
  color: #8EA0BA;
  font-size: 11px;
  margin-bottom: 3px;
}
.lp-telemetry-box b {
  color: #00D4FF;
  font-size: 13px;
}

/* Section Headings */
.lp-heading {
  margin: 56px 0 20px;
  display: flex;
  flex-wrap: wrap;
  align-items: flex-end;
  justify-content: space-between;
  gap: 12px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.07);
  padding-bottom: 14px;
}
.lp-heading .lp-eyebrow {
  margin-bottom: 8px;
}
.lp-heading h2 {
  margin: 0 0 4px;
  padding: 0;
  color: #F2F6FF;
  font-size: clamp(1.45rem, 2.2vw, 2rem);
  font-weight: 700;
  letter-spacing: -0.02em;
}
.lp-heading p {
  margin: 0;
  color: #9EB0C9;
  font-size: 14.5px;
  max-width: 560px;
}

/* Side-by-Side Vision Engine Showcase */
.lp-vision-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 20px;
}
.lp-vision-card {
  padding: 20px;
  border-radius: 18px;
  background: linear-gradient(155deg, #151A26, #0E131D);
  border: 1px solid rgba(255, 255, 255, 0.08);
}
.lp-vision-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 14px;
}
.lp-vision-head h3 {
  margin: 0;
  color: #EFF4FF;
  font-size: 18px;
  font-weight: 700;
}
.lp-vision-tag {
  padding: 4px 10px;
  border-radius: 999px;
  font-size: 11px;
  font-weight: 600;
  color: #00D4FF;
  background: rgba(0, 212, 255, 0.1);
  border: 1px solid rgba(0, 212, 255, 0.25);
}
.lp-pair {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
}
.lp-frame-wrap {
  position: relative;
  border-radius: 12px;
  overflow: hidden;
  border: 1px solid rgba(255, 255, 255, 0.1);
  background: #080B12;
}
.lp-frame-wrap.detected {
  border-color: rgba(52, 211, 153, 0.45);
  box-shadow: 0 0 24px rgba(52, 211, 153, 0.12);
}
.lp-frame-wrap img {
  display: block;
  width: 100%;
  aspect-ratio: 3 / 4;
  object-fit: cover;
  object-position: center 15%;
}
.lp-frame-label {
  position: absolute;
  top: 10px;
  left: 10px;
  padding: 4px 9px;
  border-radius: 7px;
  font-size: 10.5px;
  font-weight: 700;
  letter-spacing: 0.05em;
  text-transform: uppercase;
  background: rgba(5, 7, 12, 0.82);
  border: 1px solid rgba(255, 255, 255, 0.14);
  color: #D9E6FA;
}
.lp-frame-wrap.detected .lp-frame-label {
  color: #34D399;
  border-color: rgba(52, 211, 153, 0.45);
}
.lp-vision-metrics {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 14px;
}
.lp-vision-pill {
  padding: 6px 11px;
  border-radius: 8px;
  font-size: 12px;
  color: #DCE8FA;
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid rgba(255, 255, 255, 0.08);
}
.lp-vision-pill strong {
  color: #00D4FF;
}

/* Full-width Feature, Exercise & Stack Grids */
.lp-grid-4 {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 16px;
}
.lp-grid-5 {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 14px;
}
.lp-grid-3 {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 16px;
}
.lp-card,
.lp-ex-card,
.lp-stack {
  padding: 22px;
  border-radius: 16px;
  background: linear-gradient(155deg, #151A26, #0F1420);
  border: 1px solid rgba(255, 255, 255, 0.08);
  transition: transform 0.18s ease, border-color 0.18s ease;
}
.lp-card:hover,
.lp-ex-card:hover,
.lp-stack:hover {
  transform: translateY(-2px);
  border-color: rgba(0, 212, 255, 0.35);
}
.lp-num {
  color: #00D4FF;
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.1em;
  margin-bottom: 10px;
}
.lp-card h3,
.lp-ex-card h3,
.lp-stack h3 {
  margin: 0 0 8px;
  padding: 0;
  color: #EFF4FF;
  font-size: 17px;
  font-weight: 700;
}
.lp-card p,
.lp-ex-card p,
.lp-stack p {
  margin: 0;
  color: #A4B4CB;
  line-height: 1.58;
  font-size: 13.5px;
}
.lp-ex-badge {
  display: inline-block;
  margin-bottom: 10px;
  padding: 3px 9px;
  border-radius: 6px;
  font-size: 11px;
  font-weight: 700;
  color: #05070C;
  background: linear-gradient(135deg, #00D4FF, #7B61FF);
}
.lp-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 7px;
  margin: 12px 0;
}
.lp-chip {
  border: 1px solid rgba(0, 212, 255, 0.28);
  color: #CBEAFF;
  background: rgba(0, 212, 255, 0.08);
  padding: 4px 10px;
  border-radius: 7px;
  font-size: 12px;
  line-height: 1.4;
}

/* 5-Step Pipeline Flow */
.lp-flow {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 14px;
}
.lp-flow-step {
  position: relative;
  padding: 18px;
  border-radius: 14px;
  background: linear-gradient(155deg, #151A26, #0F1420);
  border: 1px solid rgba(255, 255, 255, 0.08);
}
.lp-flow-num {
  display: inline-block;
  margin-bottom: 10px;
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.08em;
  color: #7B61FF;
}
.lp-flow-step h4 {
  margin: 0 0 6px;
  color: #EFF4FF;
  font-size: 15px;
  font-weight: 700;
}
.lp-flow-step p {
  margin: 0;
  color: #9FB0C8;
  font-size: 12.5px;
  line-height: 1.5;
}

/* Bottom Full-Width CTA Banner */
.lp-cta-banner {
  margin-top: 56px;
  margin-bottom: 20px;
  padding: 40px 28px 28px;
  text-align: center;
  border-radius: 22px;
  background: radial-gradient(circle at 50% 0%, rgba(0, 212, 255, 0.14), transparent 65%),
              linear-gradient(135deg, rgba(21, 26, 38, 0.96), rgba(16, 20, 31, 0.96));
  border: 1px solid rgba(0, 212, 255, 0.28);
  box-shadow: 0 20px 50px rgba(0, 0, 0, 0.4);
}
.lp-cta-banner h2 {
  margin: 0 0 10px;
  color: #F4F8FF;
  font-size: clamp(1.6rem, 2.8vw, 2.3rem);
  font-weight: 800;
  letter-spacing: -0.02em;
}
.lp-cta-banner p {
  margin: 0 auto;
  max-width: 560px;
  color: #AEBED4;
  font-size: 15px;
  line-height: 1.6;
}

/* Secondary Link Button */
div[data-testid="stLinkButton"] a {
  background: #151A26 !important;
  border: 1px solid rgba(0, 212, 255, 0.35) !important;
  color: #EAF2FF !important;
  border-radius: 10px !important;
  font-weight: 600 !important;
}
div[data-testid="stLinkButton"] a:hover {
  border-color: #7B61FF !important;
  background: #1C2233 !important;
}

.lp-foot {
  margin: 28px 0 6px;
  padding: 20px 8px;
  border-top: 1px solid rgba(255, 255, 255, 0.08);
  color: #8F9FB7;
  font-size: 12.5px;
  line-height: 1.75;
  text-align: center;
}
.lp-foot strong {
  background: linear-gradient(135deg, #00D4FF, #7B61FF);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
}

@media (max-width: 1180px) {
  .lp-grid-5 { grid-template-columns: repeat(3, minmax(0, 1fr)); }
  .lp-grid-4 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .lp-flow { grid-template-columns: repeat(3, minmax(0, 1fr)); }
}
@media (max-width: 900px) {
  .lp-vision-grid,
  .lp-grid-3 { grid-template-columns: 1fr; }
  .lp-nav { flex-direction: column; align-items: flex-start; }
}
@media (max-width: 640px) {
  .lp-grid-5,
  .lp-grid-4,
  .lp-flow,
  .lp-pair,
  .lp-stats,
  .lp-telemetry-row { grid-template-columns: 1fr; }
}
</style>
"""

FEATURES = [
    (
        "01 / COMPUTER VISION",
        "Real-Time 33-Point Pose",
        "MediaPipe PoseLandmarker extracts skeletal keypoints every frame so OpenCV overlays joint vectors live.",
    ),
    (
        "02 / AI COACHING",
        "Proactive Voice Guidance",
        "Workout events trigger context-aware cues via Groq LLM and natural gTTS audio feedback.",
    ),
    (
        "03 / PROGRESSION",
        "Automated Sets & Reps",
        "Dedicated exercise state machines count valid repetitions, track current-set progress, and save completed sets.",
    ),
    (
        "04 / ANALYTICS",
        "Persistent Workout Log",
        "SQLite and pandas aggregate exercise repetitions, completed sets, and session duration across workouts.",
    ),
]

EXERCISES = [
    ("01", "Squats", "Knee angle · Back angle · Squat depth status"),
    ("02", "Push-ups", "Elbow angle · Body alignment · Hip position"),
    ("03", "Biceps Curls (Dumbbell)", "Elbow angle · Shoulder stability · Swing detection"),
    ("04", "Shoulder Press", "Elbow angle · Arm extension · Back arch check"),
    ("05", "Lunges", "Front knee angle · Torso angle · Balance status"),
]

PIPELINE_STEPS = [
    ("STEP 01", "Configure Plan", "Select exercise, target sets, and reps per set in the workout sidebar."),
    ("STEP 02", "Stream Camera", "Browser video streams live via WebRTC directly to the Python video processor."),
    ("STEP 03", "Detect Landmarks", "MediaPipe localizes 33 anatomical keypoints and draws OpenCV skeleton lines."),
    ("STEP 04", "Score Form & Reps", "Exercise-specific detectors compute joint angles, posture status, and rep counts."),
    ("STEP 05", "Speak Coach Cues", "Groq + gTTS deliver real-time motivational and posture-correction audio."),
]

STACK = [
    (
        "Computer Vision",
        ("MediaPipe", "OpenCV", "NumPy"),
        "PoseLandmarker inference, joint angle geometry, and live BGR skeleton overlays.",
    ),
    (
        "Real-Time Streaming",
        ("streamlit-webrtc", "PyAV", "WebRTC"),
        "Low-latency bidirectional browser video frames with frame-by-frame processing.",
    ),
    (
        "Generative AI & Speech",
        ("Groq", "GPT-OSS", "gTTS"),
        "Fast LLM coaching cue generation paired with synthesized spoken audio.",
    ),
    (
        "Application Layer",
        ("Python", "Streamlit", "Fragments"),
        "Session state lifecycle, sidebar progress telemetry, and interactive controls.",
    ),
    (
        "Persistence & Analytics",
        ("SQLite", "pandas"),
        "User-scoped workout persistence and grouped daily exercise history.",
    ),
    (
        "Design & Styling",
        ("AdobeClean", "HTML", "CSS"),
        "Custom dark theme with cyan-to-violet gradient telemetry styling.",
    ),
]


@st.cache_data(show_spinner=False)
def _load_demo_data_uri(filename):
    path = DEMO_DIR / filename
    if not path.is_file():
        return ""
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/jpeg;base64,{encoded}"


def _img_tag(filename, alt, css_class=""):
    uri = _load_demo_data_uri(filename)
    if not uri:
        return ""
    cls = f' class="{escape(css_class)}"' if css_class else ""
    return f'<img src="{uri}" alt="{escape(alt)}"{cls}>'


def _heading(eyebrow, title, subtitle):
    st.html(
        f'<div class="lp-heading">'
        f'<div><div class="lp-eyebrow">{escape(eyebrow)}</div>'
        f'<h2>{escape(title)}</h2></div>'
        f'<p>{escape(subtitle)}</p></div>'
    )


def _start_button(key, label="Start Training →"):
    if st.button(label, key=key, type="primary", width="stretch"):
        st.session_state.landing_seen = True
        st.rerun()


def render_landing_page():
    st.html(CSS)

    # Full-width top navigation header
    nav_left, nav_right = st.columns([5, 1.2], vertical_alignment="center")
    with nav_left:
        st.html(
            """
            <div class="lp-nav" style="margin-bottom:0;">
              <div class="lp-brand">
                <div class="lp-brand-badge">AI</div>
                <div>
                  <div class="lp-brand-title">Apna AI Coach</div>
                  <div class="lp-brand-sub">AI Real-time GYM Coach · V2</div>
                </div>
              </div>
              <div class="lp-nav-pills">
                <span class="lp-pill">MediaPipe + OpenCV</span>
                <span class="lp-pill">5 Exercise Detectors</span>
                <span class="lp-pill">Groq AI Voice</span>
                <span class="lp-pill">Live Rep Telemetry</span>
              </div>
            </div>
            """
        )
    with nav_right:
        _start_button("landing_start_training_top", "Launch App →")

    st.html('<div style="height:26px;"></div>')

    # Full-width 2-column hero section
    hero_left, hero_right = st.columns([1.22, 1.0], gap="large", vertical_alignment="center")

    with hero_left:
        st.html(
            """
            <div class="lp-hero-panel">
              <div class="lp-eyebrow"><span class="lp-dot-cyan"></span>Intelligent Fitness Companion</div>
              <h1 class="lp-hero-title">Train smarter.<br><span>Move with confidence.</span></h1>
              <p class="lp-hero-desc">
                Real-time computer vision meets proactive AI coaching. Apna AI Coach watches your joint angles
                through your camera, counts clean sets and reps automatically, and delivers instant voice cues
                while you train.
              </p>
              <div class="lp-hero-tags">
                <span class="lp-hero-tag"><span class="lp-dot-green"></span>Green Skeleton + Blue Joint Overlay</span>
                <span class="lp-hero-tag"><span class="lp-dot-cyan"></span>Zero Wearables Needed</span>
                <span class="lp-hero-tag"><span class="lp-dot-violet"></span>Live Posture Corrections</span>
              </div>
            </div>
            """
        )
        cta_col, note_col = st.columns([1.0, 1.3], vertical_alignment="center")
        with cta_col:
            _start_button("landing_start_training", "Start Training →")
        with note_col:
            st.html(
                '<div style="color:#96A8C2;font-size:13px;line-height:1.5;">'
                'Sign in with a username · Pick your sets &amp; reps · Enable webcam</div>'
            )

        st.html(
            """
            <div class="lp-stats">
              <div class="lp-stat"><strong>05</strong><span>Built-in Exercise Trackers</span></div>
              <div class="lp-stat"><strong>33</strong><span>MediaPipe Body Landmarks</span></div>
              <div class="lp-stat"><strong>Live</strong><span>OpenCV + AI Voice Feedback</span></div>
            </div>
            """
        )

    with hero_right:
        preview_img = _img_tag(
            "ai_shoulder_press_mediapipe.jpg",
            "AI-generated athlete profile processed with MediaPipe PoseLandmarker and OpenCV",
        )
        st.html(
            f"""
            <div class="lp-preview-card">
              <div class="lp-preview-top">
                <span class="lp-live-badge"><span class="lp-dot-green"></span>MEDIAPIPE + OPENCV VIEW</span>
                <span class="lp-mode-badge">AI Profile Example · Shoulder Press</span>
              </div>
              <div class="lp-coach-banner">
                <strong>🤖 Coach:</strong> Press symmetrically and brace your core — great upward control!
              </div>
              <div class="lp-preview-frame">{preview_img}</div>
              <div class="lp-telemetry-row">
                <div class="lp-telemetry-box"><small>Elbow Angle</small><b>124°</b></div>
                <div class="lp-telemetry-box"><small>Arm Extension</small><b>PRESSING</b></div>
                <div class="lp-telemetry-box"><small>Back Arch</small><b>Slight Arch</b></div>
              </div>
            </div>
            """
        )

    # Section 01: Built-in AI-Generated Profile Computer Vision Demo (Raw vs MediaPipe + OpenCV)
    _heading(
        "01 / Vision Engine Demo",
        "How MediaPipe & OpenCV see your workout",
        "AI-generated studio exercise profiles processed directly with the project's PoseLandmarker model and OpenCV skeleton renderer.",
    )

    press_raw = _img_tag("ai_shoulder_press.jpg", "AI-generated Shoulder Press camera input profile")
    press_mp = _img_tag("ai_shoulder_press_mediapipe.jpg", "MediaPipe and OpenCV Shoulder Press output")
    squat_raw = _img_tag("ai_squat.jpg", "AI-generated Squat camera input profile")
    squat_mp = _img_tag("ai_squat_mediapipe.jpg", "MediaPipe and OpenCV Squat output")

    st.html(
        f"""
        <div class="lp-vision-grid">
          <article class="lp-vision-card">
            <div class="lp-vision-head">
              <h3>Shoulder Press · Upper-Body Telemetry</h3>
              <span class="lp-vision-tag">POSE LANDMARKER + CV2</span>
            </div>
            <div class="lp-pair">
              <div class="lp-frame-wrap">
                <span class="lp-frame-label">AI Input Profile</span>
                {press_raw}
              </div>
              <div class="lp-frame-wrap detected">
                <span class="lp-frame-label">MediaPipe + OpenCV</span>
                {press_mp}
              </div>
            </div>
            <div class="lp-vision-metrics">
              <span class="lp-vision-pill"><strong>Elbow Angle:</strong> 124°</span>
              <span class="lp-vision-pill"><strong>Extension:</strong> PRESSING</span>
              <span class="lp-vision-pill"><strong>Back Check:</strong> Slight Arch</span>
            </div>
          </article>

          <article class="lp-vision-card">
            <div class="lp-vision-head">
              <h3>Bodyweight Squats · Full-Body Kinematics</h3>
              <span class="lp-vision-tag">POSE LANDMARKER + CV2</span>
            </div>
            <div class="lp-pair">
              <div class="lp-frame-wrap">
                <span class="lp-frame-label">AI Input Profile</span>
                {squat_raw}
              </div>
              <div class="lp-frame-wrap detected">
                <span class="lp-frame-label">MediaPipe + OpenCV</span>
                {squat_mp}
              </div>
            </div>
            <div class="lp-vision-metrics">
              <span class="lp-vision-pill"><strong>Knee Angle:</strong> 101°</span>
              <span class="lp-vision-pill"><strong>Back Angle:</strong> 107°</span>
              <span class="lp-vision-pill"><strong>Landmarks:</strong> 33 / 33 Active</span>
            </div>
          </article>
        </div>
        """
    )

    # Section 02: Core Experience (4-column full-width)
    _heading(
        "02 / Core Capabilities",
        "Built for every repetition",
        "Four integrated subsystems working smoothly from camera frame to spoken guidance.",
    )
    feature_cards = "".join(
        f'<article class="lp-card"><div class="lp-num">{escape(label)}</div>'
        f"<h3>{escape(title)}</h3><p>{escape(desc)}</p></article>"
        for label, title, desc in FEATURES
    )
    st.html(f'<div class="lp-grid-4">{feature_cards}</div>')

    # Section 03: Supported Exercise Library (5-column full-width)
    _heading(
        "03 / Exercise Library",
        "Five dedicated exercise trackers",
        "Select any supported movement before starting your session to activate custom angle and posture rules.",
    )
    exercise_cards = "".join(
        f'<article class="lp-ex-card"><span class="lp-ex-badge">TRACKER {escape(num)}</span>'
        f"<h3>{escape(name)}</h3><p>{escape(metrics)}</p></article>"
        for num, name, metrics in EXERCISES
    )
    st.html(f'<div class="lp-grid-5">{exercise_cards}</div>')

    # Section 04: End-to-End Pipeline
    _heading(
        "04 / How It Works",
        "From webcam frame to AI voice coaching",
        "Plan your workout, stream live video, evaluate joint geometry, and review saved sets.",
    )
    flow_cards = "".join(
        f'<div class="lp-flow-step"><span class="lp-flow-num">{escape(step)}</span>'
        f"<h4>{escape(title)}</h4><p>{escape(desc)}</p></div>"
        for step, title, desc in PIPELINE_STEPS
    )
    st.html(f'<div class="lp-flow">{flow_cards}</div>')

    # Section 05: Engineering & Stack (3-column full-width)
    _heading(
        "05 / Engineering",
        "Technology behind Apna AI Coach",
        "A modular Python architecture uniting computer vision, WebRTC streaming, LLM coaching, and local SQLite persistence.",
    )
    stack_cards = []
    for title, tools, description in STACK:
        chips = "".join(f'<span class="lp-chip">{escape(tool)}</span>' for tool in tools)
        stack_cards.append(
            f'<article class="lp-stack"><h3>{escape(title)}</h3>'
            f'<div class="lp-chips">{chips}</div><p>{escape(description)}</p></article>'
        )
    st.html(f'<div class="lp-grid-3">{"".join(stack_cards)}</div>')

    # Full-width Bottom CTA Banner
    st.html(
        """
        <section class="lp-cta-banner">
          <div class="lp-eyebrow">Ready to Train?</div>
          <h2>Make your next rep count.</h2>
          <p>Launch the live workout dashboard, enable your camera, and train alongside real-time MediaPipe tracking and AI voice coaching.</p>
        </section>
        """
    )
    _, cta_left, cta_right, _ = st.columns([1.1, 1.0, 1.0, 1.1], gap="medium")
    with cta_left:
        _start_button("landing_start_training_bottom", "Start Training →")
    with cta_right:
        st.link_button("Developer on GitHub", "https://github.com/sudeb374", width="stretch")

    st.html(
        """
        <footer class="lp-foot">
          <strong>APNA AI COACH · V2</strong><br>
          Designed &amp; developed by Sudeb Kundu<br>
          AI-assisted exercise guidance is not a substitute for professional fitness or medical advice.
        </footer>
        """
    )
