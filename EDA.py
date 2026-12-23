import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# =====================================
# Load Clean Dataset
# =====================================
df = pd.read_csv("clean_vehicle_dataset.csv")

# ===================================== 
# Statistical Summary
# =====================================
print("Statistical Summary")
print(df.describe())

# =====================================
# Price Distribution
# =====================================
plt.figure(figsize=(8,5))
plt.hist(df["Price"], bins=20)
plt.title("Price Distribution")
plt.xlabel("Price")
plt.ylabel("Number of Vehicles")
plt.show()

# =====================================
# Vehicle Brand Count
# =====================================
plt.figure(figsize=(10,5))
df["Brand"].value_counts().plot(kind="bar")
plt.title("Vehicle Brand Count")
plt.xlabel("Brand")
plt.ylabel("Count")
plt.show()

# =====================================
# Fuel Type Count
# =====================================
plt.figure(figsize=(8,5))
df["Fuel Type"].value_counts().plot(kind="bar")
plt.title("Fuel Type Count")
plt.xlabel("Fuel Type")
plt.ylabel("Count")
plt.show()

# =====================================
# Transmission Count
# =====================================
plt.figure(figsize=(8,5))
df["Transmission"].value_counts().plot(kind="bar")
plt.title("Transmission Count")
plt.xlabel("Transmission")
plt.ylabel("Count")
plt.show()

# =====================================
# Year vs Price
# =====================================
plt.figure(figsize=(8,5))
plt.scatter(df["Year"], df["Price"])
plt.title("Year vs Price")
plt.xlabel("Year")
plt.ylabel("Price")
plt.show()

# =====================================
# Mileage vs Price
# =====================================
plt.figure(figsize=(8,5))
plt.scatter(df["Mileage"], df["Price"])
plt.title("Mileage vs Price")
plt.xlabel("Mileage")
plt.ylabel("Price")
plt.show()

# =====================================
# Owner vs Price
# =====================================
plt.figure(figsize=(8,5))
sns.boxplot(x=df["owner"], y=df["Price"])
plt.title("Owner vs Price")
plt.xlabel("Owner")
plt.ylabel("Price")
plt.show()

# =====================================
# Condition vs Price
# =====================================
plt.figure(figsize=(8,5))
sns.boxplot(x=df["Condition"], y=df["Price"])
plt.title("Condition vs Price")
plt.xlabel("Condition")
plt.ylabel("Price")
plt.xticks(rotation=45)
plt.show()

# =====================================
# Outlier Detection (Price)
# =====================================
plt.figure(figsize=(8,5))
sns.boxplot(y=df["Price"])
plt.title("Outlier Detection - Price")
plt.ylabel("Price")
plt.show()

# =====================================
# Correlation Heatmap
# =====================================
numeric_df = df.select_dtypes(include=["int64", "float64"])

plt.figure(figsize=(8,6))
sns.heatmap(
    numeric_df.corr(),
    annot=True,
    cmap="coolwarm"
)
plt.title("Correlation Heatmap")
plt.show()

print("\nEDA Completed Successfully!")