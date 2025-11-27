import pandas as pd
from sqlalchemy import create_engine
import gspread
from oauth2client.service_account import ServiceAccountCredentials

# Database connection
USER = "aie_user"
PASSWORD = "aie_password"
HOST = "localhost"
PORT = 5432
DB = "aie321"

engine = create_engine(f"postgresql://{USER}:{PASSWORD}@{HOST}:{PORT}/{DB}")

df = pd.read_sql("SELECT * FROM realtor_cleaned", engine).fillna("")

# ========== AVERAGE TABLES ========== #

# Avg price by state
q1 = df.groupby("state", as_index=False)["price"].mean().rename(columns={"price": "avg_price"})

# Houses per city (count)
q2 = df.groupby(["state", "city"], as_index=False).size().rename(columns={"size": "count_listings"})

# Avg price by bedrooms
q3 = df.groupby("bed", as_index=False)["price"].mean().rename(columns={"price": "avg_price"})

# Avg house size by state
q4 = df.groupby("state", as_index=False)["house_size"].mean().rename(columns={"house_size": "avg_house_size"})

# Avg price by lot size bucket
df["lot_bucket"] = pd.cut(df["acre_lot"], bins=[0,0.1,0.2,0.5,1,5,10,100])
q5 = df.groupby("lot_bucket", as_index=False)["price"].mean().rename(columns={"price": "avg_price"})
q5["lot_bucket"] = q5["lot_bucket"].astype(str)

# ========== MEDIAN TABLES ========== #

median_price = pd.read_sql("SELECT * FROM median_price_by_state", engine)
median_house_size = pd.read_sql("SELECT * FROM median_house_size_state", engine)
median_price_bed = pd.read_sql("SELECT * FROM median_price_by_bedrooms", engine)
median_price_lot = pd.read_sql("SELECT * FROM median_price_by_lot_bucket", engine)

# Google Sheets Setup
scope = ["https://www.googleapis.com/auth/spreadsheets",
         "https://www.googleapis.com/auth/drive"]

creds = ServiceAccountCredentials.from_json_keyfile_name("credentials.json", scope)
client = gspread.authorize(creds)

SHEET_ID = "1N2BMMUBMy_8NP6tHi21J39u5w9O5HM2Lo74EEdd7gR4"
spreadsheet = client.open_by_key(SHEET_ID)

def upload(df, sheet_name):
    try:
        worksheet = spreadsheet.worksheet(sheet_name)
        worksheet.clear()
    except:
        worksheet = spreadsheet.add_worksheet(sheet_name, rows=2000, cols=20)
    worksheet.update([df.columns.values.tolist()] + df.values.tolist())

# ========== UPLOAD EVERYTHING ========== #

upload(q1, "avg_price_by_state")
upload(q2, "houses_per_city")
upload(q3, "price_by_bedrooms")
upload(q4, "avg_house_size_state")
upload(q5, "lot_vs_price")

upload(median_price, "median_price_by_state")
upload(median_house_size, "median_house_size_state")
upload(median_price_bed, "median_price_by_bedrooms")
upload(median_price_lot, "median_price_by_lot_bucket")

print("All average + median tables successfully published!")
