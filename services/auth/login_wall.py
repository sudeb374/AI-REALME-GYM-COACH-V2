# import streamlit as st
# from services.persistence.exercise_repository import get_or_create_user

# def render_login_wall():
#     if st.session_state.get("user_id") is not None:
#         return True
    
#     st.title("🏋️‍♂️ AI Real-time GYM Trainer")
#     st.markdown("### Welcome! Please enter a username to start.")

#     with st.form("login_form", clear_on_submit=False):
#         username = st.text_input("Name (unique)", placeholder="unique name e.g. Sudeb Kundu")
#         submit_button = st.form_submit_button("Start Session", width="stretch")

#     if submit_button:
#         if not username:
#             st.error("Name cannot be empty.")
#             return False
#         user = get_or_create_user(username)

#         st.session_state["user_id"] = user["id"]
#         st.session_state["username"] = user["username"]
        

#         st.rerun()

#     return False












import streamlit as st
from services.persistence.exercise_repository import get_or_create_user


def render_login_wall():
    if st.session_state.get("user_id") is not None:
        return True

    # 1111111111111111111111111111111111111111
    # Landing navigation: go home without authenticating.
    if st.button("← Back to Home", key="login_back_to_home"):
        st.session_state.landing_seen = False
        st.rerun()
    # 1111111111111111111111111111111111111111

    st.title("🏋️‍♂️ AI Real-time GYM Trainer")
    st.markdown("### Welcome! Please enter a username to start.")

    with st.form("login_form", clear_on_submit=False):
        username = st.text_input("Name (unique)", placeholder="unique name e.g. Sudeb Kundu")
        submit_button = st.form_submit_button("Start Session", width="stretch")

    if submit_button:
        username = username.strip()
        if not username:
            st.error("Name cannot be empty.")
            return False
        try:
            user = get_or_create_user(username)
            user_id = user["id"]
            saved_username = user["username"]
        except Exception as error:
            print(f"[Login] Failed to start session: {type(error).__name__}", flush=True)
            st.error("Unable to start session. Please try again.")
            return False
        st.session_state["user_id"] = user_id
        st.session_state["username"] = saved_username
        st.rerun()
    return False
