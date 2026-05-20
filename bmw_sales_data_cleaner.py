import argparse
import json
import os
import re
from datetime import datetime
import pandas as pd

INPUT_FILE = 'bmw_sales_sample_data.csv'
OUTPUT_FILE = 'bmw_sales_cleaned.csv'
LOGS_FILE = 'bmw_cleaning_logs.json'
REPORT_FILE = 'bmw_cleaning_report.txt'
DEFAULT_RATE_FILE = 'bmw_fx_rates.json'

ALLOWED_CURRENCIES = [
    'EUR', 'USD', 'GBP', 'AED', 'JPY', 'CAD', 'CNY', 'BRL',
    'AUD', 'KRW', 'MXN', 'ZAR', 'INR', 'SAR', 'RUB', 'SGD',
    'SEK', 'CHF', 'PLN', 'DKK', 'NOK', 'TRY'
]
ALLOWED_COUNTRIES = [
    'Germany', 'United Kingdom', 'United States', 'China', 'United Arab Emirates',
    'Japan', 'Canada', 'Brazil', 'France', 'Italy', 'Spain', 'Australia',
    'South Korea', 'Mexico', 'South Africa', 'India', 'Saudi Arabia',
    'Russia', 'Singapore', 'Sweden', 'Switzerland', 'Poland', 'Netherlands',
    'Belgium', 'Austria', 'Denmark', 'Norway', 'Turkey'
]
EXCHANGE_RATES_TO_USD = {
    'EUR': 1.08,
    'USD': 1.00,
    'GBP': 1.28,
    'AED': 0.27,
    'JPY': 0.0072,
    'CAD': 0.74,
    'CNY': 0.14,
    'BRL': 0.18,
    'AUD': 0.65,
    'KRW': 0.00075,
    'MXN': 0.057,
    'ZAR': 0.052,
    'INR': 0.012,
    'SAR': 0.27,
    'RUB': 0.011,
    'SGD': 0.74,
    'SEK': 0.091,
    'CHF': 1.12,
    'PLN': 0.25,
    'DKK': 0.14,
    'NOK': 0.087,
    'TRY': 0.054
}


def load_exchange_rates(rate_file=None):
    rates = EXCHANGE_RATES_TO_USD.copy()
    if rate_file:
        rate_path = rate_file
    else:
        rate_path = DEFAULT_RATE_FILE

    if rate_path and os.path.exists(rate_path):
        try:
            with open(rate_path, 'r', encoding='utf-8') as f:
                loaded_rates = json.load(f)
            for currency_code, value in loaded_rates.items():
                try:
                    rates[str(currency_code).upper()] = float(value)
                except Exception:
                    continue
        except Exception:
            pass

    return rates

ALLOWED_PAYMENT_METHODS = ['Cash', 'Lease', 'Financing', 'Bank Transfer', 'Trade-In']
ALLOWED_FINANCE_STATUS = ['Approved', 'Pending', 'Declined', 'Processing']
ALLOWED_SALES_STATUS = ['Closed', 'Delivered', 'In Transit', 'Cancelled', 'Returned']

VIN_PATTERN = re.compile(r'^[A-HJ-NPR-Z0-9]{17}$')
EMAIL_PATTERN = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
TRANSACTION_ID_PATTERN = re.compile(r'^BMW-SALE-\d{6}$')

class BMWDataCleaner:
    def __init__(self, input_file, rates_file=None):
        self.df = pd.read_csv(input_file)
        self.original_count = len(self.df)
        self.cleaning_logs = []
        self.report = {}
        self.exchange_rates_to_usd = load_exchange_rates(rates_file)
        self.rate_source = rates_file if rates_file else DEFAULT_RATE_FILE

    def log_issue(self, row_idx, column, issue, action):
        self.cleaning_logs.append({
            'row_index': int(row_idx),
            'column': column,
            'issue': issue,
            'action': action,
            'timestamp': datetime.now().isoformat()
        })

    def validate_email(self, email):
        if pd.isna(email) or str(email).strip() == '':
            return False
        return bool(EMAIL_PATTERN.match(str(email).strip()))

    def validate_phone(self, phone):
        if pd.isna(phone) or str(phone).strip() == '':
            return False
        digits = re.sub(r'\D', '', str(phone))
        return len(digits) >= 10

    def validate_vin(self, vin):
        if pd.isna(vin) or str(vin).strip() == '':
            return False
        return bool(VIN_PATTERN.match(str(vin).strip().upper()))

    def validate_date(self, date_str):
        if pd.isna(date_str) or str(date_str).strip() == '':
            return False
        try:
            parsed = datetime.strptime(str(date_str).strip(), '%Y-%m-%d')
            if parsed > datetime.now() or parsed.year < 2000:
                return False
            return True
        except ValueError:
            return False

    def validate_enum(self, value, allowed_values):
        if pd.isna(value) or str(value).strip() == '':
            return False
        return str(value).strip() in allowed_values

    def clean_text_field(self, column, fallback='UNKNOWN', remove_empty=False):
        issues = 0
        for idx, val in self.df[column].items():
            if pd.isna(val) or str(val).strip() == '':
                if remove_empty:
                    self.log_issue(idx, column, 'Missing value', 'MARKED_FOR_REMOVAL')
                    issues += 1
                else:
                    self.df.at[idx, column] = fallback
                    self.log_issue(idx, column, 'Missing value', f'FILLED_WITH_{fallback}')
                    issues += 1
            else:
                self.df.at[idx, column] = str(val).strip()
        self.report[column] = {'issues': issues, 'action': 'clean text field'}
        return issues

    def clean_transaction_id(self):
        issues = 0
        for idx, val in self.df['transaction_id'].items():
            if not TRANSACTION_ID_PATTERN.match(str(val).strip()):
                self.log_issue(idx, 'transaction_id', f'Invalid transaction_id: {val}', 'MARKED_FOR_REMOVAL')
                issues += 1
        self.report['transaction_id'] = {'issues': issues, 'action': 'validate format'}
        return issues

    def clean_sale_date(self):
        issues = 0
        for idx, val in self.df['sale_date'].items():
            if not self.validate_date(val):
                self.log_issue(idx, 'sale_date', f'Invalid sale_date: {val}', 'MARKED_FOR_REMOVAL')
                issues += 1
        self.report['sale_date'] = {'issues': issues, 'action': 'validate date'}
        return issues

    def clean_customer_email(self):
        issues = 0
        for idx, val in self.df['customer_email'].items():
            if not self.validate_email(val):
                self.df.at[idx, 'customer_email'] = 'UNKNOWN@invalid.example'
                self.log_issue(idx, 'customer_email', f'Invalid email: {val}', 'FILLED_WITH_UNKNOWN')
                issues += 1
        self.report['customer_email'] = {'issues': issues, 'action': 'validate email, fill invalid'}
        return issues

    def clean_dealer_country(self):
        issues = 0
        for idx, val in self.df['dealer_country'].items():
            country = str(val).strip()
            if country == '' or country not in ALLOWED_COUNTRIES:
                self.df.at[idx, 'dealer_country'] = 'Unknown'
                self.log_issue(idx, 'dealer_country', f'Invalid country: {val}', 'FILLED_WITH_UNKNOWN')
                issues += 1
            else:
                self.df.at[idx, 'dealer_country'] = country
        self.report['dealer_country'] = {'issues': issues, 'action': 'validate country, fill invalid'}
        return issues

    def clean_customer_phone(self):
        issues = 0
        for idx, val in self.df['customer_phone'].items():
            if not self.validate_phone(val):
                self.df.at[idx, 'customer_phone'] = 'UNKNOWN'
                self.log_issue(idx, 'customer_phone', f'Invalid phone: {val}', 'FILLED_WITH_UNKNOWN')
                issues += 1
        self.report['customer_phone'] = {'issues': issues, 'action': 'validate phone, fill invalid'}
        return issues

    def clean_vehicle_vin(self):
        issues = 0
        for idx, val in self.df['vehicle_vin'].items():
            if not self.validate_vin(val):
                self.log_issue(idx, 'vehicle_vin', f'Invalid VIN: {val}', 'MARKED_FOR_REMOVAL')
                issues += 1
        self.report['vehicle_vin'] = {'issues': issues, 'action': 'validate VIN'}
        return issues

    def clean_sale_price(self):
        issues = 0
        for idx, val in self.df['sale_price'].items():
            try:
                price = float(val)
                if price <= 0 or price > 250000:
                    self.log_issue(idx, 'sale_price', f'Invalid sale_price: {val}', 'MARKED_FOR_REMOVAL')
                    issues += 1
                else:
                    self.df.at[idx, 'sale_price'] = round(price, 2)
            except Exception:
                self.log_issue(idx, 'sale_price', f'Non-numeric sale_price: {val}', 'MARKED_FOR_REMOVAL')
                issues += 1
        self.report['sale_price'] = {'issues': issues, 'action': 'validate numeric range'}
        return issues

    def clean_currency(self):
        issues = 0
        for idx, val in self.df['currency'].items():
            cleaned_currency = str(val).strip().upper()
            if cleaned_currency == '' or not self.validate_enum(cleaned_currency, ALLOWED_CURRENCIES):
                self.log_issue(idx, 'currency', f'Invalid currency: {val}', 'FILLED_WITH_USD')
                self.df.at[idx, 'currency'] = 'USD'
                issues += 1
            else:
                self.df.at[idx, 'currency'] = cleaned_currency
        self.report['currency'] = {'issues': issues, 'action': 'normalize currency, fill invalid with USD'}
        return issues

    def clean_payment_method(self):
        issues = 0
        for idx, val in self.df['payment_method'].items():
            if not self.validate_enum(val, ALLOWED_PAYMENT_METHODS):
                self.df.at[idx, 'payment_method'] = 'Cash'
                self.log_issue(idx, 'payment_method', f'Invalid payment_method: {val}', 'FILLED_WITH_CASH')
                issues += 1
        self.report['payment_method'] = {'issues': issues, 'action': 'validate enum, fill invalid'}
        return issues

    def clean_finance_status(self):
        issues = 0
        for idx, val in self.df['finance_status'].items():
            if not self.validate_enum(val, ALLOWED_FINANCE_STATUS):
                self.df.at[idx, 'finance_status'] = 'Pending'
                self.log_issue(idx, 'finance_status', f'Invalid finance_status: {val}', 'FILLED_WITH_PENDING')
                issues += 1
        self.report['finance_status'] = {'issues': issues, 'action': 'validate enum, fill invalid'}
        return issues

    def clean_sales_status(self):
        issues = 0
        for idx, val in self.df['sales_status'].items():
            if not self.validate_enum(val, ALLOWED_SALES_STATUS):
                self.df.at[idx, 'sales_status'] = 'Closed'
                self.log_issue(idx, 'sales_status', f'Invalid sales_status: {val}', 'FILLED_WITH_CLOSED')
                issues += 1
        self.report['sales_status'] = {'issues': issues, 'action': 'validate enum, fill invalid'}
        return issues

    def clean_text_columns(self):
        self.clean_text_field('dealer_name', fallback='UNKNOWN', remove_empty=False)
        self.clean_text_field('dealer_location', fallback='UNKNOWN', remove_empty=False)
        self.clean_text_field('dealer_country', fallback='UNKNOWN', remove_empty=False)
        self.clean_text_field('vehicle_model', fallback='UNKNOWN', remove_empty=False)
        self.clean_text_field('vehicle_series', fallback='UNKNOWN', remove_empty=False)
        self.clean_text_field('vehicle_color', fallback='UNKNOWN', remove_empty=False)
        self.clean_text_field('sales_rep', fallback='UNKNOWN', remove_empty=False)
        self.clean_text_field('notes', fallback='')

    def remove_invalid_records(self):
        invalid_ids = set()
        invalid_ids.update(self.df[~self.df['transaction_id'].astype(str).str.match(TRANSACTION_ID_PATTERN)].index)
        invalid_ids.update(self.df[~self.df['sale_date'].astype(str).apply(self.validate_date)].index)
        invalid_ids.update(self.df[~self.df['vehicle_vin'].astype(str).apply(self.validate_vin)].index)
        invalid_ids.update(self.df[~self.df['sale_price'].apply(lambda x: self.is_valid_price(x))].index)
        invalid_ids.update(self.df[~self.df['currency'].astype(str).apply(lambda x: self.validate_enum(x, ALLOWED_CURRENCIES))].index)

        if invalid_ids:
            self.df = self.df.drop(index=sorted(invalid_ids)).reset_index(drop=True)
        self.report['removed_records'] = {'count': len(invalid_ids), 'action': 'dropped invalid rows'}
        return len(invalid_ids)

    def normalize_sale_price_usd(self):
        self.df['sale_price_local'] = pd.to_numeric(self.df['sale_price'], errors='coerce')
        self.df['exchange_rate_to_usd'] = self.df['currency'].astype(str).map(self.exchange_rates_to_usd)
        missing_rate_mask = self.df['exchange_rate_to_usd'].isna()
        if missing_rate_mask.any():
            for idx in self.df[missing_rate_mask].index:
                self.log_issue(idx, 'currency', f'Missing exchange rate for currency: {self.df.at[idx, "currency"]}', 'FILLED_WITH_ZERO_RATE')
            self.df.loc[missing_rate_mask, 'exchange_rate_to_usd'] = 0.0

        self.df['sale_price_usd'] = (self.df['sale_price_local'] * self.df['exchange_rate_to_usd']).round(2)
        self.df['sale_price_usd'] = self.df['sale_price_usd'].fillna(0.0)
        invalid_usd = int((self.df['sale_price_local'].isna() | (self.df['exchange_rate_to_usd'] == 0.0)).sum())
        self.report['sale_price_usd'] = {
            'issues': invalid_usd,
            'action': f'normalize prices using exchange rates from {self.rate_source}'
        }
        return invalid_usd

    def is_valid_price(self, value):
        try:
            price = float(value)
            return 0 < price <= 250000
        except Exception:
            return False

    def deduplicate_transaction_id(self):
        duplicate_mask = self.df['transaction_id'].duplicated(keep='first')
        duplicate_count = duplicate_mask.sum()
        for idx in self.df[duplicate_mask].index:
            self.log_issue(idx, 'transaction_id', f'Duplicate transaction_id: {self.df.at[idx, "transaction_id"]}', 'REMOVED_DUPLICATE')
        self.df = self.df[~duplicate_mask].reset_index(drop=True)
        self.report['duplicate_transaction_id'] = {'count': int(duplicate_count), 'action': 'drop duplicates'}
        return int(duplicate_count)

    def run_cleaning(self):
        self.clean_transaction_id()
        self.clean_sale_date()
        self.clean_customer_email()
        self.clean_customer_phone()
        self.clean_vehicle_vin()
        self.clean_sale_price()
        self.clean_currency()
        self.clean_dealer_country()
        self.clean_payment_method()
        self.clean_finance_status()
        self.clean_sales_status()
        self.clean_text_columns()

        removed = self.remove_invalid_records()
        duplicates_removed = self.deduplicate_transaction_id()
        self.normalize_sale_price_usd()
        self.report['original_record_count'] = self.original_count
        self.report['cleaned_record_count'] = len(self.df)
        self.report['records_removed'] = removed + duplicates_removed
        return self.df

    def save_outputs(self, output_file, logs_file, report_file):
        self.df.to_csv(output_file, index=False)
        with open(logs_file, 'w', encoding='utf-8') as f:
            json.dump(self.cleaning_logs, f, indent=2, ensure_ascii=False)
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write('BMW Sales Data Cleaning Report\n')
            f.write('============================\n')
            for key, value in self.report.items():
                f.write(f'{key}: {value}\n')


def main():
    parser = argparse.ArgumentParser(description='Clean BMW sales data produced by bmw_sales_data_generator.py')
    parser.add_argument('--input', type=str, default=INPUT_FILE, help='Input CSV filename')
    parser.add_argument('--output', type=str, default=OUTPUT_FILE, help='Output cleaned CSV filename')
    parser.add_argument('--logs', type=str, default=LOGS_FILE, help='Cleaning logs JSON filename')
    parser.add_argument('--report', type=str, default=REPORT_FILE, help='Cleaning report filename')
    parser.add_argument('--rates', type=str, default=None, help='Optional JSON file with exchange rates to USD')
    args = parser.parse_args()

    cleaner = BMWDataCleaner(args.input, rates_file=args.rates)
    print(f'Loaded {cleaner.original_count:,} records from {args.input}')
    cleaner.run_cleaning()
    cleaner.save_outputs(args.output, args.logs, args.report)

    print(f'Cleaned records saved to {args.output}')
    print(f'Cleaning logs saved to {args.logs}')
    print(f'Report saved to {args.report}')
    print(f'Original records: {cleaner.original_count:,}')
    print(f'Cleaned records: {len(cleaner.df):,}')
    print(f'Records removed: {cleaner.report.get("records_removed", 0):,}')


if __name__ == '__main__':
    main()
