import pandas as pd

# =====================================
# Load Dataset
# =====================================

df = pd.read_csv("vehicle_dataset.csv")


# =====================================
# First 5 Rows
# =====================================

print(df.head())


# =====================================
# Dataset Information
# =====================================

print("\nDataset Information:")
df.info()


# =====================================
# Missing Values Before Cleaning
# =====================================

print("\nMissing Values:")
print(df.isnull().sum())


# =====================================
# Remove Extra Spaces
# =====================================

for col in df.select_dtypes(include="object"):
    df[col] = (
        df[col]
        .astype(str)
        .str.strip()
    )


# =====================================
# Convert Numeric Columns
# =====================================

numeric_columns = [
    "Year",
    "Engine Size",
    "Mileage",
    "Price",
    "owner"
]

for col in numeric_columns:

    df[col] = pd.to_numeric(
        df[col],
        errors="coerce"
    )


# =====================================
# Fill Missing Values
# =====================================

categorical_columns = [
    "Brand",
    "Model",
    "Fuel Type",
    "Transmission",
    "Condition"
]

for col in categorical_columns:

    if df[col].notna().any():

        df[col] = df[col].fillna(
            df[col].mode()[0]
        )


for col in numeric_columns:

    df[col] = df[col].fillna(
        df[col].median()
    )


# =====================================
# Remove Duplicate Rows
# =====================================

print(
    "\nDuplicate Rows:",
    df.duplicated().sum()
)

df.drop_duplicates(
    inplace=True
)


# =====================================
# Owner Fix
# =====================================

df["owner"] = df["owner"].clip(
    lower=1
)


# =====================================
# Valid Year Range
# =====================================

df = df[
    (df["Year"] >= 2005) &
    (df["Year"] <= 2026)
]


# =====================================
# Valid Mileage Range
# =====================================

df = df[
    (df["Mileage"] >= 0) &
    (df["Mileage"] <= 300000)
]


# =====================================
# Valid Price Range
# =====================================

df = df[
    (df["Price"] >= 100000) &
    (df["Price"] <= 10000000)
]


# =====================================
# Remove Price Outliers
# =====================================

Q1 = df["Price"].quantile(0.25)
Q3 = df["Price"].quantile(0.75)

IQR = Q3 - Q1

lower_limit = Q1 - (1.5 * IQR)
upper_limit = Q3 + (1.5 * IQR)

df = df[
    (df["Price"] >= lower_limit) &
    (df["Price"] <= upper_limit)
]


# =====================================
# REMOVE TESLA
# =====================================

df = df[
    ~df["Brand"]
    .astype(str)
    .str.casefold()
    .eq("tesla")
]


# =====================================
# REMOVE INVALID BRAND / MODEL
# =====================================

df = df[
    (df["Brand"].notna()) &
    (df["Model"].notna())
]

df = df[
    (df["Brand"].astype(str).str.strip() != "") &
    (df["Model"].astype(str).str.strip() != "")
]


# ============================================================
# CORRECT BRAND → MODEL MAPPING
# ============================================================

valid_brand_models = {

    "Audi": [
        "A4",
        "Q5"
    ],

    "BMW": [
        "3 Series",
        "5 Series"
    ],

    "Honda": [
        "Amaze",
        "City",
        "WR-V"
    ],

    "Hyundai": [
        "Creta",
        "Venue",
        "Verna",
        "i20"
    ],

    "Kia": [
        "Carens",
        "Seltos",
        "Sonet"
    ],

    "MG": [
        "Astor",
        "Hector",
        "ZS EV"
    ],

    "Mahindra": [
        "Bolero",
        "Scorpio",
        "Thar",
        "XUV700"
    ],

    "Maruti Suzuki": [
        "Baleno",
        "Brezza",
        "Dzire",
        "Swift"
    ],

    "Mercedes-Benz": [
        "C-Class",
        "E-Class"
    ],

    "Tata": [
        "Altroz",
        "Harrier",
        "Nexon",
        "Punch"
    ],

    "Toyota": [
        "Fortuner",
        "Glanza",
        "Innova"
    ]

}


# ============================================================
# NORMALIZE BRAND / MODEL FOR COMPARISON
# ============================================================

df["_brand_check"] = (
    df["Brand"]
    .astype(str)
    .str.strip()
    .str.casefold()
)

df["_model_check"] = (
    df["Model"]
    .astype(str)
    .str.strip()
    .str.casefold()
)


# ============================================================
# CREATE VALID BRAND → MODEL PAIRS
# ============================================================

valid_pairs = set()

for brand, models in valid_brand_models.items():

    brand_key = (
        brand
        .strip()
        .casefold()
    )

    for model in models:

        model_key = (
            model
            .strip()
            .casefold()
        )

        valid_pairs.add(
            (brand_key, model_key)
        )


# ============================================================
# REMOVE WRONG BRAND → MODEL COMBINATIONS
# ============================================================

before_mapping = len(df)

df = df[
    df.apply(
        lambda row:
        (
            row["_brand_check"],
            row["_model_check"]
        ) in valid_pairs,
        axis=1
    )
]


removed_mapping = (
    before_mapping - len(df)
)

print(
    "\nWrong Brand-Model Rows Removed:",
    removed_mapping
)


# ============================================================
# REMOVE TEMPORARY CHECK COLUMNS
# ============================================================

df.drop(
    columns=[
        "_brand_check",
        "_model_check"
    ],
    inplace=True
)


# =====================================
# Final Dataset Check
# =====================================

print("\nFinal Dataset Shape:")
print(df.shape)


print("\nFinal Missing Values:")
print(df.isnull().sum())


print("\nFinal Data Types:")
print(df.dtypes)


print("\nPrice Summary:")
print(df["Price"].describe())


print("\nBrand Distribution:")
print(df["Brand"].value_counts())


# ============================================================
# FINAL BRAND → MODEL CHECK
# ============================================================

print("\nFinal Brand → Model Mapping:")

for brand in sorted(
    df["Brand"].unique()
):

    models = sorted(
        df[
            df["Brand"] == brand
        ]["Model"]
        .unique()
        .tolist()
    )

    print(
        f"{brand}: {models}"
    )


# =====================================
# Save Clean Dataset
# =====================================

df.to_csv(
    "clean_vehicle_dataset.csv",
    index=False
)


print(
    "\nData Cleaning Completed Successfully!"
)

print(
    "Clean Dataset Saved Successfully!"
)

print(
    "File Name: clean_vehicle_dataset.csv"
)