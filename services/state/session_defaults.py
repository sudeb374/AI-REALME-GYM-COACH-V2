# import streamlit as st


# def initial_session_defaults():
#     defaults = {
#         "reps": 0,
#         "target_sets": 0,
#         "reps_per_set": 0,
#         "sets_completed": 0,
#         "current_set_reps": 0,
#         "workout_completed": False,
#         "last_notified_sets_completed": 0,
#         "last_notified_workout_complete": False,
#         "last_saved_sets_completed": 0,
#         "set_cycle_started_at": 0.0,
#         "last_exercise_type": "Squats",

#         # Workout plan (set before starting)
#         "workout_started": False,
#         "plan_exercise": "Squats",
#         "plan_sets": 3,
#         "plan_reps": 10,

#         # Common Angles
#         "knee_angle": 0,
#         "back_angle": 0,
#         "elbow_angle": 0,
#         "front_knee_angle": 0,
#         "torso_angle": 0,

#         # Status fields
#         "depth_status": "N/A",
#         "body_alignment": "N/A",
#         "hip_status": "N/A",
#         "shoulder_status": "N/A",
#         "swing_status": "N/A",
#         "extension_status": "N/A",
#         "back_arch_status": "N/A",
#         "balance_status": "N/A",
#     }

#     for key, value in defaults.items():
#         if key not in st.session_state:
#             st.session_state[key] = value


import streamlit as st


def initial_session_defaults():
    defaults = {
        "reps": 0,
        "target_sets": 0,
        "reps_per_set": 0,
        "sets_completed": 0,
        "current_set_reps": 0,
        "workout_completed": False,
        "last_notified_sets_completed": 0,
        "last_notified_workout_complete": False,
        "last_saved_sets_completed": 0,
        "set_cycle_started_at": 0.0,
        "last_exercise_type": "Squats",

        # Workout plan (set before starting)
        "workout_started": False,
        "plan_exercise": "Squats",
        "plan_sets": 3,
        "plan_reps": 10,

        # Common Angles
        "knee_angle": 0,
        "back_angle": 0,
        "elbow_angle": 0,
        "front_knee_angle": 0,
        "torso_angle": 0,

        # Status fields
        "depth_status": "N/A",
        "body_alignment": "N/A",
        "hip_status": "N/A",
        "shoulder_status": "N/A",
        "swing_status": "N/A",
        "extension_status": "N/A",
        "back_arch_status": "N/A",
        "balance_status": "N/A",

        # 1111111111111111111111111111111111111111
        # FIX-01: Initialize audio and feedback state
        "audio_to_play": None,
        "coach_feedback": "",
        # END FIX-01
        # 1111111111111111111111111111111111111111
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


# 1111111111111111111111111111111111111111
# FIX-02: Reset metrics before starting a new workout

def reset_workout_session_state():
    reset_values = {
        # Repetition and set counters
        "reps": 0,
        "sets_completed": 0,
        "current_set_reps": 0,
        "workout_completed": False,

        # Notification and persistence tracking
        "last_notified_sets_completed": 0,
        "last_notified_workout_complete": False,
        "last_saved_sets_completed": 0,
        "set_cycle_started_at": 0.0,

        # Common angles
        "knee_angle": 0,
        "back_angle": 0,
        "elbow_angle": 0,
        "front_knee_angle": 0,
        "torso_angle": 0,

        # Status fields
        "depth_status": "N/A",
        "body_alignment": "N/A",
        "hip_status": "N/A",
        "shoulder_status": "N/A",
        "swing_status": "N/A",
        "extension_status": "N/A",
        "back_arch_status": "N/A",
        "balance_status": "N/A",

        # Previous coaching feedback
        "audio_to_play": None,
        "coach_feedback": "",
    }

    for key, value in reset_values.items():
        st.session_state[key] = value

# END FIX-02
# 1111111111111111111111111111111111111111
