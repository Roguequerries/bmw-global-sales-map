import argparse
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

INPUT_FILE = 'bmw_sales_cleaned.csv'
OUTPUT_FILE = 'bmw_sales_global_sales_map.html'

CITY_TO_COUNTRY = {
    'Munich': 'Germany',
    'London': 'United Kingdom',
    'New York': 'United States',
    'Los Angeles': 'United States',
    'Shanghai': 'China',
    'Dubai': 'United Arab Emirates',
    'Tokyo': 'Japan',
    'Toronto': 'Canada',
    'Sao Paulo': 'Brazil',
    'Paris': 'France',
    'Milan': 'Italy',
    'Madrid': 'Spain',
    'Sydney': 'Australia',
    'Seoul': 'South Korea',
    'Mexico City': 'Mexico',
    'Johannesburg': 'South Africa',
    'Mumbai': 'India',
    'Riyadh': 'Saudi Arabia',
    'Moscow': 'Russia',
    'Singapore': 'Singapore',
    'Stockholm': 'Sweden',
    'Zurich': 'Switzerland',
    'Warsaw': 'Poland',
    'Amsterdam': 'Netherlands',
    'Brussels': 'Belgium',
    'Vienna': 'Austria',
    'Copenhagen': 'Denmark',
    'Oslo': 'Norway',
    'Istanbul': 'Turkey'
}

COUNTRY_TO_ISO3 = {
    'Germany': 'DEU',
    'United Kingdom': 'GBR',
    'United States': 'USA',
    'China': 'CHN',
    'United Arab Emirates': 'ARE',
    'Japan': 'JPN',
    'Canada': 'CAN',
    'Brazil': 'BRA',
    'France': 'FRA',
    'Italy': 'ITA',
    'Spain': 'ESP',
    'Australia': 'AUS',
    'South Korea': 'KOR',
    'Mexico': 'MEX',
    'South Africa': 'ZAF',
    'India': 'IND',
    'Saudi Arabia': 'SAU',
    'Russia': 'RUS',
    'Singapore': 'SGP',
    'Sweden': 'SWE',
    'Switzerland': 'CHE',
    'Poland': 'POL',
    'Netherlands': 'NLD',
    'Belgium': 'BEL',
    'Austria': 'AUT',
    'Denmark': 'DNK',
    'Norway': 'NOR',
    'Turkey': 'TUR'
}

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


def map_city_to_country(city):
    if pd.isna(city) or str(city).strip() == '':
        return 'Unknown'
    city_name = str(city).strip()
    return CITY_TO_COUNTRY.get(city_name, 'Unknown')


def build_country_sales(df):
    df = df.copy()

    if 'sale_price_usd' in df.columns:
        df['sales_value'] = pd.to_numeric(df['sale_price_usd'], errors='coerce')
    else:
        if 'sale_price' not in df.columns:
            raise ValueError("Input file must contain 'sale_price' column.")
        if 'currency' not in df.columns:
            raise ValueError("Input file must contain 'currency' column.")
        df['sale_price'] = pd.to_numeric(df['sale_price'], errors='coerce')
        df['sales_value'] = df.apply(
            lambda row: EXCHANGE_RATES_TO_USD.get(str(row['currency']), 0) * row['sale_price']
            if pd.notna(row['sale_price']) else 0,
            axis=1
        )

    if 'dealer_country' in df.columns:
        df['country'] = df['dealer_country'].astype(str).str.strip()
        df.loc[df['country'] == '', 'country'] = 'Unknown'
    elif 'dealer_location' in df.columns:
        df['country'] = df['dealer_location'].apply(map_city_to_country)
    else:
        raise ValueError("Input file must contain 'dealer_location' or 'dealer_country' column.")

    df['iso3'] = df['country'].apply(lambda x: COUNTRY_TO_ISO3.get(x, 'Unknown'))

    grouped = df.groupby('iso3', dropna=False).agg(
        country=('country', 'first'),
        total_sales_usd=('sales_value', 'sum'),
        sales_count=('sales_value', 'count')
    ).reset_index()
    grouped['average_sale_usd'] = (grouped['total_sales_usd'] / grouped['sales_count']).round(2)

    return grouped


def create_map(df, output_file):
    top_countries = df.sort_values('total_sales_usd', ascending=False).head(10)

    fig = make_subplots(
        rows=2,
        cols=1,
        specs=[[{'type': 'choropleth'}], [{'type': 'bar'}]],
        row_heights=[0.65, 0.35],
        vertical_spacing=0.08,
        subplot_titles=('BMW Global Sales by Country', 'Top 10 Countries by Total Sales (USD)')
    )

    choropleth = go.Choropleth(
        locations=df['iso3'],
        z=df['total_sales_usd'],
        text=df['country'],
        locationmode='ISO-3',
        colorscale='Blues',
        marker_line_color='white',
        marker_line_width=0.5,
        colorbar=dict(title='Total Sales', tickprefix='$', tickformat=',.0f'),
        hovertemplate='<b>%{text}</b><br>Total Sales: $%{z:,.2f}<br>Transactions: %{customdata[0]}<br>Avg Sale: $%{customdata[1]:,.2f}<extra></extra>',
        customdata=df[['sales_count', 'average_sale_usd']].values
    )

    bar = go.Bar(
        x=top_countries['country'],
        y=top_countries['total_sales_usd'],
        text=top_countries['sales_count'],
        texttemplate='Count: %{text}',
        textposition='outside',
        marker_color='royalblue',
        hovertemplate='<b>%{x}</b><br>Total Sales: $%{y:,.2f}<br>Transactions: %{text}<extra></extra>'
    )

    fig.add_trace(choropleth, row=1, col=1)
    fig.add_trace(bar, row=2, col=1)

    fig.update_layout(
        title={
            'text': 'BMW Global Sales Dashboard',
            'x': 0.5,
            'xanchor': 'center',
            'y': 0.95,
            'yanchor': 'bottom'
        },
        template='plotly_white',
        margin={'r': 10, 't': 110, 'l': 10, 'b': 20},
        height=900
    )
    fig.update_xaxes(tickangle=-45, row=2, col=1)
    fig.update_yaxes(title_text='Total Sales (USD)', row=2, col=1)

    fig.write_html(output_file, include_plotlyjs='cdn')
    fig.show()

    return fig


def main():
    parser = argparse.ArgumentParser(description='Create a global interactive map of BMW sales by country.')
    parser.add_argument('--input', type=str, default=INPUT_FILE, help='Input cleaned BMW CSV file')
    parser.add_argument('--output', type=str, default=OUTPUT_FILE, help='Output HTML map filename')
    args = parser.parse_args()

    df = pd.read_csv(args.input)
    country_sales = build_country_sales(df)

    if country_sales.empty:
        raise ValueError('No valid sales data found for map creation.')

    create_map(country_sales, args.output)
    print(f'Global sales dashboard saved to {args.output}')
    print('\nTop countries by sales:')
    print(country_sales.sort_values('total_sales_usd', ascending=False).head(10).to_string(index=False))


if __name__ == '__main__':
    main()
