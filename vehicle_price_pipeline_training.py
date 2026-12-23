# --------------------------------
# Vehicle Price Prediction System
# Random Forest + Pipeline
# --------------------------------

# Import Libraries

import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestRegressor

from sklearn.metrics import (
    r2_score,
    mean_absolute_error,
    mean_squared_error
)

# --------------------------------
# Load Dataset
# --------------------------------

df = pd.read_csv("clean_vehicle_dataset.csv")

print("Dataset Loaded Successfully")
print(df.head())

# --------------------------------
# Remove Outliers using IQR Method
# --------------------------------

Q1 = df['Price'].quantile(0.25)
Q3 = df['Price'].quantile(0.75)

IQR = Q3 - Q1

lower_limit = Q1 - (1.5 * IQR)
upper_limit = Q3 + (1.5 * IQR)

df = df[
    (df['Price'] >= lower_limit) &
    (df['Price'] <= upper_limit)
]

print("\nAfter Outlier Removal:")
print(df.shape)

# --------------------------------
# Features (X) and Target (y)
# --------------------------------

X = df[[
    'Brand',
    'Year',
    'Engine Size',
    'Fuel Type',
    'Transmission',
    'Mileage',
    'Condition',
    'Model',
    'owner'
]]

y = df['Price']

# --------------------------------
# Categorical Columns
# --------------------------------

cat_features = [
    'Brand',
    'Fuel Type',
    'Transmission',
    'Condition',
    'Model'
]

# --------------------------------
# OneHotEncoder + ColumnTransformer
# --------------------------------

preprocessor = ColumnTransformer(

    transformers=[

        (
            'encoder',
            OneHotEncoder(handle_unknown='ignore'),
            cat_features
        )

    ],

    remainder='passthrough'
)

# --------------------------------
# Pipeline
# --------------------------------

model = Pipeline(

    steps=[

        ('preprocessor', preprocessor),

        (
            'random_forest',

            RandomForestRegressor(
                n_estimators=200,
                max_depth=15,
                min_samples_split=5,
                min_samples_leaf=2,
                random_state=42,
                n_jobs=-1
            )
        )

    ]
)

# --------------------------------
# Train Test Split
# --------------------------------

X_train, X_test, y_train, y_test = train_test_split(

    X,
    y,

    test_size=0.20,
    random_state=42,
    shuffle=True
)

print("\nTrain Test Split Completed")
print("X_train Shape :", X_train.shape)
print("X_test Shape  :", X_test.shape)

# --------------------------------
# Train Model
# --------------------------------

model.fit(X_train, y_train)

print("\nModel Training Completed")

# --------------------------------
# Prediction
# --------------------------------

y_pred = model.predict(X_test)

# --------------------------------
# Model Evaluation
# --------------------------------

r2 = r2_score(y_test, y_pred)

mae = mean_absolute_error(y_test, y_pred)

mse = mean_squared_error(y_test, y_pred)

rmse = mse ** 0.5

print("\n========== Random Forest Results ==========")

print("R2 Score :", round(r2, 4))
print("MAE      :", round(mae, 2))
print("MSE      :", round(mse, 2))
print("RMSE     :", round(rmse, 2))

# --------------------------------
# Actual vs Predicted
# --------------------------------

result = pd.DataFrame({

    "Actual Price": y_test,
    "Predicted Price": y_pred

})

print("\nActual vs Predicted Prices")

print(result.head(10))

# --------------------------------
# Test Prediction
# --------------------------------

new_vehicle = pd.DataFrame([{

    "Brand": "Maruti Suzuki",
    "Year": 2020,
    "Engine Size": 1.2,
    "Fuel Type": "Petrol",
    "Transmission": "Manual",
    "Mileage": 100000,
    "Condition": "Good",
    "Model": "Swift Dzire",
    "owner": 1

}])

predicted_price = model.predict(new_vehicle)

print("\n========== Test Prediction ==========")

print(
    "Predicted Vehicle Price : ₹",
    round(predicted_price[0])
)

# --------------------------------
# Save Trained Pipeline Model
# --------------------------------

joblib.dump(
    model,
    "vehicle_price_pipeline_model.pkl"
)

print("\nPipeline Model Saved Successfully")
print("File Name : vehicle_price_pipeline_model.pkl")