import argparse
import csv
import random
from datetime import datetime, timedelta
from faker import Faker

fake = Faker()

NUM_RECORDS = 50000
ERROR_RATE = 0.15  # 15% of records will contain some randomized data issue
OUTPUT_FILE = 'bmw_sales_sample_data.csv'

BMW_MODELS = [
    '1 Series', '2 Series', '3 Series', '4 Series', '5 Series',
    '6 Series', '7 Series', '8 Series', 'X1', 'X2', 'X3', 'X4',
    'X5', 'X6', 'X7', 'Z4', 'i3', 'i4', 'i7', 'iX', 'M2', 'M3', 'M4', 'M5', 'M8'
]

SERIES_TAGS = ['Luxury', 'Sport', 'Electric', 'SUV', 'Coupe', 'Sedan', 'Convertible']
COLORS = ['Alpine White', 'Black Sapphire', 'Mineral Grey', 'Carbon Black',
          'Toronto Red', 'Frozen Blue', 'Skyscraper Grey', 'Mineral White']
PAYMENT_METHODS = ['Cash', 'Lease', 'Financing', 'Bank Transfer', 'Trade-In']
FINANCE_STATUS = ['Approved', 'Pending', 'Declined', 'Processing']
SALES_STATUSES = ['Closed', 'Delivered', 'In Transit', 'Cancelled', 'Returned']
CUSTOMER_TYPES = ['Retail', 'Corporate', 'Fleet', 'VIP']
DEALER_LOCATIONS = [
    {'city': 'Munich', 'country': 'Germany', 'currency': 'EUR'},
    {'city': 'London', 'country': 'United Kingdom', 'currency': 'GBP'},
    {'city': 'New York', 'country': 'United States', 'currency': 'USD'},
    {'city': 'Los Angeles', 'country': 'United States', 'currency': 'USD'},
    {'city': 'Shanghai', 'country': 'China', 'currency': 'CNY'},
    {'city': 'Dubai', 'country': 'United Arab Emirates', 'currency': 'AED'},
    {'city': 'Tokyo', 'country': 'Japan', 'currency': 'JPY'},
    {'city': 'Toronto', 'country': 'Canada', 'currency': 'CAD'},
    {'city': 'Sao Paulo', 'country': 'Brazil', 'currency': 'BRL'},
    {'city': 'Paris', 'country': 'France', 'currency': 'EUR'},
    {'city': 'Milan', 'country': 'Italy', 'currency': 'EUR'},
    {'city': 'Madrid', 'country': 'Spain', 'currency': 'EUR'},
    {'city': 'Sydney', 'country': 'Australia', 'currency': 'AUD'},
    {'city': 'Seoul', 'country': 'South Korea', 'currency': 'KRW'},
    {'city': 'Mexico City', 'country': 'Mexico', 'currency': 'MXN'},
    {'city': 'Johannesburg', 'country': 'South Africa', 'currency': 'ZAR'},
    {'city': 'Mumbai', 'country': 'India', 'currency': 'INR'},
    {'city': 'Riyadh', 'country': 'Saudi Arabia', 'currency': 'SAR'},
    {'city': 'Moscow', 'country': 'Russia', 'currency': 'RUB'},
    {'city': 'Singapore', 'country': 'Singapore', 'currency': 'SGD'},
    {'city': 'Stockholm', 'country': 'Sweden', 'currency': 'SEK'},
    {'city': 'Zurich', 'country': 'Switzerland', 'currency': 'CHF'},
    {'city': 'Warsaw', 'country': 'Poland', 'currency': 'PLN'},
    {'city': 'Amsterdam', 'country': 'Netherlands', 'currency': 'EUR'},
    {'city': 'Brussels', 'country': 'Belgium', 'currency': 'EUR'},
    {'city': 'Vienna', 'country': 'Austria', 'currency': 'EUR'},
    {'city': 'Copenhagen', 'country': 'Denmark', 'currency': 'DKK'},
    {'city': 'Oslo', 'country': 'Norway', 'currency': 'NOK'},
    {'city': 'Istanbul', 'country': 'Turkey', 'currency': 'TRY'}
]
COUNTRY_LOCALE = {
    'Germany': 'de_DE',
    'United Kingdom': 'en_GB',
    'United States': 'en_US',
    'China': 'zh_CN',
    'United Arab Emirates': 'en_US',
    'Japan': 'ja_JP',
    'Canada': 'en_CA',
    'Brazil': 'pt_BR',
    'France': 'fr_FR',
    'Italy': 'it_IT',
    'Spain': 'es_ES',
    'Australia': 'en_AU',
    'South Korea': 'ko_KR',
    'Mexico': 'es_MX',
    'South Africa': 'en_ZA',
    'India': 'en_IN',
    'Saudi Arabia': 'ar_SA',
    'Russia': 'ru_RU',
    'Singapore': 'en_SG',
    'Sweden': 'sv_SE',
    'Switzerland': 'de_CH',
    'Poland': 'pl_PL',
    'Netherlands': 'nl_NL',
    'Belgium': 'fr_BE',
    'Austria': 'de_AT',
    'Denmark': 'da_DK',
    'Norway': 'nb_NO',
    'Turkey': 'tr_TR'
}

ERROR_TYPES = [
    'missing_email', 'invalid_vin', 'negative_price', 'invalid_date',
    'missing_model', 'duplicate_transaction', 'malformed_phone', 'bad_status',
    'empty_dealer', 'bad_currency'
]


def random_vin():
    allowed = '0123456789ABCDEFGHJKLMNPRSTUVWXYZ'
    return ''.join(random.choice(allowed) for _ in range(17))


def generate_transaction_id(index):
    return f'BMW-SALE-{index:06d}'


def generate_local_phone(country):
    locale = COUNTRY_LOCALE.get(country)
    if locale:
        try:
            return Faker(locale).phone_number()
        except Exception:
            return fake.phone_number()
    return fake.phone_number()


def introduce_error(record, existing_ids):
    error_type = random.choice(ERROR_TYPES)
    record['has_error'] = 'Yes'
    record['error_reason'] = error_type

    if error_type == 'missing_email':
        record['customer_email'] = ''
    elif error_type == 'invalid_vin':
        record['vehicle_vin'] = 'INVALID-VIN-123'
    elif error_type == 'negative_price':
        record['sale_price'] = round(-abs(record['sale_price']), 2)
    elif error_type == 'invalid_date':
        record['sale_date'] = '2025-02-30'
    elif error_type == 'missing_model':
        record['vehicle_model'] = ''
        record['vehicle_series'] = ''
    elif error_type == 'duplicate_transaction':
        record['transaction_id'] = random.choice(existing_ids) if existing_ids else record['transaction_id']
    elif error_type == 'malformed_phone':
        record['customer_phone'] = '123-ABC-7890'
    elif error_type == 'bad_status':
        record['sales_status'] = 'UNKNOWN_STATUS'
    elif error_type == 'empty_dealer':
        record['dealer_name'] = ''
        record['dealer_location'] = ''
    elif error_type == 'bad_currency':
        record['currency'] = 'XXX'

    return record


def generate_record(index, existing_ids):
    model = random.choice(BMW_MODELS)
    series = random.choice(SERIES_TAGS)
    sale_date = datetime.now() - timedelta(days=random.randint(0, 730))
    sale_price = round(random.uniform(35000, 220000), 2)

    location = random.choice(DEALER_LOCATIONS)
    record = {
        'transaction_id': generate_transaction_id(index),
        'sale_date': sale_date.strftime('%Y-%m-%d'),
        'customer_id': f'CUST-{random.randint(100000, 999999)}',
        'customer_name': fake.name(),
        'customer_email': fake.company_email(),
        'customer_phone': generate_local_phone(location['country']),
        'customer_type': random.choice(CUSTOMER_TYPES),
        'dealer_name': f'BMW {fake.last_name()} Center',
        'dealer_location': location['city'],
        'dealer_country': location['country'],
        'vehicle_model': model,
        'vehicle_series': series,
        'vehicle_color': random.choice(COLORS),
        'vehicle_vin': random_vin(),
        'sale_price': sale_price,
        'currency': location['currency'],
        'payment_method': random.choice(PAYMENT_METHODS),
        'finance_status': random.choice(FINANCE_STATUS),
        'sales_status': random.choice(SALES_STATUSES),
        'warranty_years': random.choice([2, 3, 4, 5]),
        'sales_rep': fake.name(),
        'notes': fake.sentence(nb_words=10),
        'has_error': 'No',
        'error_reason': ''
    }

    if random.random() < ERROR_RATE:
        record = introduce_error(record, existing_ids)

    return record


def save_records(records, output_file):
    fieldnames = [
        'transaction_id', 'sale_date', 'customer_id', 'customer_name',
        'customer_email', 'customer_phone', 'customer_type', 'dealer_name',
        'dealer_location', 'dealer_country', 'vehicle_model', 'vehicle_series', 'vehicle_color',
        'vehicle_vin', 'sale_price', 'currency', 'payment_method',
        'finance_status', 'sales_status', 'warranty_years', 'sales_rep',
        'notes', 'has_error', 'error_reason'
    ]

    with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)


def main():
    parser = argparse.ArgumentParser(description='Generate BMW-style sales sample data with Faker.')
    parser.add_argument('--records', type=int, default=NUM_RECORDS,
                        help='Number of sales records to generate (default: 50000)')
    parser.add_argument('--output', type=str, default=OUTPUT_FILE,
                        help='CSV output filename')
    args = parser.parse_args()

    print(f'Generating {args.records:,} BMW-style sales records...')
    records = []
    existing_ids = []

    for idx in range(1, args.records + 1):
        record = generate_record(idx, existing_ids)
        records.append(record)
        existing_ids.append(record['transaction_id'])

        if idx % 1000 == 0:
            print(f'  Generated {idx:,} records...')

    print(f'Writing data to {args.output}...')
    save_records(records, args.output)

    error_count = sum(1 for record in records if record['has_error'] == 'Yes')
    print(f'\n✓ Generated {len(records):,} records')
    print(f'✓ Records with errors: {error_count:,} ({error_count / len(records) * 100:.1f}%)')
    print(f'✓ File saved: {args.output}')


if __name__ == '__main__':
    main()
