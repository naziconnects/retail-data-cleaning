Tools: Python (pandas) in Google Colab.
Steps: Removed exact duplicates, cleaned category names, quarantined rows with invalid dates or missing prices, calculated revenue for non-returned items, and ran 3 tests.
Setup: Upload retail-sales-raw.csv and run clean_sales.py.
Assumptions: Dates must be YYYY-MM-DD. Returned items get no revenue. Missing prices are not guessed.
Limitations: Practice data only. Quarantined rows are not corrected. Outliers and unit costs were not checked. T03 uses a made-up (synthetic) row.