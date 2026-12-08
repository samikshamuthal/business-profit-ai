
import streamlit as st

from database.db_manager import (
    get_activity_history,
    clear_all_history
)


def show_history_page():

    st.title("📜 Business Activity History")

    st.write(
        "View your uploaded files, cleaning activities, and predictions."
    )

    # Get logged-in user's ID
    user_id = st.session_state.get("user_id")

    if user_id is None:
        st.error("Please log in to view your history.")
        return

    # Get only this user's history
    user_id = st.session_state.get("user_id")
    history = get_activity_history(user_id)

    if history.empty:

        st.info("No activity history available yet.")

    else:

        st.dataframe(
            history,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            label="⬇️ Download History",
            data=history.to_csv(index=False),
            file_name="business_activity_history.csv",
            mime="text/csv"
        )

    st.markdown("---")

    st.subheader("🗑️ Manage History")

    confirm_delete = st.checkbox(
        "I understand that my history records will be permanently deleted."
    )

    if st.button("🗑️ Delete My History", type="primary"):

        if confirm_delete:

            clear_all_history(user_id)

            st.success("Your history has been deleted successfully!")

            st.rerun()

        else:

            st.warning("Please confirm before deleting history.")
