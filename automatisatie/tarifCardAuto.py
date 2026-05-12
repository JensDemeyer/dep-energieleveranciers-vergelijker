import subprocess
import os

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../DWH"))

def run_script(script_path):
    full_path = os.path.join(BASE_DIR, script_path)
    
    if not os.path.isfile(full_path):
        print(f"Bestand niet gevonden: {full_path}")
        return
    
    try:
        subprocess.run(["python", full_path], check=True)
    except subprocess.CalledProcessError as e:
        print(f"Fout bij uitvoeren van {script_path}: {e}")

if __name__ == "__main__":
    scripts = [
        "pdf_downloaden/Eneco/EnecoZonEnWind.py",
        "pdf_downloaden/Luminus/LuminusDynamic.py",
        "pdf_downloaden/Octa+/Octa+Dynamic.py",
        "pdf_downloaden/Octa+/OCta+EcoClear.py",
        "pdf_downloaden/Octa+/Octa+Fixed.py",
        "pdf_downloaden/Octa+/OCta+SmartVariabel.py",
        "pdf_downloaden/TotalEnergies/TotalEnergiesPixel.py",
        "pdf_downloaden/TotalEnergies/TotalEnergiesPixeleDrive.py",
        "pdf_downloaden/TotalEnergies/TotalEnergiesPixelNextVast.py",
        "pdf_downloaden/TotalEnergies/TotalEnergiesPixie.py",
        "pdf_downloaden/Dats24/Dats24Elektriciteit.py",
        "getTarief.py"
    ]
    
    for script in scripts:
        run_script(script)
