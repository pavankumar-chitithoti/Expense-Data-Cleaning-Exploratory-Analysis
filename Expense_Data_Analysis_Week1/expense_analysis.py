"""Week 1: clean a fictional expense CSV and summarize spending in INR."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')  # Save charts without requiring a display.
import matplotlib.pyplot as plt

COLUMNS = ['Date', 'Category', 'Description', 'Amount']


def clean_expenses(raw):
    """Return cleaned data and an audit dictionary without changing the input."""
    missing = set(COLUMNS) - set(raw.columns)
    if missing:
        raise ValueError('Missing required columns: ' + ', '.join(sorted(missing)))
    data = raw[COLUMNS].copy()
    audit = {'original_rows': len(data),
             'missing_cells_before': int(data.isna().sum().sum())}

    # Standardize text before checking duplicates.
    data['Category'] = data['Category'].astype('string').str.strip().str.title()
    data['Category'] = data['Category'].replace('', pd.NA).fillna('Uncategorized')
    data['Description'] = data['Description'].astype('string').str.strip()
    data['Description'] = data['Description'].replace('', pd.NA).fillna('Not specified')
    data['Date'] = pd.to_datetime(data['Date'], format='%Y-%m-%d', errors='coerce')
    data['Amount'] = pd.to_numeric(data['Amount'], errors='coerce').astype(float)

    # Missing, nonnumeric, infinite or negative amounts and invalid dates are rejected.
    valid = (data['Date'].notna() & np.isfinite(data['Amount']) & (data['Amount'] >= 0))
    audit['invalid_rows_removed'] = int((~valid).sum())
    data = data.loc[valid].copy()
    audit['duplicates_removed'] = int(data.duplicated().sum())
    data = data.drop_duplicates().reset_index(drop=True)
    data['Date'] = data['Date'].dt.strftime('%Y-%m-%d')
    audit['cleaned_rows'] = len(data)
    audit['missing_cells_after'] = int(data.isna().sum().sum())
    return data, audit


def analyze_expenses(clean):
    """Return category totals and descriptive statistics (population std)."""
    totals = (clean.groupby('Category', as_index=False)['Amount'].sum()
              .rename(columns={'Amount': 'Total_Amount'})
              .sort_values(['Total_Amount', 'Category'], ascending=[False, True])
              .reset_index(drop=True))
    amounts = clean['Amount'].to_numpy(dtype=float)
    stats = {'count': len(amounts), 'total': float(np.sum(amounts)),
             'mean': float(np.mean(amounts)) if amounts.size else None,
             'median': float(np.median(amounts)) if amounts.size else None,
             'minimum': float(np.min(amounts)) if amounts.size else None,
             'maximum': float(np.max(amounts)) if amounts.size else None,
             'std': float(np.std(amounts)) if amounts.size else None}
    return totals, stats


def save_chart(totals, path):
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.set_title('Category-wise Expense Totals', pad=15)
    ax.set_xlabel('Expense Category')
    ax.set_ylabel('Total Amount (INR)')
    if totals.empty:
        ax.text(.5, .5, 'No valid expenses to display', ha='center', va='center',
                transform=ax.transAxes)
        ax.set_xticks([])
    else:
        bars = ax.bar(totals['Category'], totals['Total_Amount'])
        ax.bar_label(bars, labels=[f'{v:,.2f}' for v in totals['Total_Amount']], padding=4)
        ax.set_ylim(0, max(1, float(totals['Total_Amount'].max()) * 1.18))
        ax.tick_params(axis='x', labelrotation=15)
    ax.set_axisbelow(True)
    ax.grid(axis='y', alpha=.25)
    fig.tight_layout()
    fig.savefig(path, dpi=160)
    plt.close(fig)


def run(input_path, output_dir):
    raw = pd.read_csv(input_path)
    clean, audit = clean_expenses(raw)
    totals, stats = analyze_expenses(clean)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    clean.to_csv(output_dir / 'clean.csv', index=False, float_format='%.2f')
    totals.to_csv(output_dir / 'category_totals.csv', index=False, float_format='%.2f')
    save_chart(totals, output_dir / 'category_totals.png')
    print('DATA CLEANING AUDIT')
    for key, value in audit.items():
        print(f'{key}: {value}')
    print('\nCATEGORY TOTALS (INR)')
    print(totals.to_string(index=False, float_format=lambda x: f'{x:.2f}'))
    print('\nDESCRIPTIVE STATISTICS')
    for key, value in stats.items():
        print(f'{key}: {value:.2f}' if isinstance(value, float) else f'{key}: {value}')
    return clean, totals, stats, audit


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', default='expenses.csv', help='Input CSV path')
    parser.add_argument('--output-dir', default='.', help='Folder for output files')
    args = parser.parse_args()
    run(args.input, args.output_dir)
