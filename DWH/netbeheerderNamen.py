import requests
import pandas as pd
from io import StringIO
from createTabels import find_repo_root

def fetch_fluvius_data():
    root = find_repo_root()
    csv_path = root / 'data' / 'input' / 'NetbeheerderNamen.csv'

    url = "https://www.fluvius.be/nl/wijzigingen-netbeheerders-2025/wie-is-mijn-netbeheerder-vanaf-1-01-2025"
    
    response = requests.get(url)
    html_content = response.text
    
    # Wrap HTML content in StringIO (warning)
    tables = pd.read_html(StringIO(html_content))
    
    # Haal de eerste tabel eruit met de juiste afmetingen
    for table in tables:
        if table.shape[1] == 2:
            return table
    
    return None

def process_table(dataframe):
    processed_rows = []
    key_counter = 1
    
    for _, row in dataframe.iterrows():
        oude_namen = row.iloc[0].split(" en ")  # FutureWarning
        nieuwe_naam = row.iloc[1]
        
        for oude_naam in oude_namen:
            processed_rows.append([key_counter, oude_naam.strip(), nieuwe_naam])
        key_counter += 1  # zelfde key voor splitsingen
    
    return pd.DataFrame(processed_rows, columns=["Key", "Oude Netbeheerder", "Nieuwe Netbeheerder"])

def save_to_csv(dataframe, path):
    dataframe.columns = ['Key', 'Oude Netbeheerder', 'Nieuwe Netbeheerder']  # Kolomnamen instellen

    # Voeg de extra netbeheerders toe die hun naam behouden (lijn onder tabel)
    extra_rows = pd.DataFrame({
        "Key": [len(dataframe) + 1, len(dataframe) + 2, len(dataframe) + 3],
        "Oude Netbeheerder": ["Fluvius Antwerpen", "Fluvius Limburg", "Riobra"],
        "Nieuwe Netbeheerder": ["Fluvius Antwerpen", "Fluvius Limburg", "Riobra"]
    })
    
    dataframe = pd.concat([dataframe, extra_rows], ignore_index=True)

    dataframe.to_csv(path, index=False)
    print(f"Data opgeslagen in {path}")

if __name__ == "__main__":
    data = fetch_fluvius_data()
    if data is not None:
        processed_data = process_table(data)
        root = find_repo_root()
        csv_path = root / 'data' / 'input' / 'NetbeheerderNamen.csv'
        save_to_csv(processed_data, csv_path)
    else:
        print("Geen geldige tabel gevonden.")
