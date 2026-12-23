# ============================================================
# VEHICLE PRICE PREDICTION SYSTEM
# MAIN APPLICATION
# ============================================================

import os
from datetime import datetime

import streamlit as st

import login
import admin
import user

from database import (
    create_tables,
    update_last_active,
)


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Vehicle Price Prediction",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# CREATE DATABASE TABLES
# ============================================================

create_tables()


# ============================================================
# SESSION STATE DEFAULTS
# ============================================================

defaults = {
    "login": False,
    "username": "",
    "role": "",
    "last_activity_update": None,
}

for key, value in defaults.items():

    if key not in st.session_state:

        st.session_state[key] = value


# ============================================================
# LOAD CSS FILE
# ============================================================

def load_css():

    css_file = "style.css"

    if os.path.exists(css_file):

        try:

            with open(
                css_file,
                "r",
                encoding="utf-8"
            ) as file:

                css = file.read()

                st.markdown(
                    f"""
                    <style>
                    {css}
                    </style>
                    """,
                    unsafe_allow_html=True
                )

        except Exception as e:

            print(f"CSS Loading Error: {e}")


# Load CSS once
load_css()


# ============================================================
# UPDATE USER ACTIVITY
# ============================================================

def update_activity():

    # Check user login
    if not st.session_state.login:
        return

    username = str(
        st.session_state.username
    ).strip()

    # Check username
    if not username:
        return

    now = datetime.now()

    last_update = st.session_state.last_activity_update

    # Update activity every 30 seconds
    if (
        last_update is None
        or (now - last_update).total_seconds() >= 30
    ):

        try:

            update_last_active(username)

            st.session_state.last_activity_update = now

        except Exception:
            pass


# ============================================================
# MAIN APPLICATION ROUTER
# ============================================================

def main():

    # --------------------------------------------------------
    # UPDATE USER ACTIVITY
    # --------------------------------------------------------

    update_activity()


    # --------------------------------------------------------
    # LOGIN PAGE
    # --------------------------------------------------------

    if not st.session_state.login:

        login.login_page()

        return


    # --------------------------------------------------------
    # GET USER ROLE
    # --------------------------------------------------------

    role = str(
        st.session_state.role
    ).strip().lower()


    # --------------------------------------------------------
    # ADMIN PANEL
    # --------------------------------------------------------

    if role == "admin":

        admin.admin_page()

        return


    # --------------------------------------------------------
    # USER PANEL
    # --------------------------------------------------------

    if role == "user":

        user.user_page()

        return


    # --------------------------------------------------------
    # INVALID SESSION
    # --------------------------------------------------------

    st.session_state.login = False

    st.session_state.username = ""

    st.session_state.role = ""

    st.session_state.last_activity_update = None

    st.rerun()


# ============================================================
# RUN APPLICATION
# ============================================================

if __name__ == "__main__":

    main()