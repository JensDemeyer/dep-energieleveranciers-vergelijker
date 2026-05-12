import re
import requests
from bs4 import BeautifulSoup
import sys
import os
from datetime import datetime, timedelta

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from root import find_repo_root

url = "https://www.durfbesparen.be/energie/tariefkaarten/1-octa/1-7460-dynamic"
root = find_repo_root()
pdf_path = root / 'data' / 'pdfs' / 'Octa+' / 'Octa+Dynamic'

response = requests.get(url)
if response.status_code != 200:
    print("Failed to retrieve the page.")
    exit()

soup = BeautifulSoup(response.text, "html.parser")

# Extract available PDF links
pdf_links = []
for a in soup.find_all('a', href=True):
    href = a['href']
    if href.endswith('.pdf'):
        match = re.search(r'(\w+)-(\d{4})\.pdf$', href)
        if match:
            maand, jaar = match.groups()
            if int(jaar) >= 2023:  # Only consider 2023+ PDFs
                pdf_links.append((href, maand, jaar))

if not pdf_links:
    print("Geen PDF-links gevonden.")
    exit()

maand_volgorde = {m: i for i, m in enumerate([
    "januari", "februari", "maart", "april", "mei", "juni", "juli", "augustus", "september", "oktober", "november", "december"
])}

maand_namen = {
    "January": "januari", "February": "februari", "March": "maart", "April": "april", "May": "mei", "June": "juni", "July": "juli", 
    "August": "augustus", "September": "september", "October": "oktober", "November": "november", "December": "december"
}

def sorteer_sleutel(item):
    return (int(item[2]), maand_volgorde[item[1].lower()])

pdf_links.sort(key=sorteer_sleutel)

# Download PDFs and check for missing months
vorige_pdf = None
verwachte_datum = datetime(2023, 5, 1)

for link, maand, jaar in pdf_links:
    huidige_datum = datetime(int(jaar), maand_volgorde[maand.lower()] + 1, 1)
    pdf_url = link if link.startswith("http") else url.rsplit("/", 1)[0] + "/" + link
    pdf_naam = os.path.join(pdf_path, os.path.basename(pdf_url))

    while verwachte_datum < huidige_datum:
        if vorige_pdf:
            nederlands_maand = maand_namen[verwachte_datum.strftime('%B')]
            ontbrekende_pdf_naam = os.path.join(pdf_path, f"{nederlands_maand}-{verwachte_datum.strftime('%Y')}.pdf")
            print(f"Ontbrekende maand gedetecteerd: {verwachte_datum.strftime('%B %Y')}, kopieer {vorige_pdf} -> {ontbrekende_pdf_naam}")
            with open(vorige_pdf, "rb") as src, open(ontbrekende_pdf_naam, "wb") as dst:
                dst.write(src.read())
        verwachte_datum += timedelta(days=31)
        verwachte_datum = verwachte_datum.replace(day=1)
    
    print(f"Downloaden {pdf_url}...")
    pdf_response = requests.get(pdf_url)
    if pdf_response.status_code == 200:
        with open(pdf_naam, "wb") as f:
            f.write(pdf_response.content)
        print(f"Opgeslagen: {pdf_naam}")
        vorige_pdf = pdf_naam  # Update laatst succesvol gedownloade PDF
    else:
        print(f"Mislukt om te downloaden: {pdf_url}")

    verwachte_datum += timedelta(days=31)
    verwachte_datum = verwachte_datum.replace(day=1)

print("Download voltooid.")