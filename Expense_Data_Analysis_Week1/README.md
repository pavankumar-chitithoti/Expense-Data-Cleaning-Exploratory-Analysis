# Expense Data Cleaning & Exploratory Analysis

Week 1 Mini-Lab | Python, NumPy, Pandas and Matplotlib

## Objective
Clean a fictional expense dataset, calculate category-wise spending and descriptive statistics, and save a labelled bar chart. All values are synthetic and in Indian rupees (INR); no personal information or credentials are included.

## Files

| File | Purpose |
| --- | --- |
| `expenses.csv` | Original 18-row fictional dataset |
| `expense_analysis.py` | Data cleaning, analysis and chart generation |
| `clean.csv` | Cleaned 14-row dataset |
| `category_totals.csv` | Category-wise totals |
| `category_totals.png` | Labelled Matplotlib bar chart |
| `analysis_output.txt` | Actual program output |
| `test_expense_analysis.py` | Nine automated tests |
| `test_results.txt` | Actual test execution evidence |
| `requirements.txt` | Required Python libraries |
| `README.md` | Instructions, observations and limitations |

## Execution instructions

1. Install Python 3.10 or newer and open the project folder in VS Code.
2. Open Terminal > New Terminal. Make sure the terminal is in the folder containing `expenses.csv` and `expense_analysis.py`.
3. Install dependencies:
   ```sh
   python -m pip install -r requirements.txt
   ```
4. Run the program:
   ```sh
   python expense_analysis.py
   ```
   The terminal displays the cleaning audit, category totals and summary statistics. The program writes `clean.csv`, `category_totals.csv` and `category_totals.png` in the current folder. Open the PNG to see the chart. Re-running replaces these generated outputs, not `expenses.csv`.
5. Run tests:
   ```sh
   python -m unittest -v
   ```
   To capture your own evidence on Windows PowerShell or other common shells:
   ```sh
   python -m unittest -v > test_results.txt 2>&1
   python expense_analysis.py > analysis_output.txt
   ```
   If `python` is not recognized on Windows, try `py` instead. On some Linux/macOS installations use `python3`.

Optional custom input/output: `python expense_analysis.py --input expenses.csv --output-dir results`

Tested in Python 3.13.5, NumPy 2.3.5, Pandas 2.2.3 and Matplotlib 3.10.8.

## Data dictionary

| Column | Meaning |
| --- | --- |
| Date | Transaction date, YYYY-MM-DD |
| Category | Expense type |
| Description | Short fictional transaction description |
| Amount | Nonnegative expense in INR |

## Cleaning methodology

- Read the CSV using Pandas; validate required columns and count missing cells.
- Standardize category capitalization and trim whitespace in text fields.
- Replace missing or blank categories with `Uncategorized` and missing descriptions with `Not specified`.
- Convert dates and amounts to the appropriate types. Remove rows with invalid dates or missing, nonnumeric, infinite or negative amounts. Retain zero amounts.
- Remove duplicate rows after standardization. The original dataset is unchanged.
- Group records by category with Pandas and calculate totals. Use NumPy for descriptive statistics (sum, mean, median, minimum, maximum and population standard deviation). Save a bar chart with a title, axis labels and numeric bar labels using Matplotlib.

## Observations

- Original rows: 18; missing cells before cleaning: 2.
- Two invalid/missing amount rows and two duplicate rows were removed; 14 valid rows remain with no missing cells or duplicates.
- The missing category was preserved as `Uncategorized` with INR 100 of spending.
- Total expenditure: INR 3,950.00; average: INR 282.14; median: INR 190.00; minimum: INR 0.00; maximum: INR 900.00; population standard deviation: INR 245.48.
- Bills (INR 1,400) form the largest category, about 35.44% of the total. Shopping is second (INR 1,050). Education and Food are tied at INR 550 each.
- Category totals sum to the overall cleaned expense total.

## Testing evidence

The included `test_results.txt` records the actual execution of all nine tests, with an `OK` result. The tests cover:

| Case | Type | Expected result |
| --- | --- | --- |
| Original sample | Normal | 14 valid records; correct category and overall totals; input unchanged |
| Missing fields | Normal | Fill missing text, drop missing amount |
| Inconsistent case / whitespace | Normal | Standardize and remove duplicate |
| Single zero amount | Boundary | Preserve zero and return zero standard deviation |
| Negative, infinite, nonnumeric amount; impossible date | Boundary | Reject all four invalid records |
| Header-only empty dataset | Boundary | Zero rows and total; undefined mean represented by None |
| Missing required column | Boundary | Raise a descriptive ValueError |
| Output generation | Normal | Nonempty valid CSV and PNG outputs |
| Empty input chart | Boundary | Save empty CSV and a chart with an explanatory message |

## Limitations

- A small fictional dataset does not represent real spending patterns.
- Dropping invalid/missing amounts can understate expenditure; no amount is invented.
- Duplicate detection assumes identical normalized rows represent the same expense; real identical purchases may require a transaction ID to distinguish them.
- Categories are standardized for capitalization and whitespace, not semantic synonyms. Unknown categories are not manually inferred.
- The model treats negative amounts as invalid rather than refunds. Only INR and ISO dates are supported by the intended input format; there is no currency conversion. CSV outputs round amounts to two decimal places; floating-point arithmetic is not intended for production accounting.
- A header-only CSV is supported; a completely blank file or unreadable file raises a CSV/file error.

## Acceptance checklist

- [x] Fictional dataset contains at least 12 records, missing values and duplicates.
- [x] Python source uses NumPy, Pandas and Matplotlib.
- [x] Original and cleaned datasets included.
- [x] Category-wise totals and labelled bar chart included.
- [x] README contains execution instructions, observations and limitations.
- [x] Normal and boundary tests executed; evidence included.
- [x] No confidential data or credentials.
- [ ] Review against the separate Week 1 study sheet (not supplied with the assignment message).
- [ ] Personally rerun, understand and adapt the AI-assisted example in accordance with the course's own-work requirements.
- [ ] Upload to GitHub or Google Drive and verify evaluator access before submission.

## Upload and submission

For Google Drive: create a folder named `Expense Data Cleaning and Exploratory Analysis`, upload the extracted project files, open Share, set General access to Anyone with the link / Viewer if permitted, and copy the folder link. If public links are disabled by your institution, grant the evaluator's email Viewer access. Verify the link in a private browser window or with an authorized evaluator.

For GitHub: create a repository named `expense-data-analysis`, upload the extracted project files and commit them. Choose public visibility if appropriate, or invite the evaluation team to a private repository. Copy the actual repository URL and verify evaluator access. Do not upload passwords, access tokens, virtual environments or personal data.
