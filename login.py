
# ============================================================
# VEHICLE PRICE PREDICTION SYSTEM
# LOGIN & REGISTRATION MODULE
# ============================================================

import os
import streamlit as st

from database import (
    get_user,
    add_user,
    record_login
)


# ============================================================
# CREATE DEFAULT ADMIN
# ============================================================

def create_default_admin():

    try:

        add_user(
            "admin",
            "admin123",
            "Admin"
        )

    except Exception:

        pass


# ============================================================
# LOGIN USER
# ============================================================

def login_user(username, password):

    username = str(username).strip()
    password = str(password).strip()

    if username == "":

        st.error("Please enter your username.")
        return

    if password == "":

        st.error("Please enter your password.")
        return

    try:

        user_data = get_user(
            username,
            password
        )

        if user_data is None:

            st.error(
                "Invalid username or password."
            )

            return

        logged_username = user_data.get(
            "Username",
            username
        )

        role = user_data.get(
            "Role",
            "User"
        )

        # SESSION LOGIN

        st.session_state.login = True

        st.session_state.username = logged_username

        st.session_state.role = role

        st.session_state.last_activity_update = None

        # RECORD LOGIN ACTIVITY

        try:

            record_login(
                logged_username
            )

        except Exception:

            pass

        st.rerun()

    except Exception as e:

        st.error(
            f"Login error: {e}"
        )


# ============================================================
# REGISTER USER
# ============================================================

def register_user(
    username,
    password,
    confirm_password
):

    username = str(username).strip()
    password = str(password).strip()
    confirm_password = str(confirm_password).strip()

    # USERNAME VALIDATION

    if username == "":

        st.error(
            "Please enter a username."
        )

        return

    if len(username) < 3:

        st.error(
            "Username must contain at least 3 characters."
        )

        return

    if " " in username:

        st.error(
            "Username cannot contain spaces."
        )

        return

    # PASSWORD VALIDATION

    if password == "":

        st.error(
            "Please enter a password."
        )

        return

    if len(password) < 6:

        st.error(
            "Password must contain at least 6 characters."
        )

        return

    if password != confirm_password:

        st.error(
            "Passwords do not match."
        )

        return

    try:

        success = add_user(
            username,
            password,
            "User"
        )

        if success:

            st.success(
                "Account created successfully! Please login now."
            )

        else:

            st.error(
                "Username already exists. Please choose another username."
            )

    except Exception as e:

        st.error(
            f"Registration error: {e}"
        )


# ============================================================
# LOGIN PAGE
# ============================================================

def login_page():

    create_default_admin()

    # ========================================================
    # COMPACT LOGIN AND REGISTER BUTTON STYLE
    # ========================================================

    st.markdown(
        """
        <style>

        div[data-testid="stFormSubmitButton"] button {

            background: linear-gradient(
                135deg,
                #2563EB,
                #1D4ED8
            ) !important;

            color: #000000 !important;

            font-size: 14px !important;

            font-weight: 700 !important;

            width: auto !important;

            min-width: 100px !important;

            height: 36px !important;

            min-height: 36px !important;

            padding: 0.35rem 1rem !important;

            border: none !important;

            border-radius: 9px !important;

            opacity: 1 !important;

            box-shadow: 0 3px 10px
                rgba(37, 99, 235, 0.15) !important;
        }

        div[data-testid="stFormSubmitButton"] button * {

            color: #000000 !important;

            font-size: 14px !important;

            font-weight: 700 !important;

            opacity: 1 !important;
        }

        div[data-testid="stFormSubmitButton"] button:hover {

            background: #1D4ED8 !important;

            transform: translateY(-1px);
        }

        </style>
        """,
        unsafe_allow_html=True
    )

    # ========================================================
    # PAGE HEADER
    # ========================================================

    st.markdown(
        """
        <h1 style="
            color:#0F172A;
            font-size:42px;
            font-weight:800;
            margin-bottom:5px;
        ">
            🚗 Vehicle Price Prediction
        </h1>
        """,
        unsafe_allow_html=True
    )

    # ========================================================
    # TWO COLUMN LAYOUT
    # ========================================================

    left, right = st.columns(
        [1.1, 0.9],
        gap="large"
    )

    # ========================================================
    # LEFT SIDE
    # ========================================================

    with left:

        if os.path.exists("car.png"):

            st.image(
                "car.png",
                use_container_width=True
            )

        else:

            st.warning(
                "car.png image file not found."
            )

        st.markdown(
            """
            <h2 style="
                color:#0F172A;
                font-size:26px;
                font-weight:750;
                margin-top:20px;
                margin-bottom:10px;
            ">
                Find Your Vehicle's True Value
            </h2>
            """,
            unsafe_allow_html=True
        )

    # ========================================================
    # RIGHT SIDE
    # ========================================================

    with right:

        st.markdown(
            """
            <h2 style="
                color:#0F172A;
                font-size:30px;
                font-weight:750;
                margin-bottom:8px;
            ">
                Welcome Back 👋
            </h2>
            """,
            unsafe_allow_html=True
        )

        st.markdown(
            """
            <p style="
                color:#64748B;
                font-size:16px;
                margin-bottom:20px;
            ">
                Login or create a new account to continue.
            </p>
            """,
            unsafe_allow_html=True
        )

        # ====================================================
        # TABS
        # ====================================================

        login_tab, register_tab = st.tabs(
            [
                "🔐 Login",
                "📝 Register"
            ]
        )

        # ====================================================
        # LOGIN TAB
        # ====================================================

        with login_tab:

            with st.form(
                "login_form",
                clear_on_submit=False
            ):

                username = st.text_input(
                    "Username",
                    placeholder="Enter your username",
                    key="login_username"
                )

                password = st.text_input(
                    "Password",
                    type="password",
                    placeholder="Enter your password",
                    key="login_password"
                )

                submitted = st.form_submit_button(
                    "Login",
                    use_container_width=False
                )

                if submitted:

                    login_user(
                        username,
                        password
                    )

        # ====================================================
        # REGISTER TAB
        # ====================================================

        with register_tab:

            with st.form(
                "register_form",
                clear_on_submit=False
            ):

                new_username = st.text_input(
                    "Username",
                    placeholder="Create a username",
                    key="register_username"
                )

                new_password = st.text_input(
                    "Password",
                    type="password",
                    placeholder="Minimum 6 characters",
                    key="register_password"
                )

                confirm_password = st.text_input(
                    "Confirm Password",
                    type="password",
                    placeholder="Re-enter password",
                    key="confirm_password"
                )

                register_submitted = st.form_submit_button(
                    "Create Account",
                    use_container_width=False
                )

                if register_submitted:

                    register_user(
                        new_username,
                        new_password,
                        confirm_password
                    )


# ============================================================
# RUN
# ============================================================

if __name__ == "__main__":

    login_page()
