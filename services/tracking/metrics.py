# import streamlit as st
# import time
# from services.config.workout_config import METRICS_FIELDS
# from services.persistence.exercise_repository import add_exercise


# def sync_metrics_update(context):
#     if not context or not hasattr(context, "state") or not context.state.playing:
#         return
    
#     processor = getattr(context, "video_processor", None)

#     if not processor:
#         return 
    
#     exercise = st.session_state.get("exercise_type")

#     if not exercise:
#         return
    
#     processor.set_exercise(exercise)
#     latest_metrics = processor.get_latest_metrics()

#     if not latest_metrics:
#         return
    
#     reps = latest_metrics.get("reps", 0)

#     if reps is None:
#         reps = 0
        
#     st.session_state.reps = reps

#     fields = METRICS_FIELDS.get(exercise)

#     if not fields:
#         return 

#     for key, default in fields.items():
#         st.session_state[key] = latest_metrics.get(key, default)

#     reps_per_set = st.session_state.get("reps_per_set", 0)
#     target_sets = st.session_state.get("target_sets", 0)

#     if reps is not None and reps_per_set > 0 and target_sets > 0:
#         sets_completed = reps // reps_per_set
#         #current_set_reps = reps % reps_per_set
#         current_set_reps = (((reps - 1) % reps_per_set) + 1 if reps > 0 else 0)
#         workout_completed = sets_completed >= target_sets 
#     else:
#         sets_completed = 0
#         current_set_reps = 0
#         workout_completed = False

#     st.session_state.sets_completed = sets_completed
#     st.session_state.current_set_reps = current_set_reps
#     st.session_state.workout_completed = workout_completed

#     last_saved_sets = st.session_state.get("last_saved_sets_completed", 0)

#     if target_sets > 0 and reps_per_set > 0 and sets_completed > last_saved_sets:
#         newly_completed = sets_completed - last_saved_sets
#         now_ts = time.time()
#         started_at = st.session_state.get("set_cycle_started_at", now_ts)
#         time_taken = now_ts - started_at
#         user_id = st.session_state.get("user_id", 0)

#         add_exercise(user_id, exercise, newly_completed * reps_per_set, newly_completed, time_taken)

#         if st.session_state.get("voice_pipeline"):
#             result = st.session_state.voice_pipeline.process_event(
#                 event="set_completed",
#                 exercise=exercise,
#                 metrics=latest_metrics,
#             )

#             if result:
#                 st.session_state.audio_to_play, st.session_state.coach_feedback = result

#         st.session_state.set_cycle_started_at = now_ts
#         st.session_state.last_saved_sets_completed = sets_completed

#     if workout_completed and st.session_state.get("workout_started"):
#         st.session_state.workout_started = False

#         if st.session_state.get("voice_pipeline"):
#             result = st.session_state.voice_pipeline.process_event(
#                 event="workout_completed",
#                 exercise=exercise,
#                 metrics=latest_metrics,
#             )

#             if result:
#                 st.session_state.audio_to_play, st.session_state.coach_feedback = result
                
#     pose_detected = latest_metrics.get("pose_detected", True)
    
#     if not pose_detected and st.session_state.get("voice_pipeline") and not workout_completed:
#         result = st.session_state.voice_pipeline.process_event(
#             event="no_pose_detected",
#             exercise=exercise,
#             metrics={"issue": "No pose detected! Please step into the camera frame."},
#         )
    
#         if result:
#             st.session_state.audio_to_play, st.session_state.coach_feedback = result

#     if st.session_state.get("voice_pipeline") and not workout_completed:
#         result = st.session_state.voice_pipeline.process_event(
#             event="ongoing_form_check",
#             exercise=exercise,
#             metrics=latest_metrics,
#         )
        
#         if result:
#             st.session_state.audio_to_play, st.session_state.coach_feedback = result



import streamlit as st
import time
from services.config.workout_config import METRICS_FIELDS
from services.persistence.exercise_repository import add_exercise


def sync_metrics_update(context):

    # 1111111111111111111111111111111111111111
    # FIX-03: Do not process an inactive workout

    if not st.session_state.get("workout_started", False):
        return

    # END FIX-03
    # 1111111111111111111111111111111111111111

    if not context or not hasattr(context, "state") or not context.state.playing:
        return

    processor = getattr(context, "video_processor", None)

    if not processor:
        return

    exercise = st.session_state.get("exercise_type")

    if not exercise:
        return

    processor.set_exercise(exercise)
    latest_metrics = processor.get_latest_metrics()

    if not latest_metrics:
        return

    reps = latest_metrics.get("reps", 0)

    if reps is None:
        reps = 0

    # 1111111111111111111111111111111111111111
    # FIX-04: Validate and limit repetitions to workout target

    reps_per_set = st.session_state.get("reps_per_set", 0)
    target_sets = st.session_state.get("target_sets", 0)

    reps = max(0, reps)

    if reps_per_set > 0 and target_sets > 0:
        total_target_reps = reps_per_set * target_sets
        reps = min(reps, total_target_reps)

    # Keep coaching metrics consistent with displayed reps
    latest_metrics = dict(latest_metrics)
    latest_metrics["reps"] = reps

    # END FIX-04
    # 1111111111111111111111111111111111111111

    st.session_state.reps = reps

    fields = METRICS_FIELDS.get(exercise)

    if not fields:
        return

    for key, default in fields.items():
        st.session_state[key] = latest_metrics.get(key, default)

    reps_per_set = st.session_state.get("reps_per_set", 0)
    target_sets = st.session_state.get("target_sets", 0)

    if reps is not None and reps_per_set > 0 and target_sets > 0:
        sets_completed = reps // reps_per_set

        # Existing corrected modulo calculation
        current_set_reps = (
            ((reps - 1) % reps_per_set) + 1
            if reps > 0 else 0
        )

        workout_completed = sets_completed >= target_sets

    else:
        sets_completed = 0
        current_set_reps = 0
        workout_completed = False

    st.session_state.sets_completed = sets_completed
    st.session_state.current_set_reps = current_set_reps
    st.session_state.workout_completed = workout_completed

    last_saved_sets = st.session_state.get(
        "last_saved_sets_completed", 0
    )

    # 1111111111111111111111111111111111111111
    # FIX-05: Track whether a set has just completed

    set_just_completed = False

    # END FIX-05
    # 1111111111111111111111111111111111111111

    if target_sets > 0 and reps_per_set > 0 and sets_completed > last_saved_sets:

        newly_completed = sets_completed - last_saved_sets
        now_ts = time.time()

        # 1111111111111111111111111111111111111111
        # FIX-06: Prevent invalid workout duration

        started_at = (
            st.session_state.get("set_cycle_started_at")
            or now_ts
        )

        time_taken = max(0.0, now_ts - started_at)

        # END FIX-06
        # 1111111111111111111111111111111111111111

        user_id = st.session_state.get("user_id", 0)

        add_exercise(
            user_id,
            exercise,
            newly_completed * reps_per_set,
            newly_completed,
            time_taken
        )

        # 1111111111111111111111111111111111111111
        # FIX-07: Update saved-set state before voice generation
        # Prevent duplicate history saving if voice fails

        st.session_state.set_cycle_started_at = now_ts
        st.session_state.last_saved_sets_completed = sets_completed

        set_just_completed = True

        # END FIX-07
        # 1111111111111111111111111111111111111111

        # 1111111111111111111111111111111111111111
        # FIX-08: Avoid generating two competing voice cues
        # on the final set

        if (
            st.session_state.get("voice_pipeline")
            and not workout_completed
        ):
            result = st.session_state.voice_pipeline.process_event(
                event="set_completed",
                exercise=exercise,
                metrics=latest_metrics,
            )

            if result:
                st.session_state.audio_to_play, st.session_state.coach_feedback = result

        # END FIX-08
        # 1111111111111111111111111111111111111111

    if workout_completed and st.session_state.get("workout_started"):
        st.session_state.workout_started = False

        if st.session_state.get("voice_pipeline"):
            result = st.session_state.voice_pipeline.process_event(
                event="workout_completed",
                exercise=exercise,
                metrics=latest_metrics,
            )

            if result:
                st.session_state.audio_to_play, st.session_state.coach_feedback = result

        # 1111111111111111111111111111111111111111
        # FIX-09: Stop processing further coaching events
        # after completing the workout

        return

        # END FIX-09
        # 1111111111111111111111111111111111111111

    pose_detected = latest_metrics.get("pose_detected", True)

    # 1111111111111111111111111111111111111111
    # FIX-10: Prevent form checks from overwriting
    # set completion or no-pose voice feedback

    if (
        st.session_state.get("voice_pipeline")
        and not workout_completed
        and not set_just_completed
    ):

        if not pose_detected:
            result = st.session_state.voice_pipeline.process_event(
                event="no_pose_detected",
                exercise=exercise,
                metrics={
                    "issue": "No pose detected! Please step into the camera frame."
                },
            )

        else:
            result = st.session_state.voice_pipeline.process_event(
                event="ongoing_form_check",
                exercise=exercise,
                metrics=latest_metrics,
            )

        if result:
            st.session_state.audio_to_play, st.session_state.coach_feedback = result

    # END FIX-10
    # 1111111111111111111111111111111111111111