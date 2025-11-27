import pandas as pd
from sqlalchemy import create_engine

# Database connection
USER = "aie_user"
PASSWORD = "aie_password"
HOST = "localhost"
PORT = 5432
DB = "aie321"

engine = create_engine(f"postgresql://{USER}:{PASSWORD}@{HOST}:{PORT}/{DB}")

# Load raw data
df = pd.read_sql("SELECT * FROM raw_realtor", engine)

# Numeric conversion
numeric_cols = ["price", "bed", "bath", "acre_lot", "zip_code", "house_size"]
for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Basic cleaning
df = df.dropna(subset=["state", "city"])
df = df[(df["bed"] >= 0) & (df["bed"] <= 20)]
df = df[(df["bath"] >= 0) & (df["bath"] <= 20)]
df = df[(df["house_size"] >= 100) & (df["house_size"] <= 50000)]
df = df[(df["price"] >= 1000) & (df["price"] <= 50000000)]
df = df[(df["acre_lot"] >= 0) & (df["acre_lot"] <= 2000)]

df["state"] = df["state"].astype(str).str.strip()
df["city"] = df["city"].astype(str).str.strip()

df["price_per_sqft"] = df["price"] / df["house_size"]
df = df.dropna(subset=["house_size", "price_per_sqft"]).reset_index(drop=True)

# Save cleaned main table
df.to_sql("realtor_cleaned", engine, if_exists="replace", index=False)
print("realtor_cleaned saved")

# ========= MEDIAN TABLES ========= #

# Median price by state
median_price = (
    df.groupby("state", as_index=False)["price"]
      .median()
      .rename(columns={"price": "median_price"})
)
median_price.to_sql("median_price_by_state", engine, if_exists="replace", index=False)
print("median_price_by_state saved")

# Median house size by state
median_house_size = (
    df.groupby("state", as_index=False)["house_size"]
      .median()
      .rename(columns={"house_size": "median_house_size"})
)
median_house_size.to_sql("median_house_size_state", engine, if_exists="replace", index=False)
print("median_house_size_state saved")

# Median price by bedrooms
median_price_bed = (
    df.groupby("bed", as_index=False)["price"]
      .median()
      .rename(columns={"price": "median_price"})
)
median_price_bed.to_sql("median_price_by_bedrooms", engine, if_exists="replace", index=False)
print("median_price_by_bedrooms saved")

# Median price by lot bucket
df["lot_bucket"] = pd.cut(df["acre_lot"], bins=[0,0.1,0.2,0.5,1,5,10,100])
median_price_lot = (
    df.groupby("lot_bucket", as_index=False)["price"]
      .median()
      .rename(columns={"price": "median_price"})
)
median_price_lot["lot_bucket"] = median_price_lot["lot_bucket"].astype(str)
median_price_lot.to_sql("median_price_by_lot_bucket", engine, if_exists="replace", index=False)
print("median_price_by_lot_bucket saved")

print("All median tables generated.")
