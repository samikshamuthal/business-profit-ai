
import streamlit as st
from database.auth_manager import (
    register_user,
    login_user,
    request_password_reset,
    reset_password
)

def show_auth_page():

    st.title("🔐 Business AI Account")
    st.write("Login or create your account to continue.")

    login_tab, register_tab, forgot_tab = st.tabs(
    ["Login", "Register", "Forgot Password"]
    )

    # LOGIN
    with login_tab:
        st.subheader("Welcome Back")

        with st.form("login_form"):
            email = st.text_input("Email Address")
            password = st.text_input("Password", type="password")
            login_button = st.form_submit_button("Login")

            if login_button:
                if email and password:
                    try:
                        user_id = login_user(email, password)

                        if user_id:
                            st.session_state["user_id"] = user_id
                            st.session_state["logged_in"] = True
                            st.success("Login successful!")
                            st.rerun()
                        else:
                            st.error("Invalid email or password.")

                    except Exception as e:
                        st.error(f"Login error: {e}")
                else:
                    st.warning("Please enter email and password.")

    # REGISTER
    with register_tab:
        st.subheader("Create New Account")

        with st.form("register_form"):
            new_email = st.text_input("Email Address", key="register_email")
            new_password = st.text_input(
                "Password",
                type="password",
                key="register_password"
            )
            confirm_password = st.text_input(
                "Confirm Password",
                type="password"
            )

            register_button = st.form_submit_button("Create Account")

            if register_button:
                if not new_email or not new_password:
                    st.warning("Please fill all fields.")

                elif new_password != confirm_password:
                    st.error("Passwords do not match.")

                elif len(new_password) < 8:
                    st.error("Password must contain at least 8 characters.")

                else:
                    try:
                        register_user(new_email, new_password)
                        st.success("Account created successfully! Please login.")

                    except Exception:
                        st.error("This email may already be registered.")




    # FORGOT PASSWORD
    with forgot_tab:
        st.subheader("Reset Your Password")

        with st.form("forgot_password_form"):
            reset_email = st.text_input("Registered Email Address")
            send_button = st.form_submit_button("Send OTP")

            if send_button:
                if not reset_email:
                    st.warning("Please enter your email address.")
                else:
                    try:
                        request_password_reset(reset_email)
                        st.session_state["reset_email"] = reset_email.strip().lower()
                        st.session_state["otp_sent"] = True

                        st.success(
                            "If this email is registered, a password reset OTP has been sent."
                        )

                    except Exception as e:
                        st.error(f"Unable to send OTP: {e}")

        if st.session_state.get("otp_sent", False):

            st.markdown("---")
            st.write("Enter the OTP sent to your email and create a new password.")

            with st.form("reset_password_form"):
                otp = st.text_input("Enter 6-digit OTP", max_chars=6)
                new_password = st.text_input(
                    "New Password",
                    type="password"
                )
                confirm_new_password = st.text_input(
                    "Confirm New Password",
                    type="password"
                )

                reset_button = st.form_submit_button("Reset Password")

                if reset_button:
                    if not otp or not new_password or not confirm_new_password:
                        st.warning("Please fill all fields.")

                    elif not otp.isdigit() or len(otp) != 6:
                        st.error("Please enter a valid 6-digit OTP.")

                    elif len(new_password) < 8:
                        st.error("Password must contain at least 8 characters.")

                    elif new_password != confirm_new_password:
                        st.error("Passwords do not match.")

                    else:
                        try:
                            success = reset_password(
                                st.session_state["reset_email"],
                                otp,
                                new_password
                            )

                            if success:
                                st.success("Password reset successfully! Please log in.")
                                st.session_state["otp_sent"] = False
                                st.session_state.pop("reset_email", None)
                            else:
                                st.error("Invalid or expired OTP. Request a new OTP.")

                        except Exception as e:
                            st.error(f"Password reset error: {e}")
