# ============================================================
# VEHICLE PRICE PREDICTION SYSTEM
# UTILITY FUNCTIONS
# ============================================================

import os
import joblib
import pandas as pd


# ============================================================
# FILE CONFIGURATION
# ============================================================

DATASET_FILE = "clean_vehicle_dataset.csv"

MODEL_FILES = [
    "vehicle_price_pipeline_model.pkl",
    "vehicle_price_model.pkl",
]


# ============================================================
# LOAD DATASET
# ============================================================

def load_dataset():

    if not os.path.exists(DATASET_FILE):
        return None, None

    try:
        dataset = pd.read_csv(DATASET_FILE)

        # Remove unnecessary spaces from column names
        dataset.columns = [
            str(col).strip()
            for col in dataset.columns
        ]

        return dataset, DATASET_FILE

    except Exception as e:
        print(f"Dataset Error: {e}")
        return None, DATASET_FILE


# ============================================================
# LOAD MACHINE LEARNING MODEL
# ============================================================

def load_model():

    for file in MODEL_FILES:

        if os.path.exists(file):

            try:
                model = joblib.load(file)
                return model, file

            except Exception as e:
                print(f"Model loading error in {file}: {e}")
                continue

    return None, None


# ============================================================
# FIND COLUMN NAME
# ============================================================

def column(df, *names):

    if df is None:
        return None

    # Normalize dataframe column names
    normalized_columns = {
        str(col).strip().lower().replace("_", " "): col
        for col in df.columns
    }

    for name in names:

        key = str(name).strip().lower().replace("_", " ")

        if key in normalized_columns:
            return normalized_columns[key]

    return None


# ============================================================
# GET UNIQUE VALUES
# ============================================================

def unique_values(df, *names):

    if df is None:
        return []

    col = column(df, *names)

    if col is None:
        return []

    values = (
        df[col]
        .dropna()
        .astype(str)
        .str.strip()
    )

    values = values[
        values != ""
    ].unique().tolist()

    return sorted(
        values,
        key=lambda x: x.lower()
    )


# ============================================================
# GET MODELS FOR SELECTED BRAND
# ============================================================

def get_models(df, brand):

    if df is None:
        return []

    brand_col = column(df, "Brand")
    model_col = column(df, "Model")

    if brand_col is None or model_col is None:
        return []

    filtered = df[
        df[brand_col]
        .astype(str)
        .str.strip()
        .str.casefold()
        ==
        str(brand)
        .strip()
        .casefold()
    ]

    models = (
        filtered[model_col]
        .dropna()
        .astype(str)
        .str.strip()
    )

    models = models[
        models != ""
    ].unique().tolist()

    return sorted(
        models,
        key=lambda x: x.lower()
    )


# ============================================================
# GET VEHICLE DATA
# ============================================================

def get_vehicle_data(df, brand, model_name):

    if df is None:
        return pd.DataFrame()

    brand_col = column(df, "Brand")
    model_col = column(df, "Model")

    if brand_col is None or model_col is None:
        return pd.DataFrame()

    filtered = df[
        (
            df[brand_col]
            .astype(str)
            .str.strip()
            .str.casefold()
            ==
            str(brand)
            .strip()
            .casefold()
        )
        &
        (
            df[model_col]
            .astype(str)
            .str.strip()
            .str.casefold()
            ==
            str(model_name)
            .strip()
            .casefold()
        )
    ]

    return filtered.copy()


# ============================================================
# PREDICT VEHICLE PRICE
# ============================================================

def predict_price(
    model,
    brand,
    model_name,
    year,
    engine,
    fuel,
    transmission,
    mileage,
    condition,
    owner
):

    if model is None:
        raise Exception(
            "Machine Learning model not found."
        )

    # Original input data
    input_data = {
        "Brand": str(brand),
        "Model": str(model_name),
        "Year": int(year),
        "Engine Size": float(engine),
        "Fuel Type": str(fuel),
        "Transmission": str(transmission),
        "Mileage": float(mileage),
        "Condition": str(condition),
        "owner": int(owner),
    }

    # Default dataframe
    data = pd.DataFrame([input_data])

    try:

        # If model knows expected feature names
        if hasattr(model, "feature_names_in_"):

            expected_features = list(
                model.feature_names_in_
            )

            feature_map = {
                "brand": input_data["Brand"],
                "model": input_data["Model"],
                "year": input_data["Year"],

                "engine size": input_data["Engine Size"],
                "engine_size": input_data["Engine Size"],
                "engine": input_data["Engine Size"],

                "fuel type": input_data["Fuel Type"],
                "fuel_type": input_data["Fuel Type"],
                "fuel": input_data["Fuel Type"],

                "transmission": input_data["Transmission"],

                "mileage": input_data["Mileage"],
                "kilometer driven": input_data["Mileage"],
                "kilometer_driven": input_data["Mileage"],

                "condition": input_data["Condition"],

                "owner": input_data["owner"],
                "owners": input_data["owner"],
            }

            final_data = {}

            for feature in expected_features:

                normalized_feature = (
                    str(feature)
                    .strip()
                    .lower()
                )

                if normalized_feature in feature_map:

                    final_data[feature] = feature_map[
                        normalized_feature
                    ]

                else:
                    # Unknown feature fallback
                    final_data[feature] = 0

            data = pd.DataFrame(
                [final_data],
                columns=expected_features
            )

        # Predict
        prediction = model.predict(data)[0]

        prediction = float(prediction)

        # Safety check
        if prediction < 0:
            prediction = 0

        return prediction

    except Exception as e:

        raise Exception(
            f"Model prediction failed: {str(e)}"
        )