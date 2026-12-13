from pathlib import Path
import pandas as pd
import numpy as np

INPUT_FILE = Path("retail-sales-raw.csv")

def main():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Input file not found: {INPUT_FILE.resolve()}. "
            "Put retail-sales-raw.csv in the same folder as this script."
        )
    if INPUT_FILE.stat().st_size == 0:
        raise ValueError("Input CSV is empty. Please provide the supplied dataset.")

    raw = pd.read_csv(
        INPUT_FILE,
        dtype={"order_id": "string", "date": "string",
               "region": "string", "category": "string"}
    )
    if raw.empty:
        raise ValueError("Input CSV has headers but no transaction records.")

    original_rows = len(raw)
    exact_duplicates = int(raw.duplicated(keep="first").sum())
    data = raw.drop_duplicates(keep="first").copy()

    data["parsed_date"] = pd.to_datetime(
        data["date"], format="%Y-%m-%d", errors="coerce"
    )
    invalid_date = data["parsed_date"].isna()
    missing_price = data["unit_price"].isna()
    quarantine_mask = invalid_date | missing_price

    quarantine = data.loc[quarantine_mask].copy()
    clean = data.loc[~quarantine_mask].copy()

    quarantine["quarantine_reason"] = np.select(
        [
            quarantine["parsed_date"].isna() & quarantine["unit_price"].isna(),
            quarantine["parsed_date"].isna(),
            quarantine["unit_price"].isna()
        ],
        [
            "Invalid date and missing unit_price",
            "Invalid date",
            "Missing unit_price"
        ],
        default="Review required"
    )

    clean["date"] = clean["parsed_date"].dt.strftime("%Y-%m-%d")
    clean = clean.drop(columns=["parsed_date"])
    quarantine = quarantine.drop(columns=["parsed_date"])

    clean["category"] = clean["category"].str.strip().str.title()
    clean["region"] = clean["region"].str.strip().str.title()
    clean["transaction_value"] = np.where(
        clean["returned"].eq(0),
        clean["quantity"] * clean["unit_price"],
        0
    )

    clean.to_csv("retail-sales-clean.csv", index=False)
    quarantine.to_csv("quarantined-rows.csv", index=False)

    log = pd.DataFrame([
        ["Original rows", original_rows],
        ["Exact duplicate rows removed", exact_duplicates],
        ["Rows after exact duplicate removal", len(data)],
        ["Invalid dates after deduplication", int(invalid_date.sum())],
        ["Missing unit_price after deduplication", int(missing_price.sum())],
        ["Unique quarantined rows", len(quarantine)],
        ["Clean accepted rows", len(clean)]
    ], columns=["metric", "value"])
    log.to_csv("quality-log.csv", index=False)

    print("Cleaning completed.")
    print(log.to_string(index=False))
    print("Created: retail-sales-clean.csv, quarantined-rows.csv, quality-log.csv")

if __name__ == "__main__":
    main()
