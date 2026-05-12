import os
import requests
from createTabels import find_repo_root

def download_zip(url, save_folder):
    response = requests.get(url)
    
    if response.status_code == 200:
        zip_path = os.path.join(save_folder, 'file.zip')
        with open(zip_path, 'wb') as zip_file:
            zip_file.write(response.content)
        print(f"File saved to {zip_path}")
    else:
        print(f"Failed to download. Status code: {response.status_code}")

url = 'https://opendata.fluvius.be/api/datasets/1.0/1_50-verbruiksprofielen-dm-elek-kwartierwaarden-voor-een-volledig-jaar/attachments/p6269_1_50_dmk_sample_elek_zip/'
save_folder = find_repo_root() / 'data' / 'input'
download_zip(url, save_folder)
