# Clean Transaction Records

## Project
Simulated retail profitability practice project.

## Input
- retail-sales-raw.csv (525 rows, 8 columns)
- data-dictionary.xlsx (field definitions)

## Tool
Python and pandas.

## Cleaning steps and assumptions
1. Read order_id and date as text to avoid changing identifiers or date strings before validation.
2. Removed exact duplicate rows only, keeping the first copy. Matching amounts alone were not treated as duplicates.
3. Parsed dates strictly using YYYY-MM-DD. Invalid dates were quarantined.
4. Quarantined rows with missing unit_price. No price was guessed or imputed.
5. Trimmed whitespace and standardized region/category labels to title case in accepted rows.
6. Calculated transaction_value = quantity * unit_price only for non-returned rows (returned == 0). Returned rows have transaction_value 0.
7. Kept the original input unchanged and saved excluded rows separately.

## Results
- Original rows: 525
- Exact duplicate rows removed: 25
- Rows after exact duplicate removal: 500
- Invalid dates after deduplication: 10
- Missing unit_price after deduplication: 8
- Unique quarantined rows: 17
- Clean accepted rows: 483

## Output files
- retail-sales-clean.csv: accepted clean records
- quarantined-rows.csv: rows excluded for invalid date and/or missing unit_price
- quality-log.csv: counts and decisions
- validation-results.csv: validation tests

## Limitations
- Invalid dates and missing prices were not guessed or repaired; they were quarantined.
- The validation template includes a missing/empty-input test. Run that test manually and add screenshot evidence before marking it PASS.
- The task brief asks for at least three validation cases with expected result, observed result and evidence.
