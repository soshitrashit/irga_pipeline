import os
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import MetaData, Table, create_engine
from sqlalchemy.dialects.postgresql import insert
from extract import extract, RAW_PATH
from transform1 import transform

load_dotenv()

DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")

DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"


def load(df: pd.DataFrame, engine, table_name: str = "work_order", batch_size: int = 500):
    metadata = MetaData()
    table = Table(table_name, metadata, autoload_with=engine)

    df = df.astype(object).where(pd.notnull(df), None)
    records = df.to_dict(orient="records")
    total = len(records)

    with engine.begin() as conn:
        for i in range(0, total, batch_size):
            batch = records[i:i + batch_size]
            stmt = insert(table).values(batch)
            stmt = stmt.on_conflict_do_update(
                index_elements=["work_order_id"],
                set_={c.name: c for c in stmt.excluded if c.name != "work_order_id"}
            )
            conn.execute(stmt)
            print(f"[LOAD] Batch {i // batch_size + 1}: {len(batch)} baris di-upsert")

    print(f"[LOAD] Selesai — {total} baris keseluruhan di-upsert ke '{table_name}'")


if __name__ == "__main__":
    engine = create_engine(DATABASE_URL)
    df_raw = extract(RAW_PATH)
    df_clean = transform(df_raw)
    load(df_clean, engine)