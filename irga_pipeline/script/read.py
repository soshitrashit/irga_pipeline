import os
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine

load_dotenv()

DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")

df=pd.read_csv("data/raw/attendance_employee_raw.csv")

engine = create_engine(f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/attendance_db")


# EDA

#print(df.info())
#print(df.shape)
#print(df.head())
#print(df.isnull().sum())
#print(df.duplicated().sum())

df["EmpName"]= df["EmpName"].str.strip()
df["EmpID"]=df["EmpID"].str.strip()

df["latitude"]=pd.to_numeric(df["latitude"])
df["longitude"]=pd.to_numeric(df["longitude"])

datetime_cols = ["attendanceTime", "createdAt", "updatedAt", "checkOut"]

#----------------------

datetime_cols = ["attendanceTime", "createdAt", "updatedAt", "checkOut"]

for col in datetime_cols:
    bad = df[~df[col].isna() & ~pd.to_datetime(df[col], errors='coerce').notna()]
    if len(bad) > 0:
        print(f"\n Column: {col}")
        print(bad[col].value_counts())

for col in datetime_cols:
    df[col] = pd.to_datetime(df[col], errors='coerce')  # ← add errors='coerce'
df["has_bad_time"] = df["attendanceTime"].isna()

for col in datetime_cols:
    df[col] = pd.to_datetime(df[col], errors='coerce')

# Drop rows where attendance time is missing or unparseable
df = df.dropna(subset=["attendanceTime"])

# Now safe to extract date parts
df["attendance_date"]  = df["attendanceTime"].dt.date
df["attendance_hour"]  = df["attendanceTime"].dt.hour
df["attendance_month"] = df["attendanceTime"].dt.month
df["attendance_year"]  = df["attendanceTime"].dt.year
df["late"] = df["attendance_hour"] >= 8

df.to_csv ("data/clean/attendance_employee_clean.csv",index=False)

df.to_sql("attendance_employee", engine, if_exists="replace", index=False
)

