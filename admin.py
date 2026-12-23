# ============================================================
# VEHICLE PRICE PREDICTION SYSTEM
# ADMIN MODULE - API FREE
# ============================================================

from datetime import datetime

import pandas as pd
import streamlit as st

from database import (
    get_all_users,
    delete_user,
    get_login_activity,
    search_predictions,
    update_prediction,
    delete_prediction,
    get_prediction_statistics,
    update_system_status,
    record_logout,
)

from utils import load_dataset, load_model


# ============================================================
# LOAD DATASET AND MODEL
# ============================================================

dataset_result = load_dataset()

if isinstance(dataset_result, tuple):
    dataset = dataset_result[0]
else:
    dataset = dataset_result


model_result = load_model()

if isinstance(model_result, tuple):
    model = model_result[0]
else:
    model = model_result


# ============================================================
# ADMIN PAGE
# ============================================================

def show_admin():

    # --------------------------------------------------------
    # SIDEBAR
    # --------------------------------------------------------

    st.sidebar.markdown("## 👑 Admin Panel")

    st.sidebar.caption(
        f"Welcome, {st.session_state.username}"
    )

    st.sidebar.divider()

    menu = st.sidebar.radio(
        "Navigation",
        [
            "📊 Dashboard",
            "👥 Registered Users",
            "🟢 Login Activity",
            "📋 All Prediction History",
            "📁 Dataset",
            "⚙️ System Status",
            "🚪 Logout",
        ],
        label_visibility="collapsed"
    )


    # ========================================================
    # DASHBOARD
    # ========================================================

    if menu == "📊 Dashboard":

        st.title("📊 Admin Dashboard")

        st.caption(
            "Overview of vehicle price predictions."
        )

        try:
            stats = get_prediction_statistics() or {}

        except Exception:
            stats = {}


        total = stats.get(
            "total_predictions",
            0
        ) or 0

        average = stats.get(
            "average_price",
            0
        ) or 0

        highest = stats.get(
            "highest_price",
            0
        ) or 0

        lowest = stats.get(
            "lowest_price",
            0
        ) or 0


        # Prediction Statistics

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "Total Predictions",
            f"{int(total):,}"
        )

        c2.metric(
            "Average Price",
            f"₹ {float(average):,.0f}"
        )

        c3.metric(
            "Highest Price",
            f"₹ {float(highest):,.0f}"
        )

        c4.metric(
            "Lowest Price",
            f"₹ {float(lowest):,.0f}"
        )

        st.divider()


        # Load Prediction History

        try:
            history = search_predictions("") or []

        except Exception:
            history = []


        if history:

            prediction_df = pd.DataFrame(history)


            # Predictions by Brand

            st.subheader("🚗 Predictions by Brand")

            if "Brand" in prediction_df.columns:

                brand_data = (
                    prediction_df["Brand"]
                    .astype(str)
                    .str.strip()
                    .replace("", "Unknown")
                    .value_counts()
                    .reset_index()
                )

                brand_data.columns = [
                    "Brand",
                    "Predictions"
                ]

                st.bar_chart(
                    brand_data.set_index("Brand"),
                    height=350
                )

            else:

                st.info(
                    "Brand data is not available."
                )

            st.divider()


            # Predictions by Model

            st.subheader("🚘 Predictions by Model")

            if "Model" in prediction_df.columns:

                model_data = (
                    prediction_df["Model"]
                    .astype(str)
                    .str.strip()
                    .replace("", "Unknown")
                    .value_counts()
                    .reset_index()
                )

                model_data.columns = [
                    "Model",
                    "Predictions"
                ]

                st.bar_chart(
                    model_data.set_index("Model"),
                    height=350
                )

            else:

                st.info(
                    "Model data is not available."
                )

            st.divider()


            # Predicted Price Range

            st.subheader("💰 Predicted Price Range")

            if "Predicted_Price" in prediction_df.columns:

                prices = pd.to_numeric(
                    prediction_df["Predicted_Price"],
                    errors="coerce"
                ).dropna()


                if not prices.empty:

                    price_ranges = pd.cut(
                        prices,
                        bins=[
                            0,
                            500000,
                            1000000,
                            1500000,
                            2000000,
                            float("inf")
                        ],
                        labels=[
                            "₹0–5 Lakh",
                            "₹5–10 Lakh",
                            "₹10–15 Lakh",
                            "₹15–20 Lakh",
                            "₹20+ Lakh"
                        ],
                        right=False
                    )


                    range_data = (
                        price_ranges
                        .value_counts()
                        .sort_index()
                        .reset_index()
                    )

                    range_data.columns = [
                        "Price Range",
                        "Predictions"
                    ]


                    st.bar_chart(
                        range_data.set_index(
                            "Price Range"
                        ),
                        height=350
                    )

                else:

                    st.info(
                        "No valid predicted price data available."
                    )

            else:

                st.info(
                    "Predicted price data is not available."
                )

        else:

            st.info(
                "No prediction data available yet."
            )


    # ========================================================
    # REGISTERED USERS
    # ========================================================

    elif menu == "👥 Registered Users":

        st.title("👥 Registered Users")

        st.caption(
            "View and manage registered users."
        )


        try:
            users = get_all_users() or []

        except Exception:
            users = []


        if users:

            df = pd.DataFrame(users)


            normal_users = [
                user["Username"]
                for user in users
                if str(
                    user.get("Role", "User")
                ).lower() == "user"
            ]


            c1, c2 = st.columns(2)

            c1.metric(
                "Total Users",
                len(df)
            )

            c2.metric(
                "Normal Users",
                len(normal_users)
            )

            st.divider()


            st.subheader("Registered User List")

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

            st.divider()


            st.subheader("🗑️ Delete User")


            if normal_users:

                selected_user = st.selectbox(
                    "Select User",
                    normal_users,
                    key="delete_user_select"
                )

                confirm_delete = st.checkbox(
                    f"Confirm deletion of {selected_user}"
                )


                if st.button(
                    "Delete Selected User",
                    type="primary"
                ):

                    if not confirm_delete:

                        st.warning(
                            "Please confirm user deletion."
                        )

                    else:

                        try:

                            deleted = delete_user(
                                selected_user
                            )

                            if deleted:

                                st.success(
                                    f"User '{selected_user}' deleted successfully."
                                )

                                st.rerun()

                            else:

                                st.error(
                                    "Unable to delete user."
                                )

                        except Exception as e:

                            st.error(
                                f"Unable to delete user: {e}"
                            )

            else:

                st.info(
                    "No normal users available."
                )

        else:

            st.info(
                "No registered users found."
            )


    # ========================================================
    # LOGIN ACTIVITY
    # ========================================================

    elif menu == "🟢 Login Activity":

        st.title("🟢 User Login Activity")

        st.caption(
            "Monitor user login and active status."
        )


        try:
            activity = get_login_activity() or []

        except Exception:
            activity = []


        if activity:

            df = pd.DataFrame(activity)

            now = datetime.now()


            def get_status(row):

                if str(
                    row.get("Status", "Offline")
                ).lower() == "offline":

                    return "Offline"


                try:

                    last_active = datetime.strptime(
                        str(row["Last_Active"]),
                        "%Y-%m-%d %H:%M:%S"
                    )

                    seconds = (
                        now - last_active
                    ).total_seconds()


                    if seconds <= 120:

                        return "Active"


                    return "Offline"

                except Exception:

                    return "Offline"


            df["Status"] = df.apply(
                get_status,
                axis=1
            )


            active = len(
                df[df["Status"] == "Active"]
            )

            offline = len(
                df[df["Status"] == "Offline"]
            )


            c1, c2 = st.columns(2)

            c1.metric(
                "🟢 Active Users",
                active
            )

            c2.metric(
                "⚪ Offline Users",
                offline
            )

            st.divider()


            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info(
                "No login activity available."
            )


    # ========================================================
    # ALL PREDICTION HISTORY
    # ========================================================

    elif menu == "📋 All Prediction History":

        st.title("📋 All Prediction History")

        st.caption(
            "Search, update and manage predictions."
        )


        search_username = st.text_input(
            "🔍 Search by Username",
            placeholder="Enter username"
        )


        try:

            history = search_predictions(
                search_username
            ) or []

        except Exception:

            history = []


        if history:

            df = pd.DataFrame(history)


            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )


            ids = [
                row["id"]
                for row in history
            ]

            st.divider()


            # Update Prediction

            st.subheader("✏️ Update Prediction")

            selected_id = st.selectbox(
                "Select Prediction ID",
                ids,
                key="update_prediction_id"
            )


            selected = next(
                (
                    row
                    for row in history
                    if row["id"] == selected_id
                ),
                None
            )


            if selected:

                old_price = float(
                    selected.get(
                        "Predicted_Price",
                        0
                    )
                )


                new_price = st.number_input(
                    "New Predicted Price",
                    min_value=0.0,
                    value=old_price,
                    step=1000.0
                )


                if st.button(
                    "Update Prediction",
                    type="primary"
                ):

                    try:

                        updated = update_prediction(
                            selected_id,
                            new_price
                        )

                        if updated:

                            st.success(
                                "Prediction updated successfully."
                            )

                            st.rerun()

                        else:

                            st.error(
                                "Prediction update failed."
                            )

                    except Exception as e:

                        st.error(str(e))


            st.divider()


            # Delete Prediction

            st.subheader("🗑️ Delete Prediction")

            delete_id = st.selectbox(
                "Select Prediction ID to Delete",
                ids,
                key="delete_prediction_id"
            )


            confirm_prediction_delete = st.checkbox(
                "Confirm prediction deletion"
            )


            if st.button(
                "Delete Prediction"
            ):

                if not confirm_prediction_delete:

                    st.warning(
                        "Please confirm prediction deletion."
                    )

                else:

                    try:

                        deleted = delete_prediction(
                            delete_id
                        )

                        if deleted:

                            st.success(
                                "Prediction deleted successfully."
                            )

                            st.rerun()

                        else:

                            st.error(
                                "Prediction deletion failed."
                            )

                    except Exception as e:

                        st.error(str(e))

        else:

            st.info(
                "No prediction history found."
            )


    # ========================================================
    # DATASET
    # ========================================================

    elif menu == "📁 Dataset":

        st.title("📁 Dataset Information")

        st.caption(
            "Explore the vehicle dataset and its structure."
        )


        if dataset is not None:

            df = dataset


            c1, c2, c3, c4 = st.columns(4)

            c1.metric(
                "Total Records",
                f"{len(df):,}"
            )

            c2.metric(
                "Total Columns",
                len(df.columns)
            )

            c3.metric(
                "Missing Values",
                int(df.isnull().sum().sum())
            )

            c4.metric(
                "Duplicate Rows",
                int(df.duplicated().sum())
            )

            st.divider()


            # Dataset Columns

            st.subheader("📋 Dataset Columns")

            columns_df = pd.DataFrame({

                "Column Name": df.columns,

                "Data Type": [
                    str(dtype)
                    for dtype in df.dtypes
                ],

                "Missing Values": [
                    int(df[col].isnull().sum())
                    for col in df.columns
                ]

            })


            st.dataframe(
                columns_df,
                use_container_width=True,
                hide_index=True
            )

            st.divider()


            # Dataset Preview

            st.subheader("👀 Dataset Preview")

            rows = st.slider(
                "Number of rows",
                min_value=5,
                max_value=min(
                    50,
                    max(5, len(df))
                ),
                value=min(
                    20,
                    max(5, len(df))
                ),
                step=5
            )


            st.dataframe(
                df.head(rows),
                use_container_width=True,
                hide_index=True
            )

            st.divider()


            # Numeric Summary

            st.subheader("📊 Numeric Data Summary")

            numeric = df.select_dtypes(
                include="number"
            )


            if not numeric.empty:

                st.dataframe(
                    numeric.describe().round(2),
                    use_container_width=True
                )

            else:

                st.info(
                    "No numeric columns found."
                )

            st.divider()


            # Target Column

            st.subheader("🎯 Target Column")

            target = None
            target_name = None


            if "Selling_Price" in df.columns:

                target_name = "Selling_Price"

                target = pd.to_numeric(
                    df["Selling_Price"],
                    errors="coerce"
                ).dropna()


            elif "Price" in df.columns:

                target_name = "Price"

                target = pd.to_numeric(
                    df["Price"],
                    errors="coerce"
                ).dropna()


            if target is not None and not target.empty:

                st.success(
                    f"Target column found: {target_name}"
                )


                c1, c2, c3 = st.columns(3)

                c1.metric(
                    "Minimum Price",
                    f"₹ {target.min():,.0f}"
                )

                c2.metric(
                    "Average Price",
                    f"₹ {target.mean():,.0f}"
                )

                c3.metric(
                    "Maximum Price",
                    f"₹ {target.max():,.0f}"
                )

            else:

                st.error(
                    "Price target column was not found."
                )


            st.caption(
                "Dataset: clean_vehicle_dataset.csv"
            )

        else:

            st.warning(
                "Clean vehicle dataset was not found."
            )


    # ========================================================
    # SYSTEM STATUS
    # ========================================================

    elif menu == "⚙️ System Status":

        st.title("⚙️ System Status")

        st.caption(
            "Current status of database, dataset and model."
        )


        database_ok = False


        try:

            database_ok = (
                get_prediction_statistics()
                is not None
            )

        except Exception:

            database_ok = False


        model_ok = model is not None

        dataset_ok = dataset is not None


        # Save Current Status

        try:

            update_system_status(
                "Database",
                "Online"
                if database_ok
                else "Offline"
            )

            update_system_status(
                "Model",
                "Loaded"
                if model_ok
                else "Not Loaded"
            )

            update_system_status(
                "Dataset",
                "Loaded"
                if dataset_ok
                else "Not Found"
            )

        except Exception:

            pass


        c1, c2, c3 = st.columns(3)


        c1.metric(
            "Database",
            "🟢 Connected"
            if database_ok
            else "🔴 Offline"
        )

        c2.metric(
            "Model",
            "🟢 Loaded"
            if model_ok
            else "🔴 Not Loaded"
        )

        c3.metric(
            "Dataset",
            "🟢 Loaded"
            if dataset_ok
            else "🔴 Not Found"
        )

        st.divider()


        if database_ok:

            st.success(
                "SQLite database is connected."
            )

        else:

            st.error(
                "Unable to connect to SQLite database."
            )


        if model_ok:

            st.success(
                "Machine Learning model loaded successfully."
            )

        else:

            st.warning(
                "Machine Learning model file was not found."
            )


        if dataset_ok:

            st.success(
                "Clean vehicle dataset loaded successfully."
            )

        else:

            st.warning(
                "Clean vehicle dataset was not found."
            )


    # ========================================================
    # LOGOUT
    # ========================================================

    elif menu == "🚪 Logout":

        try:

            record_logout(
                st.session_state.username
            )

        except Exception:

            pass


        st.session_state.login = False
        st.session_state.role = ""
        st.session_state.username = ""
        st.session_state.last_activity_update = None

        st.success(
            "Logged out successfully."
        )

        st.rerun()


# ============================================================
# COMPATIBILITY FUNCTION
# ============================================================

def admin_page():

    show_admin()