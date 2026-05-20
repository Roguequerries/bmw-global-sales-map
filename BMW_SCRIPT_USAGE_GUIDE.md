# BMW Sales Script Guide

This guide explains how to use the BMW sales data scripts in the correct order, which files are generated, and how to work with the outputs.

## Scripts and outputs

### 1. `bmw_sales_data_generator.py`
- Generates the raw BMW sales dataset.
- Default output file: `bmw_sales_sample_data.csv`
- Generates `50,000` simulated records by default.
- Each record includes:
  - `dealer_location` and `dealer_country`
  - local currency per dealership
  - vehicle details, prices, sales status, and error flags

### 2. `bmw_sales_data_cleaner.py`
- Cleans and validates the generated dataset.
- Default input: `bmw_sales_sample_data.csv`
- Default outputs:
  - `bmw_sales_cleaned.csv`
  - `bmw_cleaning_logs.json`
  - `bmw_cleaning_report.txt`
- Adds normalized `sale_price_usd` for consistent global comparison.

### 3. `bmw_sales_global_map.py`
- Creates an interactive global map of sales by country.
- Default input: `bmw_sales_cleaned.csv`
- Default output: `bmw_sales_global_sales_map.html`
- Uses ISO-3 country codes and normalized USD sales totals.

## Recommended order

1. `bmw_sales_data_generator.py`
2. `bmw_sales_data_cleaner.py`
3. `bmw_sales_global_map.py`

## Prerequisites

- Python installed on your system.
- Required packages installed in the current Python environment.

Install packages with:

```bash
python -m pip install faker pandas plotly
```

## Usage

### Generate raw data

```bash
cd <project-folder>
python bmw_sales_data_generator.py
```

Optional arguments:
- `--records N` to generate `N` records (for example, `--records 50000`)
- `--output filename.csv` to change the raw output file

### Clean the generated data

```bash
cd <project-folder>
python bmw_sales_data_cleaner.py
```

Optional arguments:
- `--input filename.csv` to use a different raw file
- `--output filename.csv` to change the cleaned output file
- `--logs filename.json` to change the log file
- `--report filename.txt` to change the report file
- `--rates filename.json` to load exchange rates from a JSON file when normalizing sales to USD

### Create the global sales map

```bash
cd <project-folder>
python bmw_sales_global_map.py
```

Optional arguments:
- `--input filename.csv` to use a different cleaned file
- `--output filename.html` to change the map/dashboard output file

The map script now generates an interactive dashboard with both a world choropleth and a top-10 country sales breakdown.

## Generated files summary

- `bmw_sales_sample_data.csv`
  - Raw simulated BMW sales dataset.
- `bmw_sales_cleaned.csv`
  - Cleaned dataset with normalized USD sales.
- `bmw_cleaning_logs.json`
  - Data quality log file recorded during cleaning.
- `bmw_cleaning_report.txt`
  - Text summary of cleaning actions and statistics.
- `bmw_sales_global_sales_map.html`
  - Interactive global sales map with hover details.

## Best practices

- Generate raw data first.
- Clean the raw file before mapping.
- Use the cleaned dataset for visualization.
- If you rerun generation, regenerate and then clean again before mapping.

## Notes

- The guide uses generic commands and avoids driver-specific local paths.
- The map script uses sales totals converted to USD for fair comparison across countries.
