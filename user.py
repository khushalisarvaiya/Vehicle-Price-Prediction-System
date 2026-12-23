# ============================================================
# VEHICLE PRICE PREDICTION SYSTEM
# USER MODULE - API FREE
# FINAL CLEAN VERSION
# ============================================================

from datetime import datetime

import pandas as pd
import streamlit as st

from database import (
    insert_prediction,
    get_user_predictions,
    record_logout,
)

from utils import (
    load_dataset,
    load_model,
    column,
    unique_values,
    get_vehicle_data,
    predict_price,
)


# ============================================================
# LOAD DATASET AND MODEL
# ============================================================

dataset, dataset_file = load_dataset()
model, model_file = load_model()


# ============================================================
# GET MODELS FOR SELECTED BRAND
# ============================================================

def get_brand_models(brand):

    if dataset is None:
        return []

    brand_column = column(
        dataset,
        "Brand",
        "brand"
    )

    model_column = column(
        dataset,
        "Model",
        "model"
    )

    if not brand_column or not model_column:
        return []

    brand_data = dataset[
        dataset[brand_column]
        .astype(str)
        .str.strip()
        .str.casefold()
        ==
        str(brand)
        .strip()
        .casefold()
    ]

    models = (
        brand_data[model_column]
        .dropna()
        .astype(str)
        .str.strip()
        .unique()
        .tolist()
    )

    return sorted(models)


# ============================================================
# GET NUMERIC VALUES
# ============================================================

def get_numeric_values(df, *column_names):

    if df is None or df.empty:
        return []

    col = column(
        df,
        *column_names
    )

    if not col:
        return []

    values = pd.to_numeric(
        df[col],
        errors="coerce"
    ).dropna()

    if values.empty:
        return []

    return sorted(
        values.unique().tolist()
    )


# ============================================================
# GET OWNER VALUES
# ============================================================

def get_owner_values(df):

    owner_col = column(
        df,
        "owner",
        "Owner"
    )

    if not owner_col:
        return [1, 2, 3, 4]

    owners = pd.to_numeric(
        df[owner_col],
        errors="coerce"
    ).dropna()

    if owners.empty:
        return [1, 2, 3, 4]

    values = sorted(
        owners.astype(int)
        .unique()
        .tolist()
    )

    return values if values else [1, 2, 3, 4]


# ============================================================
# LOGOUT USER
# ============================================================

def logout_user():

    username = st.session_state.get(
        "username",
        ""
    )

    try:

        if username:
            record_logout(username)

    except Exception:
        pass

    st.session_state.login = False
    st.session_state.role = ""
    st.session_state.username = ""
    st.session_state.last_activity_update = None

    st.rerun()


# ============================================================
# PREDICT PRICE PAGE
# ============================================================

def predict_page():

    username = st.session_state.get(
        "username",
        "User"
    )

    # --------------------------------------------------------
    # PAGE HEADER
    # --------------------------------------------------------

    st.title("🚗 Vehicle Price Prediction")

    st.write(
        f"Welcome, **{username}** 👋"
    )

    st.caption(
        "Enter your vehicle details to estimate its market selling price."
    )

    st.divider()


    # --------------------------------------------------------
    # CHECK DATASET
    # --------------------------------------------------------

    if dataset is None:

        st.error(
            "Clean vehicle dataset not found."
        )

        return


    # --------------------------------------------------------
    # CHECK MODEL
    # --------------------------------------------------------

    if model is None:

        st.error(
            "Machine Learning model not found."
        )

        return


    # --------------------------------------------------------
    # GET BRANDS
    # --------------------------------------------------------

    brands = unique_values(
        dataset,
        "Brand",
        "brand"
    )

    if not brands:

        st.error(
            "No brands found in dataset."
        )

        return


    # ========================================================
    # VEHICLE DETAILS
    # ========================================================

    st.subheader(
        "🚘 Vehicle Details"
    )

    st.caption(
        "Select your vehicle information."
    )


    # --------------------------------------------------------
    # BRAND
    # --------------------------------------------------------

    brand = st.selectbox(
        "🚘 Brand",
        brands,
        key="user_brand"
    )


    # --------------------------------------------------------
    # MODEL
    # --------------------------------------------------------

    models = get_brand_models(
        brand
    )

    if not models:

        st.error(
            f"No models found for {brand}."
        )

        return


    model_name = st.selectbox(
        "🚗 Model",
        models,
        key=f"user_model_{brand}"
    )


    # --------------------------------------------------------
    # VEHICLE DATA
    # --------------------------------------------------------

    vehicle = get_vehicle_data(
        dataset,
        brand,
        model_name
    )

    if vehicle is None or vehicle.empty:

        st.error(
            "Vehicle data not found."
        )

        return


    # --------------------------------------------------------
    # FIND COLUMNS
    # --------------------------------------------------------

    year_col = column(
        vehicle,
        "Year",
        "year"
    )

    engine_col = column(
        vehicle,
        "Engine Size",
        "Engine_Size",
        "engine"
    )

    mileage_col = column(
        vehicle,
        "Mileage",
        "Kilometer_Driven",
        "mileage"
    )


    # ========================================================
    # TWO COLUMNS
    # ========================================================

    col1, col2 = st.columns(2)


    # ========================================================
    # LEFT COLUMN
    # ========================================================

    with col1:


        # ----------------------------------------------------
        # YEAR
        # ----------------------------------------------------

        if year_col:

            years = pd.to_numeric(
                vehicle[year_col],
                errors="coerce"
            ).dropna()

            years = sorted(
                years.astype(int)
                .unique()
                .tolist(),
                reverse=True
            )

            if years:

                year = st.selectbox(
                    "📅 Year",
                    years,
                    key="user_year"
                )

            else:

                year = st.number_input(
                    "📅 Year",
                    min_value=1990,
                    max_value=datetime.now().year,
                    value=2020,
                    key="user_year_input"
                )

        else:

            year = st.number_input(
                "📅 Year",
                min_value=1990,
                max_value=datetime.now().year,
                value=2020,
                key="user_year_input"
            )


        # ----------------------------------------------------
        # ENGINE SIZE
        # ----------------------------------------------------

        if engine_col:

            engines = pd.to_numeric(
                vehicle[engine_col],
                errors="coerce"
            ).dropna()

            engines = sorted(
                engines.unique().tolist()
            )

            if engines:

                engine = st.selectbox(
                    "⚙️ Engine Size",
                    engines,
                    key="user_engine"
                )

            else:

                engine = st.number_input(
                    "⚙️ Engine Size",
                    min_value=0.1,
                    value=1.5,
                    step=0.1,
                    key="user_engine_input"
                )

        else:

            engine = st.number_input(
                "⚙️ Engine Size",
                min_value=0.1,
                value=1.5,
                step=0.1,
                key="user_engine_input"
            )


        # ----------------------------------------------------
        # MILEAGE
        # ----------------------------------------------------

        if mileage_col:

            mileage_values = pd.to_numeric(
                vehicle[mileage_col],
                errors="coerce"
            ).dropna()

            if not mileage_values.empty:

                minimum = int(
                    mileage_values.min()
                )

                maximum = int(
                    mileage_values.max()
                )

                if maximum > minimum:

                    mileage = st.number_input(
                        "🛣️ Mileage (KM)",
                        min_value=minimum,
                        max_value=maximum,
                        value=(minimum + maximum) // 2,
                        step=max(
                            1,
                            (maximum - minimum) // 100
                        ),
                        key="user_mileage"
                    )

                else:

                    mileage = minimum

            else:

                mileage = st.number_input(
                    "🛣️ Mileage (KM)",
                    min_value=0,
                    value=50000,
                    step=1000,
                    key="user_mileage_input"
                )

        else:

            mileage = st.number_input(
                "🛣️ Mileage (KM)",
                min_value=0,
                value=50000,
                step=1000,
                key="user_mileage_input"
            )


    # ========================================================
    # RIGHT COLUMN
    # ========================================================

    with col2:


        # ----------------------------------------------------
        # FUEL TYPE
        # ----------------------------------------------------

        fuels = unique_values(
            vehicle,
            "Fuel Type",
            "Fuel_Type",
            "fuel"
        )

        if not fuels:

            fuels = [
                "Petrol",
                "Diesel",
                "CNG",
                "Electric"
            ]

        fuel = st.selectbox(
            "⛽ Fuel Type",
            fuels,
            key="user_fuel"
        )


        # ----------------------------------------------------
        # TRANSMISSION
        # ----------------------------------------------------

        transmissions = unique_values(
            vehicle,
            "Transmission",
            "transmission"
        )

        if not transmissions:

            transmissions = [
                "Manual",
                "Automatic"
            ]

        transmission = st.selectbox(
            "⚙️ Transmission",
            transmissions,
            key="user_transmission"
        )


        # ----------------------------------------------------
        # CONDITION
        # ----------------------------------------------------

        conditions = unique_values(
            vehicle,
            "Condition",
            "condition"
        )

        if not conditions:

            conditions = [
                "Excellent",
                "Good",
                "Average",
                "Poor"
            ]

        condition = st.selectbox(
            "✨ Condition",
            conditions,
            key="user_condition"
        )


        # ----------------------------------------------------
        # OWNER
        # ----------------------------------------------------

        owners = get_owner_values(
            vehicle
        )

        owner = st.selectbox(
            "👤 Previous Owners",
            owners,
            key="user_owner"
        )


    # ========================================================
    # SELECTED VEHICLE SUMMARY
    # ========================================================

    st.divider()

    st.subheader(
        "📋 Selected Vehicle"
    )

    summary_col1, summary_col2, summary_col3 = st.columns(3)

    with summary_col1:

        st.write(
            f"**Brand:** {brand}"
        )

        st.write(
            f"**Model:** {model_name}"
        )

        st.write(
            f"**Year:** {year}"
        )

    with summary_col2:

        st.write(
            f"**Engine:** {engine}"
        )

        st.write(
            f"**Mileage:** {int(mileage):,} KM"
        )

        st.write(
            f"**Fuel:** {fuel}"
        )

    with summary_col3:

        st.write(
            f"**Transmission:** {transmission}"
        )

        st.write(
            f"**Condition:** {condition}"
        )

        st.write(
            f"**Previous Owners:** {owner}"
        )


    st.write("")


    # ========================================================
    # PREDICT BUTTON
    # ========================================================

    if st.button(
        "💰 Predict Vehicle Price",
        use_container_width=True,
        type="primary"
    ):

        try:


            # ------------------------------------------------
            # VALIDATION
            # ------------------------------------------------

            if int(year) > datetime.now().year:

                st.error(
                    "Vehicle year cannot be in the future."
                )

                return


            if float(engine) <= 0:

                st.error(
                    "Engine size must be greater than 0."
                )

                return


            if float(mileage) < 0:

                st.error(
                    "Mileage cannot be negative."
                )

                return


            # ------------------------------------------------
            # PREDICT PRICE
            # ------------------------------------------------

            price = predict_price(
                model=model,
                brand=brand,
                model_name=model_name,
                year=int(year),
                engine=float(engine),
                fuel=str(fuel),
                transmission=str(transmission),
                mileage=float(mileage),
                condition=str(condition),
                owner=int(owner)
            )


            # ------------------------------------------------
            # VALIDATE RESULT
            # ------------------------------------------------

            if price is None or pd.isna(price):

                st.error(
                    "Unable to generate prediction."
                )

                return


            if price <= 0:

                st.error(
                    "Invalid predicted price."
                )

                return


            # ------------------------------------------------
            # SAVE HISTORY
            # ------------------------------------------------

            saved = False

            try:

                insert_prediction(
                    username,
                    brand,
                    model_name,
                    int(year),
                    float(price)
                )

                saved = True

            except Exception as e:

                st.warning(
                    f"Prediction generated but history was not saved: {e}"
                )


            # =================================================
            # SHOW RESULT
            # =================================================

            st.divider()

            st.success(
                "Prediction generated successfully!"
            )

            result_col1, result_col2 = st.columns(
                [1, 2]
            )

            with result_col1:

                st.metric(
                    "Estimated Selling Price",
                    f"₹ {price:,.0f}"
                )


            if saved:

                st.success(
                    "Prediction saved to your history."
                )


        except Exception as e:

            st.error(
                f"Prediction Error: {e}"
            )


# ============================================================
# COMPARE VEHICLE INPUTS
# ============================================================

def compare_vehicle_inputs(prefix):

    brands = unique_values(
        dataset,
        "Brand",
        "brand"
    )

    if not brands:

        st.error(
            "No brands found in dataset."
        )

        return None


    # --------------------------------------------------------
    # BRAND
    # --------------------------------------------------------

    brand = st.selectbox(
        "Brand",
        brands,
        key=f"{prefix}_brand"
    )


    # --------------------------------------------------------
    # MODEL
    # --------------------------------------------------------

    models = get_brand_models(
        brand
    )

    if not models:

        st.warning(
            f"No models found for {brand}."
        )

        return None


    model_name = st.selectbox(
        "Model",
        models,
        key=f"{prefix}_model"
    )


    # --------------------------------------------------------
    # GET VEHICLE DATA
    # --------------------------------------------------------

    vehicle = get_vehicle_data(
        dataset,
        brand,
        model_name
    )


    # --------------------------------------------------------
    # YEAR
    # --------------------------------------------------------

    year_values = get_numeric_values(
        vehicle,
        "Year",
        "year"
    )

    if year_values:

        year = st.selectbox(
            "Year",
            sorted(
                [int(x) for x in year_values],
                reverse=True
            ),
            key=f"{prefix}_year"
        )

    else:

        year = st.number_input(
            "Year",
            min_value=1990,
            max_value=datetime.now().year,
            value=2020,
            key=f"{prefix}_year"
        )


    # --------------------------------------------------------
    # ENGINE
    # --------------------------------------------------------

    engine_values = get_numeric_values(
        vehicle,
        "Engine Size",
        "Engine_Size",
        "engine"
    )

    if engine_values:

        engine = st.selectbox(
            "Engine Size",
            engine_values,
            key=f"{prefix}_engine"
        )

    else:

        engine = st.number_input(
            "Engine Size",
            min_value=0.1,
            value=1.5,
            step=0.1,
            key=f"{prefix}_engine"
        )


    # --------------------------------------------------------
    # FUEL
    # --------------------------------------------------------

    fuels = unique_values(
        vehicle,
        "Fuel Type",
        "Fuel_Type",
        "fuel"
    )

    if not fuels:

        fuels = [
            "Petrol",
            "Diesel",
            "CNG",
            "Electric"
        ]

    fuel = st.selectbox(
        "Fuel Type",
        fuels,
        key=f"{prefix}_fuel"
    )


    # --------------------------------------------------------
    # TRANSMISSION
    # --------------------------------------------------------

    transmissions = unique_values(
        vehicle,
        "Transmission",
        "transmission"
    )

    if not transmissions:

        transmissions = [
            "Manual",
            "Automatic"
        ]

    transmission = st.selectbox(
        "Transmission",
        transmissions,
        key=f"{prefix}_transmission"
    )


    # --------------------------------------------------------
    # MILEAGE
    # --------------------------------------------------------

    mileage_values = get_numeric_values(
        vehicle,
        "Mileage",
        "Kilometer_Driven",
        "mileage"
    )

    if mileage_values:

        min_mileage = int(
            min(mileage_values)
        )

        max_mileage = int(
            max(mileage_values)
        )

        mileage = st.number_input(
            "Mileage (KM)",
            min_value=min_mileage,
            max_value=max_mileage,
            value=(min_mileage + max_mileage) // 2,
            step=max(
                1,
                (max_mileage - min_mileage) // 100
            ),
            key=f"{prefix}_mileage"
        )

    else:

        mileage = st.number_input(
            "Mileage (KM)",
            min_value=0,
            value=50000,
            step=1000,
            key=f"{prefix}_mileage"
        )


    # --------------------------------------------------------
    # CONDITION
    # --------------------------------------------------------

    conditions = unique_values(
        vehicle,
        "Condition",
        "condition"
    )

    if not conditions:

        conditions = [
            "Excellent",
            "Good",
            "Average",
            "Poor"
        ]

    condition = st.selectbox(
        "Condition",
        conditions,
        key=f"{prefix}_condition"
    )


    # --------------------------------------------------------
    # OWNER
    # --------------------------------------------------------

    owners = get_owner_values(
        vehicle
    )

    owner = st.selectbox(
        "Previous Owners",
        owners,
        key=f"{prefix}_owner"
    )


    return {

        "brand": brand,
        "model_name": model_name,
        "year": int(year),
        "engine": float(engine),
        "fuel": str(fuel),
        "transmission": str(transmission),
        "mileage": float(mileage),
        "condition": str(condition),
        "owner": int(owner),

    }


# ============================================================
# COMPARE PAGE
# ============================================================

def compare_page():

    st.title(
        "⚖️ Compare Vehicles"
    )

    st.caption(
        "Compare estimated prices of two different vehicles."
    )

    st.divider()


    if dataset is None:

        st.error(
            "Clean vehicle dataset not found."
        )

        return


    if model is None:

        st.error(
            "Machine Learning model not found."
        )

        return


    col1, col2 = st.columns(2)


    # --------------------------------------------------------
    # VEHICLE 1
    # --------------------------------------------------------

    with col1:

        st.subheader(
            "🚗 Vehicle 1"
        )

        vehicle1 = compare_vehicle_inputs(
            "vehicle1"
        )


    # --------------------------------------------------------
    # VEHICLE 2
    # --------------------------------------------------------

    with col2:

        st.subheader(
            "🚙 Vehicle 2"
        )

        vehicle2 = compare_vehicle_inputs(
            "vehicle2"
        )


    st.write("")


    # --------------------------------------------------------
    # COMPARE BUTTON
    # --------------------------------------------------------

    if st.button(
        "⚖️ Compare Vehicle Prices",
        use_container_width=True,
        type="primary"
    ):

        if vehicle1 is None or vehicle2 is None:

            st.error(
                "Please select valid details for both vehicles."
            )

            return


        try:

            price1 = predict_price(
                model=model,
                **vehicle1
            )

            price2 = predict_price(
                model=model,
                **vehicle2
            )


            if price1 is None or price2 is None:

                st.error(
                    "Unable to generate comparison."
                )

                return


            st.divider()

            st.subheader(
                "📊 Comparison Result"
            )


            result1, result2 = st.columns(2)


            with result1:

                st.metric(
                    f"{vehicle1['brand']} {vehicle1['model_name']}",
                    f"₹ {price1:,.0f}"
                )


            with result2:

                st.metric(
                    f"{vehicle2['brand']} {vehicle2['model_name']}",
                    f"₹ {price2:,.0f}"
                )


            difference = abs(
                price1 - price2
            )


            if price1 > price2:

                winner = (
                    f"{vehicle1['brand']} "
                    f"{vehicle1['model_name']}"
                )

            elif price2 > price1:

                winner = (
                    f"{vehicle2['brand']} "
                    f"{vehicle2['model_name']}"
                )

            else:

                winner = (
                    "Both vehicles have similar estimated value"
                )


            st.success(
                f"🏆 Higher Estimated Value: {winner}"
            )

            st.info(
                f"💰 Estimated Price Difference: ₹ {difference:,.0f}"
            )


        except Exception as e:

            st.error(
                f"Comparison Error: {e}"
            )


# ============================================================
# DEPRECIATION CALCULATOR
# ============================================================

def depreciation_page():

    # --------------------------------------------------------
    # PAGE HEADER
    # --------------------------------------------------------

    st.title(
        "📉 Depreciation Calculator"
    )

    st.caption(
        "Estimate how much your vehicle value may decrease over time."
    )

    st.divider()


    # ========================================================
    # INPUT SECTION
    # ALL INPUTS ONE BELOW ANOTHER
    # ========================================================

    st.subheader(
        "🚗 Vehicle Depreciation Details"
    )


    # --------------------------------------------------------
    # ORIGINAL PRICE
    # --------------------------------------------------------

    original_price = st.number_input(
        "💰 Original Vehicle Price (₹)",
        min_value=10000,
        value=800000,
        step=10000
    )


    # --------------------------------------------------------
    # PURCHASE YEAR
    # --------------------------------------------------------

    purchase_year = st.number_input(
        "📅 Purchase Year",
        min_value=1990,
        max_value=datetime.now().year,
        value=2020,
        step=1
    )


    # --------------------------------------------------------
    # DEPRECIATION RATE
    # --------------------------------------------------------

    depreciation_rate = st.slider(
        "📉 Annual Depreciation Rate (%)",
        min_value=1.0,
        max_value=30.0,
        value=10.0,
        step=0.5
    )


    # --------------------------------------------------------
    # FUTURE YEARS
    # --------------------------------------------------------

    future_years = st.slider(
        "⏳ Calculate Future Value For (Years)",
        min_value=1,
        max_value=10,
        value=5
    )


    # ========================================================
    # CALCULATIONS
    # ========================================================

    current_year = datetime.now().year


    vehicle_age = max(
        0,
        current_year - int(purchase_year)
    )


    current_value = (
        float(original_price)
        *
        (
            (1 - depreciation_rate / 100)
            ** vehicle_age
        )
    )


    future_value = (
        current_value
        *
        (
            (1 - depreciation_rate / 100)
            ** future_years
        )
    )


    total_loss = max(
        0,
        float(original_price) - current_value
    )


    # ========================================================
    # DEPRECIATION SUMMARY
    # ========================================================

    st.divider()

    st.subheader(
        "📊 Depreciation Summary"
    )


    c1, c2, c3 = st.columns(3)


    with c1:

        st.metric(
            "Vehicle Age",
            f"{vehicle_age} Years"
        )


    with c2:

        st.metric(
            "Estimated Current Value",
            f"₹ {current_value:,.0f}"
        )


    with c3:

        st.metric(
            "Value Depreciated",
            f"₹ {total_loss:,.0f}"
        )


    # ========================================================
    # FUTURE VALUE
    # ========================================================

    st.write("")

    st.subheader(
        f"💰 Estimated Value After {future_years} Years"
    )

    future_col1, future_col2 = st.columns(
        [1, 2]
    )


    col1 = st.container()

    with col1:
        st.metric("Future Vehicle Value", f"₹ {future_value:,.0f}")

    st.info(
        "Based on a fixed annual depreciation rate of 10.0% for the next 5 years."
    )


    st.caption(
        "This is an approximate calculation based on a fixed annual depreciation rate."
    )


# ============================================================
# USER HISTORY PAGE
# ============================================================

def history_page():

    st.title(
        "📜 My Prediction History"
    )

    st.caption(
        "View all your previous vehicle price predictions."
    )

    st.divider()


    username = st.session_state.get(
        "username",
        ""
    )


    if not username:

        st.warning(
            "User session not found."
        )

        return


    # --------------------------------------------------------
    # LOAD HISTORY
    # --------------------------------------------------------

    try:

        history = get_user_predictions(
            username
        ) or []

    except Exception as e:

        history = []

        st.error(
            f"Unable to load history: {e}"
        )


    if not history:

        st.info(
            "No prediction history found for your account."
        )

        return


    # --------------------------------------------------------
    # DATAFRAME
    # --------------------------------------------------------

    df = pd.DataFrame(
        history
    )


    # --------------------------------------------------------
    # DISPLAY COLUMNS
    # --------------------------------------------------------

    preferred = [

        "Brand",
        "Model",
        "Year",
        "Predicted_Price",
        "Prediction_Date",

    ]


    available = [

        col
        for col in preferred
        if col in df.columns

    ]


    display = (

        df[available].copy()

        if available

        else df.copy()

    )


    # --------------------------------------------------------
    # FORMAT PRICE
    # --------------------------------------------------------

    if "Predicted_Price" in display.columns:

        display["Predicted_Price"] = (

            pd.to_numeric(
                display["Predicted_Price"],
                errors="coerce"
            )

            .apply(
                lambda x:
                f"₹ {x:,.0f}"
                if pd.notna(x)
                else "N/A"
            )

        )


    # --------------------------------------------------------
    # SHOW DATA
    # --------------------------------------------------------

    st.dataframe(
        display,
        use_container_width=True,
        hide_index=True
    )


    # ========================================================
    # HISTORY STATISTICS
    # ========================================================

    prices = pd.to_numeric(

        df.get(
            "Predicted_Price",
            pd.Series(dtype=float)
        ),

        errors="coerce"

    ).dropna()


    if not prices.empty:

        st.divider()

        st.subheader(
            "📊 Prediction Statistics"
        )

        c1, c2, c3 = st.columns(3)


        with c1:

            st.metric(
                "My Predictions",
                len(df)
            )


        with c2:

            st.metric(
                "Average Price",
                f"₹ {prices.mean():,.0f}"
            )


        with c3:

            st.metric(
                "Highest Price",
                f"₹ {prices.max():,.0f}"
            )


# ============================================================
# MAIN USER PAGE
# ============================================================

def user_page():

    username = st.session_state.get(
        "username",
        "User"
    )


    # ========================================================
    # SIDEBAR HEADER
    # ========================================================

    st.sidebar.title(
        "👤 User Panel"
    )

    st.sidebar.caption(
        f"Welcome, {username}"
    )

    st.sidebar.divider()


    # ========================================================
    # NAVIGATION MENU
    # ========================================================

    menu = st.sidebar.radio(

        "Navigation",

        [
            "🚗 Predict Price",
            "⚖️ Compare Vehicles",
            "📉 Depreciation Calculator",
            "📜 My History",
            "🚪 Logout",
        ],

        label_visibility="collapsed"

    )


    # ========================================================
    # PAGE ROUTING
    # ========================================================

    if menu == "🚗 Predict Price":

        predict_page()


    elif menu == "⚖️ Compare Vehicles":

        compare_page()


    elif menu == "📉 Depreciation Calculator":

        depreciation_page()


    elif menu == "📜 My History":

        history_page()


    elif menu == "🚪 Logout":

        logout_user()


# ============================================================
# RUN DIRECTLY
# ============================================================

if __name__ == "__main__":

    user_page()