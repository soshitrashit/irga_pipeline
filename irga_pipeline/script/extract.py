import pandas as pd
from pathlib import Path

RAW_PATH = Path(__file__).resolve().parent.parent / "data" / "raw" / "work_order_raw.csv"


def extract(file_path: Path) -> pd.DataFrame:
    """Baca raw CSV dan pastikan ia sah sebelum dihantar ke stage seterusnya."""
    if not file_path.exists():
        raise FileNotFoundError(f"Source file tak wujud: {file_path}")

    try:
        df = pd.read_csv(file_path)
    except pd.errors.EmptyDataError:
        raise ValueError(f"File wujud tapi kosong: {file_path}")

    if df.empty:
        raise ValueError(f"File {file_path} dibaca tapi 0 baris data")

    print(f"[EXTRACT] {len(df)} baris, {len(df.columns)} kolum dari {file_path.name}")
    return df


if __name__ == "__main__":
    extract(RAW_PATH)