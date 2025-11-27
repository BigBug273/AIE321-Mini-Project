import pandas as pd
from sqlalchemy import create_engine

# Database connection
USER = "aie_user"
PASSWORD = "aie_password"
HOST = "localhost"
PORT = 5432
DB = "aie321"

engine = create_engine(f"postgresql://{USER}:{PASSWORD}@{HOST}:{PORT}/{DB}")


# Load CSV
csv_path = "data/realtor-data.zip.csv"  
df = pd.read_csv(csv_path)


# Save to PostgreSQL
# Table name: raw_realtor
df.to_sql("raw_realtor", engine, if_exists="replace", index=False)

print("Data successfully loaded")
