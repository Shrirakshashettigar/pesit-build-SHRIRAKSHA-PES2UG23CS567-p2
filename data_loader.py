
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent


def load_data():
    expected = pd.read_csv(
        BASE_DIR / "p2_expected_cod.csv",
        dtype=str
    )

    collections = pd.read_csv(
        BASE_DIR / "p2_collections.csv",
        dtype=str
    )

    # Clean column names
    expected.columns = expected.columns.str.strip()
    collections.columns = collections.columns.str.strip()

    # Remove unnecessary spaces
    for df in [expected, collections]:
        for column in df.columns:
            df[column] = df[column].str.strip()

    # Convert expected amounts to numbers
    expected["expected_amount"] = pd.to_numeric(
        expected["expected_amount"].str.replace(",", "", regex=False),
        errors="coerce"
    )

    # Convert collected amounts to numbers
    collections["amount"] = pd.to_numeric(
        collections["amount"].str.replace(",", "", regex=False),
        errors="coerce"
    )

    collections["mode"] = collections["mode"].str.upper()

    # Validate expected shipment data
    if expected["expected_amount"].isna().any():
        raise ValueError("Invalid expected amount found")

    if expected["shipment_id"].duplicated().any():
        raise ValueError("Duplicate expected shipment IDs found")

    if (expected["expected_amount"] < 0).any():
        raise ValueError("Negative expected amount found")

    return expected, collections
