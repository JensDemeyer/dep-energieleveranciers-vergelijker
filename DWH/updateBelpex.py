import requests
from createTabels import find_repo_root
import pdfplumber
import pandas as pd
from datetime import datetime

# Download PDF
pdf_url = "https://www.luminus.be/-/media/general/indices/indexen_res_nl.pdf"
root = find_repo_root()
pdf_path = root / 'data' / 'input' / 'Belpex_RLP_MPrice.pdf'

response = requests.get(pdf_url)
with open(pdf_path, "wb") as f:
    f.write(response.content)

# Open the PDF and extract the table
with pdfplumber.open(pdf_path) as pdf:
    page = pdf.pages[0]
    tables = page.extract_tables()

# Create a DataFrame from the third table (index 2)
df = pd.DataFrame(tables[2])

print(df)
# Dynamically get the number of years (columns minus 1 for the months column)

num_years = len(df.columns)
num_months = len(df)

date_key_price_pairs = []
for year_idx in range(num_years):
    for month_idx in range(num_months):
        price = df.iloc[month_idx][year_idx]
        if price:
            price = str(price).replace(',', '.')
            try:
                price = float(price)  # Convert price to float
            except ValueError:
                price = None  # If conversion fails, set as None
        year = 2023 + year_idx
        month = month_idx + 1
        date_key = datetime(year, month, 1).strftime('%Y%m%d')
        date_key_price_pairs.append([date_key, price])

# Create a new DataFrame with DateKey and price
output_df = pd.DataFrame(date_key_price_pairs, columns=["DateKey", "belpex_RLP_Mprice"])

output_df.to_csv(f"{root}/data/input/belpex_RLP_Mprice.csv", index=False)
