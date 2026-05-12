import os
import re
import requests
from bs4 import BeautifulSoup
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from root import find_repo_root
url = "https://www.durfbesparen.be/energie/tariefkaarten/1-totalenergies/1-7608-pixel-next-vast"

root = find_repo_root()
pdf_path = root / 'data' / 'pdfs' / 'TotalEnergies' / 'TotalEnergiesPixelNextVast'

response = requests.get(url)
if response.status_code != 200:
    print("Failed to retrieve the page.")
    exit()

soup = BeautifulSoup(response.text, "html.parser")

# Find all PDF links, excluding those ending with 2022 before .pdf
pdf_links = []
for a in soup.find_all('a', href=True):
    href = a['href']
    if href.endswith('.pdf'):
        match = re.search(r'(\d{4})(?=\.pdf$)', href)  # Find year before ".pdf"
        if not match or int(match.group(1)) >= 2023:  # Allow if no year or 2023+
            pdf_links.append(href)
            
if not pdf_links:
    print("No PDF links found.")
    exit()

for link in pdf_links:
    pdf_url = link if link.startswith("http") else url.rsplit("/", 1)[0] + "/" + link
    pdf_name = os.path.join(pdf_path, os.path.basename(pdf_url))
    
    print(f"Downloading {pdf_url}...")
    pdf_response = requests.get(pdf_url)
    if pdf_response.status_code == 200:
        with open(pdf_name, "wb") as f:
            f.write(pdf_response.content)
        print(f"Saved: {pdf_name}")
    else:
        print(f"Failed to download: {pdf_url}")

print("Download complete.")
