from pathlib import Path
import pdfplumber
import os
import re
import pandas as pd
import fitz
# import PyPDF2

def find_repo_root():
    current_dir = Path(__file__).resolve()
    while current_dir != current_dir.parent:
        if (current_dir / '.git').exists():  # Check if .git exists in this directory
            return current_dir
        current_dir = current_dir.parent

def replace_slash_with_none(values):
    return [None if value == '/' else value for value in values]

def convert_to_float(value):
    if type(value) == str:
        return float(value.replace(',', '.'))
    else:
        return value

def remove_newlines(input_string):
    if type(input_string) == str:
        return input_string.replace('\n', '').replace(",", ".")
    else:
        return input_string
    
def remove_newlines_with_space(input_string):
    if type(input_string) == str:
        return input_string.replace('\n', ' ')
    else:
        return input_string

def extract_table_from_pdf(pdf_path, table_id, page_number):
    with pdfplumber.open(pdf_path) as pdf:
        page = pdf.pages[page_number - 1]  # page_number is 1-based
        tables = page.extract_tables()

        if table_id < len(tables):
            return tables[table_id]

        else:
            return None

def extract_words_from_pdf(pdf_path, page_number):
    with pdfplumber.open(pdf_path) as pdf:
        page = pdf.pages[page_number - 1]  # page_number is 1-based
        text = page.extract_text()
        return text

        
def extract_line_from_pdf_fitz(pdf_path, line_id, page_number):
    doc = fitz.open(pdf_path)
    text = doc[page_number - 1].get_text()
    lines = text.split("\n")
    return lines[line_id]

def extract_lines_from_pdf_fitz(pdf_path, page_number):
    doc = fitz.open(pdf_path)
    text = doc[page_number - 1].get_text()
    lines = text.split("\n")
    return lines

def extractDateKey(file):
    match = re.search(r'([a-zA-Z]+)-(\d{4})\.pdf$', file)

    month_map = {
        'januari': '01', 'februari': '02', 'maart': '03', 'april': '04',
        'mei': '05', 'juni': '06', 'juli': '07', 'augustus': '08',
        'september': '09', 'oktober': '10', 'november': '11', 'december': '12'
    }

    if match:
        month_name = match.group(1).lower()  # Get month name and convert to lowercase
        year = match.group(2)  # Get year

        # Convert month name to month number
        if month_name in month_map:
            month_number = month_map[month_name]
            datekey = int(f"{year}{month_number}01")
            return datekey
        else:
            raise ValueError(f"Invalid month name '{month_name}' found in the filename.")
    else:
        raise ValueError("No valid date found in the filename")
    
    
def convert_comma_to_dot(value):
    if isinstance(value, str):
        return value.replace(',', '.').replace('\n', ' ').strip()  # Verwijder enters en trim
    return value
    
def fix1(s):
    if isinstance(s, str):
        s = s.replace(" ", "")  # Remove all spaces to ensure negative numbers stay intact
        numbers = re.findall(r"-?\d+\.?\d*", s)  # Match numbers with optional negative sign
        return [convert_to_float(numbers[0]), convert_to_float(numbers[-1])]
    else:
        return [None, None]  # Return None if no numbers are found

def extractRegion(pdf_path, x0, y0, x1, y1, page_number=0):
    with pdfplumber.open(pdf_path) as pdf:
        page = pdf.pages[page_number]  # Selecteer de pagina
        cropping_box = (x0, y0, x1, y1)
        cropped_page = page.within_bbox(cropping_box)
        return cropped_page.extract_text()

def split(s):
    # Vervang lange mintekens door een standaard minteken
    s = s.replace('–', '-')
    s = remove_newlines(s)

    s.replace(")", "").replace(",", ".").split()

    return [convert_to_float(s[3]), convert_to_float(s[5])]

# ----------------------------- ^^^^ HELPERS ^^^^ ----------------------------- #

def TotalEnergiesPixel():
    energySupName = "TotalEnergies"
    energyContractName = "TotalEnergiesPixel"
    energyContractType = "Variable"
    directory = find_repo_root() / 'data' / 'pdfs' / 'TotalEnergies' / 'TotalEnergiesPixel'
    data_list = []

    for file in os.listdir(directory):
        file_path = os.path.join(directory, file)
        dateKey = extractDateKey(file)
        [SingleMeterConsuption, DualMeterPeak, DualMeterDip, MeterExclNight] = [[None, None], [None, None], [None, None], [None, None]]
        [SingleMeterConsuptionInjection, DualMeterPeakInjection, DualMeterDipInjection, MeterExclNightInjection] = [[None, None], [None, None], [None, None], [None, None]]
        FixedFeeConsumption = None

        try:
            if dateKey >= 20240801:
                FixedFeeConsumption = extract_table_from_pdf(file_path, 0, 1)[2][0]
                [SingleMeterConsuption, DualMeterPeak, DualMeterDip, MeterExclNight] = [fix1(convert_comma_to_dot(t)) for t in extract_table_from_pdf(file_path, 1, 1)[5]]
                [SingleMeterConsuptionInjection, DualMeterPeakInjection, DualMeterDipInjection, MeterExclNightInjection] = [fix1(convert_comma_to_dot(t)) for t in replace_slash_with_none(extract_table_from_pdf(file_path, 1, 1)[8])]
            else:
                FixedFeeConsumption = extract_table_from_pdf(file_path, 0, 1)[1][0]
                [SingleMeterConsuption, DualMeterPeak, DualMeterDip, MeterExclNight] = [fix1(convert_comma_to_dot(t)) for t in extract_table_from_pdf(file_path, 1, 1)[4]]
        except Exception as e:
            print(f"{dateKey}: {e}")

        if dateKey >= 20240801:
            wkk = extractRegion(file_path, 377, 556, 454, 588)
        elif dateKey < 20240801:
            wkk = extractRegion(file_path, 377, 599, 454, 641)
        wkk = convert_comma_to_dot(wkk)

        data_list.append({
            'energySupName': energySupName,
            'energyContractName': energyContractName,
            'energyContractType': energyContractType,
            'DateKey': dateKey,
            'SingleMeterFixed': None,
            'DualMeterPeakFixed': None,
            'DualMeterDipFixed': None,
            'MeterExclNightFixed': None,
            'SingleMeterConsumptionMeterFactor': SingleMeterConsuption[0],
            'SingleMeterConsumptionBalancingCost': SingleMeterConsuption[1],
            'DualMeterPeakMeterFactor': DualMeterPeak[0],
            'DualMeterPeakBalancingCost': DualMeterPeak[1],
            'DualMeterDipMeterFactor': DualMeterDip[0],
            'DualMeterDipBalancingCost': DualMeterDip[1],
            'MeterExclNightMeterFactor': MeterExclNight[0],
            'MeterExclNightBalancingCost': MeterExclNight[1],
            'SingleMeterConsumptionInjectionMeterFactor': SingleMeterConsuptionInjection[0],
            'SingleMeterConsumptionInjectionBalancingCost': SingleMeterConsuptionInjection[1],
            'DualMeterPeakInjectionMeterFactor': DualMeterPeakInjection[0],
            'DualMeterPeakInjectionBalancingCost': DualMeterPeakInjection[1],
            'DualMeterDipInjectionMeterFactor': DualMeterDipInjection[0],
            'DualMeterDipInjectionBalancingCost': DualMeterDipInjection[1],
            'MeterExclNightInjectionMeterFactor': MeterExclNightInjection[0],
            'MeterExclNightInjectionBalancingCost': MeterExclNightInjection[1],
            'GreenElectricity': None,
            'FixedFeeConsumption': round(convert_to_float(FixedFeeConsumption)/12, 4),
            'WKK': wkk
        })

    df = pd.DataFrame(data_list)
    path = find_repo_root() / 'data' / 'tarifCards'
    os.makedirs(path, exist_ok=True)
    df.to_csv(path / 'TotalEnergiesPixel.csv', index=False)

def TotalEnergiesPixelEdrive():
    energySupName = "TotalEnergies"
    energyContractName = "TotalEnergiesPixelEdrive"
    directory = find_repo_root() / 'data' / 'pdfs' / 'TotalEnergies' / 'TotalEnergiesPixeleDrive'
    data_list = []

    for file in os.listdir(directory):
        file_path = os.path.join(directory, file)
        dateKey = extractDateKey(file)
        [SingleMeterConsuption, DualMeterPeak, DualMeterDip, MeterExclNight] = [[None, None], [None, None], [None, None], [None, None]]
        [SingleMeterConsuptionInjection, DualMeterPeakInjection, DualMeterDipInjection, MeterExclNightInjection] = [[None, None], [None, None], [None, None], [None, None]]
        [SingleMeterConsuptionFixed, DualMeterPeakFixed, DualMeterDipFixed, MeterExclNightFixed] = [None, None, None, None]
        FixedFeeConsumption = None
        energyContractType = "Variable"
            
        try:
            if dateKey >= 20240801:
                energyContractType = "Variable"
                FixedFeeConsumption = extract_table_from_pdf(file_path, 0, 1)[2][0]
                [SingleMeterConsuption, DualMeterPeak, DualMeterDip, MeterExclNight] = [fix1(convert_comma_to_dot(t)) for t in extract_table_from_pdf(file_path, 1, 1)[5]]
                [SingleMeterConsuptionInjection, DualMeterPeakInjection, DualMeterDipInjection, MeterExclNightInjection] = [fix1(convert_comma_to_dot(t)) for t in replace_slash_with_none(extract_table_from_pdf(file_path, 1, 1)[8])]
            elif dateKey <= 20230801:
                energyContractType = "Fixed"
                FixedFeeConsumption = extract_table_from_pdf(file_path, 0, 1)[1][0]
                [SingleMeterConsuptionFixed, DualMeterPeakFixed, DualMeterDipFixed, MeterExclNightFixed] = [convert_to_float(t) for t in extract_table_from_pdf(file_path, 1, 1)[3]]
            else:
                energyContractType = "Variable"
                FixedFeeConsumption = extract_table_from_pdf(file_path, 0, 1)[1][0]
                [SingleMeterConsuption, DualMeterPeak, DualMeterDip, MeterExclNight] = [fix1(convert_comma_to_dot(t)) for t in extract_table_from_pdf(file_path, 1, 1)[4]]
        except Exception as e:
            print(f"{dateKey}: {e}")

        if dateKey >= 20241201:
            wkk = extractRegion(file_path, 376, 556, 453, 586)
        elif dateKey <= 20241201 and dateKey >= 20240801:
            wkk = extractRegion(file_path, 376, 567, 455, 600)
        elif dateKey <= 20240801:
            wkk = extractRegion(file_path, 376, 598, 450, 641)
        convert_comma_to_dot(wkk)

        data_list.append({
            'energySupName': energySupName,
            'energyContractName': energyContractName,
            'energyContractType': energyContractType,
            'DateKey': dateKey,
            'SingleMeterFixed': SingleMeterConsuptionFixed,
            'DualMeterPeakFixed': DualMeterPeakFixed,
            'DualMeterDipFixed': DualMeterDipFixed,
            'MeterExclNightFixed': MeterExclNightFixed,
            'SingleMeterConsumptionMeterFactor': SingleMeterConsuption[0],
            'SingleMeterConsumptionBalancingCost': SingleMeterConsuption[1],
            'DualMeterPeakMeterFactor': DualMeterPeak[0],
            'DualMeterPeakBalancingCost': DualMeterPeak[1],
            'DualMeterDipMeterFactor': DualMeterDip[0],
            'DualMeterDipBalancingCost': DualMeterDip[1],
            'MeterExclNightMeterFactor': MeterExclNight[0],
            'MeterExclNightBalancingCost': MeterExclNight[1],
            'SingleMeterConsumptionInjectionMeterFactor': SingleMeterConsuptionInjection[0],
            'SingleMeterConsumptionInjectionBalancingCost': SingleMeterConsuptionInjection[1],
            'DualMeterPeakInjectionMeterFactor': DualMeterPeakInjection[0],
            'DualMeterPeakInjectionBalancingCost': DualMeterPeakInjection[1],
            'DualMeterDipInjectionMeterFactor': DualMeterDipInjection[0],
            'DualMeterDipInjectionBalancingCost': DualMeterDipInjection[1],
            'MeterExclNightInjectionMeterFactor': MeterExclNightInjection[0],
            'MeterExclNightInjectionBalancingCost': MeterExclNightInjection[1],
            'GreenElectricity': None,
            'FixedFeeConsumption': round(convert_to_float(FixedFeeConsumption)/12, 4),
            'WKK': convert_to_float(wkk)
        })

    df = pd.DataFrame(data_list)
    path = find_repo_root() / 'data' / 'tarifCards'
    os.makedirs(path, exist_ok=True)
    df.to_csv(path / 'TotalEnergiesPixeleDrive.csv', index=False)

def TotalEnergiesPixelNextFixed():
    energySupName = "TotalEnergies"
    energyContractName = "TotalEnergiesPixelNextFixed"
    energyContractType = "Fixed"
    directory = find_repo_root() / 'data' / 'pdfs' / 'TotalEnergies' / 'TotalEnergiesPixelNextVast'
    data_list = []

    for file in os.listdir(directory):
        file_path = os.path.join(directory, file)
        dateKey = extractDateKey(file)
        [SingleMeterConsuption, DualMeterPeak, DualMeterDip, MeterExclNight] = [None, None, None, None]
        FixedFeeConsumption = None

        if dateKey >= 20240801:
            FixedFeeConsumption = extract_table_from_pdf(file_path, 0, 1)[2][0]
            [SingleMeterConsuption, DualMeterPeak, DualMeterDip, MeterExclNight] = [convert_to_float(t) for t in extract_table_from_pdf(file_path, 1, 1)[4]]
        else:
            FixedFeeConsumption = extract_table_from_pdf(file_path, 0, 1)[1][0]
            [SingleMeterConsuption, DualMeterPeak, DualMeterDip, MeterExclNight] = [convert_to_float(t) for t in extract_table_from_pdf(file_path, 1, 1)[3]]
        
        if dateKey >= 20241201:
            wkk = extractRegion(file_path, 377, 556, 453, 582)
        elif dateKey <= 20241200 and dateKey >= 20240801:
            wkk = extractRegion(file_path, 400, 570, 430, 590)
        elif dateKey <= 20240801:
            wkk = extractRegion(file_path, 376, 598, 450, 641)
    
        data_list.append({
            'energySupName': energySupName,
            'energyContractName': energyContractName,
            'energyContractType': energyContractType,
            'DateKey': dateKey,
            'SingleMeterFixed': SingleMeterConsuption,
            'DualMeterPeakFixed': DualMeterPeak,
            'DualMeterDipFixed': DualMeterDip,
            'MeterExclNightFixed': MeterExclNight,
            'SingleMeterConsumptionMeterFactor': None,
            'SingleMeterConsumptionBalancingCost': None,
            'DualMeterPeakMeterFactor': None,
            'DualMeterPeakBalancingCost': None,
            'DualMeterDipMeterFactor': None,
            'DualMeterDipBalancingCost': None,
            'MeterExclNightMeterFactor': None,
            'MeterExclNightBalancingCost': None,
            'SingleMeterConsumptionInjectionMeterFactor': None,
            'SingleMeterConsumptionInjectionBalancingCost': None,
            'DualMeterPeakInjectionMeterFactor': None,
            'DualMeterPeakInjectionBalancingCost': None,
            'DualMeterDipInjectionMeterFactor': None,
            'DualMeterDipInjectionBalancingCost': None,
            'MeterExclNightInjectionMeterFactor': None,
            'MeterExclNightInjectionBalancingCost': None,
            'GreenElectricity': None,
            'FixedFeeConsumption': round(convert_to_float(FixedFeeConsumption)/12, 4),
            'WKK': convert_to_float(wkk)
        })

    df = pd.DataFrame(data_list)
    path = find_repo_root() / 'data' / 'tarifCards'
    os.makedirs(path, exist_ok=True)
    df.to_csv(path / 'TotalEnergiesPixelNextFixed.csv', index=False)

def TotalEnergiesPixie():
    energySupName = "TotalEnergies"
    energyContractName = "TotalEnergiesPixie"
    energyContractType = "Variable"
    directory = find_repo_root() / 'data' / 'pdfs' / 'TotalEnergies' / 'TotalEnergiesPixie'
    data_list = []

    for file in os.listdir(directory):
        file_path = os.path.join(directory, file)
        dateKey = extractDateKey(file)
        [SingleMeterConsuption, DualMeterPeak, DualMeterDip, MeterExclNight] = [[None, None], [None, None], [None, None], [None, None]]
        [SingleMeterConsuptionInjection, DualMeterPeakInjection, DualMeterDipInjection, MeterExclNightInjection] = [[None, None], [None, None], [None, None], [None, None]]
        FixedFeeConsumption = None
        def fix1(s):
            if isinstance(s, str):
                s = s.replace(" ", "")  # Remove all spaces to ensure negative numbers stay intact
                numbers = re.findall(r"-?\d+\.?\d*", s)  # Match numbers with optional negative sign
                return [convert_to_float(numbers[0]), convert_to_float(numbers[-1])]
            else:
                return [None, None]  # Return None if no numbers are found

        try:
            if dateKey >= 20240801:
                FixedFeeConsumption = extract_table_from_pdf(file_path, 0, 1)[2][0]
                # wkk = convert_to_float(extract_words_from_pdf(file_path, 1).split("\n")[52].split(" ")[-1])
                [SingleMeterConsuption, DualMeterPeak, DualMeterDip, MeterExclNight] = [fix1(convert_comma_to_dot(t)) for t in extract_table_from_pdf(file_path, 1, 1)[5]]
                [SingleMeterConsuptionInjection, DualMeterPeakInjection, DualMeterDipInjection, MeterExclNightInjection] = [fix1(convert_comma_to_dot(t)) for t in replace_slash_with_none(extract_table_from_pdf(file_path, 1, 1)[8])]
            else:
                FixedFeeConsumption = extract_table_from_pdf(file_path, 0, 1)[1][0]
                [SingleMeterConsuption, DualMeterPeak, DualMeterDip, MeterExclNight] = [fix1(convert_comma_to_dot(t)) for t in extract_table_from_pdf(file_path, 1, 1)[4]]
        except Exception as e:
            print(f"{dateKey}: {e}")

        if dateKey >= 20241201:
            wkk = extractRegion(file_path, 377, 556, 453, 582)
        elif dateKey <= 20241200 and dateKey >= 20240801:
            wkk = extractRegion(file_path, 400, 570, 430, 590)
        elif dateKey <= 20240801:
            wkk = extractRegion(file_path, 376, 598, 450, 641)
        
        data_list.append({
            'energySupName': energySupName,
            'energyContractName': energyContractName,
            'energyContractType': energyContractType,
            'DateKey': dateKey,
            'SingleMeterFixed': None,
            'DualMeterPeakFixed': None,
            'DualMeterDipFixed': None,
            'MeterExclNightFixed': None,
            'SingleMeterConsumptionMeterFactor': SingleMeterConsuption[0],
            'SingleMeterConsumptionBalancingCost': SingleMeterConsuption[1],
            'DualMeterPeakMeterFactor': DualMeterPeak[0],
            'DualMeterPeakBalancingCost': DualMeterPeak[1],
            'DualMeterDipMeterFactor': DualMeterDip[0],
            'DualMeterDipBalancingCost': DualMeterDip[1],
            'MeterExclNightMeterFactor': MeterExclNight[0],
            'MeterExclNightBalancingCost': (MeterExclNight)[1],
            'SingleMeterConsumptionInjectionMeterFactor': SingleMeterConsuptionInjection[0],
            'SingleMeterConsumptionInjectionBalancingCost': SingleMeterConsuptionInjection[1],
            'DualMeterPeakInjectionMeterFactor': DualMeterPeakInjection[0],
            'DualMeterPeakInjectionBalancingCost': DualMeterPeakInjection[1],
            'DualMeterDipInjectionMeterFactor': DualMeterDipInjection[0],
            'DualMeterDipInjectionBalancingCost': DualMeterDipInjection[1],
            'MeterExclNightInjectionMeterFactor': MeterExclNightInjection[0],
            'MeterExclNightInjectionBalancingCost': MeterExclNightInjection[1],
            'GreenElectricity': None,
            'FixedFeeConsumption': round(convert_to_float(FixedFeeConsumption)/12, 4),
            'WKK': convert_to_float(wkk)
        })

    df = pd.DataFrame(data_list)
    path = find_repo_root() / 'data' / 'tarifCards'
    os.makedirs(path, exist_ok=True)
    df.to_csv(path / 'TotalEnergiesPixie.csv', index=False)

def OctaPlusDynamic():
    energySupName = "OCTA+"
    energyContractName = "OctaPlusDynamic"
    energyContractType = "Dynamic"
    directory = find_repo_root() / 'data' / 'pdfs' / 'Octa+' / 'Octa+Dynamic'
    data_list = []
    
    formula_pattern = re.compile(r"Belpex\s?(?:Hourly|H)\s?\*\s?[0-9,\.]+\s?[\+\-]\s?[0-9,\.]+")
    section_end_marker = "Specifieke Voorwaarden voor Dynamice Producten"
    pre = "De elektriciteitsprijs" 

    for file in os.listdir(directory):       
        file_path = os.path.join(directory, file)

        dateKey = extractDateKey(file)
        first_formula = None
        last_formula_before_section = None
        fixed_fee_consumption = None
        extracted_text = None  # Ensure the variable is initialized

        pdfInLijnen = extract_lines_from_pdf_fitz(file_path, 1)
        for i, line in enumerate(pdfInLijnen):
            if line == "Gratis":  # Controleer of de regel "Gratis" bevat
                if i + 1 < len(pdfInLijnen):  # Zorg ervoor dat er een volgende regel bestaat
                    fixed_fee_consumption = pdfInLijnen[i + 1]
                    break  # Stop de loop zodra de waarde is toegekend

        # Haal de tekst van pagina 2 op
        pdf = extract_words_from_pdf(file_path, 2)
        pdf = remove_newlines_with_space(pdf)

        # Controleer of pagina 3 bestaat
        try:
            pdfPage3 = extract_words_from_pdf(file_path, 3)
            pdf = pdf + pdfPage3
        except IndexError:
            pass

        belpex_pattern = r"Belpex\s+(?:Hourly|H)?\s*\*\s*\d+(?:,\d+)?\s*[\+\–-]\s*\d+(?:,\d+)?"       
        matches = re.findall(belpex_pattern, pdf) 
        single_meter_consumption = matches[0]
        single_meter_injection = matches[-1]

        def splits(inp):
            inp = remove_newlines(inp)
            return inp.replace(")", "").replace(",", ".").split()
        
        # Extractie van MeterFactor en BalancingCost, delen door 10 en afronden op 3 decimalen
        SingleMeterConsumptionMeterFactor = round(float(splits(single_meter_consumption)[3]) / 10, 3)
        SingleMeterConsumptionBalancingCost = round(float(splits(single_meter_consumption)[5]) / 10, 3)
        SingleMeterInjectionMeterFactor = round(float(splits(single_meter_injection)[3]) / 10, 3)
        SingleMeterInjectionBalancingCost = round(float(splits(single_meter_injection)[5]) / 10, 3)

        kostenWKKPattern = r"Kosten WKK\s+(\d+,\d+)"
        if dateKey == 20230101:
            kostenWKKPattern = r"Kosten WKK\s*-\s*(\d+,\d+)"
        match = re.search(kostenWKKPattern, pdf)
        KostenWKK = match.group(1) if match else None

        data_list.append({
            'energySupName': energySupName,
            'energyContractName': energyContractName,
            'energyContractType': energyContractType,
            'DateKey': dateKey,
            'SingleMeterFixed': None,
            'DualMeterPeakFixed': None,
            'DualMeterDipFixed': None,
            'MeterExclNightFixed': None,
            'SingleMeterConsumptionMeterFactor': SingleMeterConsumptionMeterFactor,
            'SingleMeterConsumptionBalancingCost': SingleMeterConsumptionBalancingCost,
            'DualMeterPeakMeterFactor': None,
            'DualMeterPeakBalancingCost': None,
            'DualMeterDipMeterFactor': None,
            'DualMeterDipBalancingCost': None,
            'MeterExclNightMeterFactor': None,
            'MeterExclNightBalancingCost': None,
            'SingleMeterConsuptionInjectionMeterFactor': SingleMeterInjectionMeterFactor,
            'SingleMeterConsuptionInjectionBalancingCost': SingleMeterInjectionBalancingCost,
            'DualMeterPeakInjectionMeterFactor': None,
            'DualMeterPeakInjectionBalancingCost': None,
            'DualMeterDipInjectionMeterFactor': None,
            'DualMeterDipInjectionBalancingCost': None,
            'MeterExclNightInjection': None,
            'GreenElectricity': None,
            'FixedFeeConsumption': convert_to_float(fixed_fee_consumption) / 12,
            'WKK': convert_to_float(KostenWKK)
        })
    
    df = pd.DataFrame(data_list)
    path = find_repo_root() / 'data' / 'tarifCards'
    os.makedirs(path, exist_ok=True)
    df.to_csv(path / 'OCTA+Dynamic.csv', index=False)

def Eneco(): 
    energySupName = "Eneco"
    energyContractName = "Eneco wind en zon"
    energyContractType = "Variable"
    directory = find_repo_root() / 'data' / 'pdfs' / 'Eneco'
    data_list = []

    for file in os.listdir(directory):
        file_path = os.path.join(directory, file)
        dateKey = extractDateKey(file_path)
        doc = fitz.open(file_path)
        text = doc[0].get_text()
        lines = text.split("\n")
        def split(inp):
            inp = remove_newlines(inp)
            return inp.replace(")", " ").replace(",", ".").replace("(", "").split()
        def list_to_string(lst):
            if isinstance(lst, list):
                return " ".join(lst).replace(",", ".")
            return str(lst) 
        
        table = extract_table_from_pdf(file_path, 1, 1)
        if table and len(table) > 5 and len(table[5]) > 1:
            consumption_value = convert_comma_to_dot(table[5][1])  
        else:
            consumption_value = None
        
        injection = extract_table_from_pdf(file_path, 2, 2)
        if injection and len(injection) > 2:
            injection = convert_comma_to_dot(injection[2])

        if dateKey == 20230101:
            FixedFeeConsumption = lines[16]
        else:
            FixedFeeConsumption = lines[14]
        if dateKey == 20230701:
            consumption_value = "(0,102 x Belpex-RLP-M + 4,722)"
            injection = ['0,075 X BELPEX -2']
            FixedFeeConsumption = "65,00"

        if dateKey == 20240201:
            injection = -round(float(split(list_to_string(injection))[4]), 1)
        else:
            injection = float(split(list_to_string(injection))[3])
  
        if dateKey >= 20240201:
            WKK = extractRegion(file_path, 534, 543, 572, 556)
        elif dateKey <= 20230301:
            WKK = extractRegion(file_path, 534, 650, 572, 664)
        elif dateKey == 20230701: #Idk wrm deze niet gepakt word 
            WKK = 2.25
        elif dateKey >= 20230401 and dateKey <= 20240101:
            WKK = extractRegion(file_path, 534, 668, 570, 680)
        else :
            WKK = None

        WKK = convert_comma_to_dot(WKK)
        data_list.append({
            'energySupName': energySupName,
            'energyContractName': energyContractName,
            'energyContractType': energyContractType,
            'DateKey': dateKey,
            'SingleMeterFixed': None,
            'DualMeterPeakFixed': None,
            'DualMeterDipFixed': None,
            'MeterExclNightFixed': None,
            'SingleMeterConsumptionMeterFactor': float(split(consumption_value)[0]),
            'SingleMeterConsumptionBalancingCost': float(split(consumption_value)[4]),
            'DualMeterPeakMeterFactor': float(split(consumption_value)[0]),
            'DualMeterPeakBalancingCost': float(split(consumption_value)[4]),
            'DualMeterDipMeterFactor': float(split(consumption_value)[0]),
            'DualMeterDipBalancingCost': float(split(consumption_value)[4]),
            'MeterExclNightMeterFactor': float(split(consumption_value)[0]),
            'MeterExclNightBalancingCost': float(split(consumption_value)[4]),
            'SingleMeterConsumptionInjectionMeterFactor': float(split(list_to_string(injection))[0]),
            'SingleMeterConsumptionInjectionBalancingCost': injection,
            'DualMeterPeakInjectionMeterFactor': float(split(list_to_string(injection))[0]),
            'DualMeterPeakInjectionBalancingCost': injection,
            'DualMeterDipInjectionMeterFactor': float(split(list_to_string(injection))[0]),
            'DualMeterDipInjectionBalancingCost': injection,
            'MeterExclNightInjectionMeterFactor': float(split(list_to_string(injection))[0]),
            'MeterExclNightInjectionBalancingCost': injection,
            'GreenElectricity': convert_to_float(convert_comma_to_dot(WKK)),
            'FixedFeeConsumption': round(convert_to_float(FixedFeeConsumption)/12,4),
            'WKK': WKK
        })

    df = pd.DataFrame(data_list)
    path = find_repo_root() / 'data' / 'tarifCards'
    os.makedirs(path, exist_ok=True)
    df.to_csv(path / 'Eneco.csv', index=False)

def Dats24():
    energySupName = "Dats24"
    energyContractName = "Dats24"
    energyContractType = "Variable"
    directory = find_repo_root() / 'data' / 'pdfs' / 'Dats24'
    data_list = []

    for file in os.listdir(directory):
        file_path = os.path.join(directory, file)
        dateKey = extractDateKey(file)
        [SingleMeterConsumption, DualMeterPeak, DualMeterDip, MeterExclNight] = [None, None, None, None]
        FixedFeeConsumption = None
        def split(inp):
            inp = remove_newlines(inp)
            return inp.replace(")", "").replace(",", ".").split()

        FixedFeeConsumption = extract_table_from_pdf(file_path, 0, 1)[2][20]
        SingleMeterConsumption = extract_table_from_pdf(file_path, 0, 2)[1][10]
        DualMeterPeak = extract_table_from_pdf(file_path, 0, 2)[2][10]
        DualMeterDip = extract_table_from_pdf(file_path, 0, 2)[3][10]
        MeterExclNight = extract_table_from_pdf(file_path, 0, 2)[4][10]
        injection = extract_table_from_pdf(file_path, 0, 2)[1][10]
        WKK = extract_table_from_pdf(file_path, 0, 1)[10][21]
        GSC = extract_table_from_pdf(file_path, 0, 1)[9][21]

        data_list.append({
            'energySupName': energySupName,
            'energyContractName': energyContractName,
            'energyContractType': energyContractType,
            'DateKey': dateKey,
            'SingleMeterFixed': None,
            'DualMeterPeakFixed': None,
            'DualMeterDipFixed': None,
            'MeterExclNightFixed': None,
            'SingleMeterConsumptionMeterFactor': float(split(SingleMeterConsumption)[2]),
            'SingleMeterConsumptionBalancingCost': float(split(SingleMeterConsumption)[4]),
            'DualMeterPeakMeterFactor': float(split(DualMeterPeak)[2]),
            'DualMeterPeakBalancingCost': float(split(DualMeterPeak)[4]),
            'DualMeterDipMeterFactor': float(split(DualMeterDip)[2]),
            'DualMeterDipBalancingCost': float(split(DualMeterDip)[4]),
            'MeterExclNightMeterFactor': float(split(MeterExclNight)[2]),
            'MeterExclNightBalancingCost': float(split(MeterExclNight)[4]),
            'SingleMeterConsumptionInjectionMeterFactor': float(split(injection)[2]),
            'SingleMeterConsumptionInjectionBalancingCost': float(split(injection)[4]),
            'DualMeterPeakInjectionMeterFactor': float(split(injection)[2]),
            'DualMeterPeakInjectionBalancingCost': float(split(injection)[4]),
            'DualMeterDipInjectionMeterFactor': float(split(injection)[2]),
            'DualMeterDipInjectionBalancingCost': float(split(injection)[4]),
            'MeterExclNightInjectionMeterFactor': float(split(injection)[2]),
            'MeterExclNightInjectionBalancingCost': float(split(injection)[4]),
            'GreenElectricity': convert_to_float(GSC),
            'FixedFeeConsumption': round(convert_to_float(FixedFeeConsumption)/12,4),
            'WKK': convert_to_float(WKK)
        })
    
    df = pd.DataFrame(data_list)
    path = find_repo_root() / 'data' / 'tarifCards'
    os.makedirs(path, exist_ok=True)
    df.to_csv(path / 'Dats24.csv', index=False) 

def Luminus():
    energySupName = "Luminus"
    energyContractName = "Luminus"
    energyContractType = "Dynamic"
    directory = find_repo_root() / 'data' / 'pdfs' / 'Luminus' 
    data_list = []

    for file in os.listdir(directory):
        file_path = os.path.join(directory, file)
        dateKey = extractDateKey(file_path)
        doc = fitz.open(file_path)
        text = doc[1].get_text()
        begin = doc[0].get_text()
        lines = text.split("\n")
        line = begin.split("\n")        
        def split(inp):
            inp = remove_newlines(inp)
            return inp.replace(")", "").replace(",", ".").split()

        FixedFeeConsumption = extract_table_from_pdf(file_path, 3, 1)[3][1]
                
        if dateKey >= 20250201:
            consumption = extractRegion(file_path, 88, 374, 172, 384, 1)
            injection = extractRegion(file_path, 90, 480, 168, 489, 1)
            injection_complete = ' '.join(injection.split()[:])
            SingleMeterConsumption = ' '.join(consumption.split()[:])
            SingleMeterConsumptionInjection = injection_complete[:-1]
        elif dateKey == 20250101:
            SingleMeterConsumption = extractRegion(file_path, 89, 404, 172, 411, 1)
            injection = extractRegion(file_path, 90, 508, 169, 517, 1)
            injection_complete = ' '.join(injection.split()[:])
            SingleMeterConsumption = ' '.join(consumption.split()[:])
            SingleMeterConsumptionInjection = injection_complete[:-1]
        else:
            consumption = lines[94]
            injection = lines[109]
            injection_complete = ' '.join(injection.split()[3:])
            SingleMeterConsumption = ' '.join(consumption.split()[3:])
            SingleMeterConsumptionInjection = injection_complete[:-1]
        if dateKey>=20250101:
            GE = convert_to_float(line[81])
            WKK = convert_to_float(line[82])
        else:
            GE = convert_to_float(line[74])
            WKK = convert_to_float(line[75])
        data_list.append({
            'energySupName': energySupName,
            'energyContractName': energyContractName,
            'energyContractType': energyContractType,
            'DateKey': dateKey,
            'SingleMeterFixed': None,
            'DualMeterPeakFixed': None,
            'DualMeterDipFixed': None,
            'MeterExclNightFixed': None,
            'SingleMeterConsumptionMeterFactor': float(split(SingleMeterConsumption)[0]),
            'SingleMeterConsumptionBalancingCost': float(split(SingleMeterConsumption)[5]),
            'DualMeterPeakMeterFactor': float(split(SingleMeterConsumption)[0]),
            'DualMeterPeakBalancingCost': float(split(SingleMeterConsumption)[5]),
            'DualMeterDipMeterFactor': float(split(SingleMeterConsumption)[0]),
            'DualMeterDipBalancingCost': float(split(SingleMeterConsumption)[5]),
            'MeterExclNightMeterFactor': float(split(SingleMeterConsumption)[0]),
            'MeterExclNightBalancingCost': float(split(SingleMeterConsumption)[5]),
            'SingleMeterConsumptionInjectionMeterFactor': float(split(SingleMeterConsumptionInjection)[0]),
            'SingleMeterConsumptionInjectionBalancingCost': float(split(SingleMeterConsumptionInjection)[5]),
            'DualMeterPeakInjectionMeterFactor': float(split(SingleMeterConsumptionInjection)[0]),
            'DualMeterPeakInjectionBalancingCost': float(split(SingleMeterConsumptionInjection)[5]),
            'DualMeterDipInjectionMeterFactor': float(split(SingleMeterConsumptionInjection)[0]),
            'DualMeterDipInjectionBalancingCost': float(split(SingleMeterConsumptionInjection)[5]),
            'MeterExclNightInjectionMeterFactor': float(split(SingleMeterConsumptionInjection)[0]),
            'MeterExclNightInjectionBalancingCost': float(split(SingleMeterConsumptionInjection)[5]),
            'GreenElectricity': GE,
            'FixedFeeConsumption': round(convert_to_float(FixedFeeConsumption)/12,4),
            'WKK': WKK
        })

    df = pd.DataFrame(data_list)
    path = find_repo_root() / 'data' / 'tarifCards'
    os.makedirs(path, exist_ok=True)
    df.to_csv(path / 'Luminus.csv', index=False)


def OctaEcoClear():
    energySupName = "OCTA+"
    energyContractName = "OctaEcoClear"
    energyContractType = "Variable"
    directory = find_repo_root() / 'data' / 'pdfs' / 'Octa+' / 'Octa+EcoClear'
    data_list = []

    for file in os.listdir(directory):
        file_path = os.path.join(directory, file)
        dateKey = extractDateKey(file)
        FixedFeeConsumption = None

        pdf = extract_words_from_pdf(file_path, 2)
        pdf = remove_newlines_with_space(pdf)

        def split(inp):
            inp = remove_newlines(inp)
            return inp.replace(")", "").replace(",", ".").split()

        pdfInLijnen = extract_lines_from_pdf_fitz(file_path, 1)
        for i, line in enumerate(pdfInLijnen):
            if line == "Gratis":  
                if i + 1 < len(pdfInLijnen):  
                    FixedFeeConsumption = pdfInLijnen[i + 1]
                    break  

        belpex_pattern = r"Belpex RLP \* -?\d+,\d+ [\+\-] -?\d+"
        matches = re.findall(belpex_pattern, pdf) 
        
        # Divide by 10 and round to 3 decimal places
        SingleMeterConsumptionMeterFactor = round(float(split(matches[0])[3]) / 10, 3)
        SingleMeterConsumptionBalancingCost = round(float(split(matches[0])[5]) / 10, 3)
        DualMeterPeakMeterFactor = round(float(split(matches[1])[3]) / 10, 3)
        DualMeterPeakBalancingCost = round(float(split(matches[1])[5]) / 10, 3)
        DualMeterDipMeterFactor = round(float(split(matches[2])[3]) / 10, 3)
        DualMeterDipBalancingCost = round(float(split(matches[2])[5]) / 10, 3)
        MeterExclNightMeterFactor = round(float(split(matches[3])[3]) / 10, 3)
        MeterExclNightBalancingCost = round(float(split(matches[3])[5]) / 10, 3)
        
        belpex_pattern_injection = r"Belpex (?:M )?\* \d+,\d+ [\+\–-] \d+,\d+(?!\s*€\/MWh)" 
        matches = re.findall(belpex_pattern_injection, pdf)
        if len(matches) == 4:
            matches = matches[1:]

        if len(matches) == 0:
            new_belpex_pattern_injection = r"Belpex (?:SPP )?\* \d+,\d+ [\+\–-] \d+,\d+(?!\s*€\/MWh)"
            matches = re.findall(new_belpex_pattern_injection, pdf)
            if len(matches) == 4:
                matches = matches[1:]

        if split(matches[0])[2] == "*":
            # Divide by 10 and round to 3 decimal places
            SingleMeterConsuptionInjectionMeterFactor = round(float(split(matches[0])[3]) / 10, 3)
            SingleMeterConsuptionInjectionBalancingCost = round(float(split(matches[0])[5]) / 10, 3)
            DualMeterPeakInjectionMeterFactor = round(float(split(matches[1])[3]) / 10, 3)
            DualMeterPeakInjectionBalancingCost = round(float(split(matches[1])[5]) / 10, 3)
            DualMeterDipInjectionMeterFactor = round(float(split(matches[2])[3]) / 10, 3)
            DualMeterDipInjectionBalancingCost = round(float(split(matches[2])[5]) / 10, 3)
        else:
            # Divide by 10 and round to 3 decimal places
            SingleMeterConsuptionInjectionMeterFactor = round(float(split(matches[0])[2]) / 10, 3)
            SingleMeterConsuptionInjectionBalancingCost = round(float(split(matches[0])[4]) / 10, 3)
            DualMeterPeakInjectionMeterFactor = round(float(split(matches[1])[2]) / 10, 3)
            DualMeterPeakInjectionBalancingCost = round(float(split(matches[1])[4]) / 10, 3)
            DualMeterDipInjectionMeterFactor = round(float(split(matches[2])[2]) / 10, 3)
            DualMeterDipInjectionBalancingCost = round(float(split(matches[2])[4]) / 10, 3)

        groeneStroomPattern = r"Kosten groene stroom\s+(\d+,\d+)"
        match = re.search(groeneStroomPattern, pdf) 
        GreenElectricity = match.group(1) if match else None

        kostenWKKPattern = r"Kosten WKK\s+(\d+,\d+)"
        if dateKey == 20230101:
            kostenWKKPattern = r"Kosten WKK\s*-\s*(\d+,\d+)"
        match = re.search(kostenWKKPattern, pdf)
        KostenWKK = match.group(1) if match else None

        data_list.append({
            'energySupName': energySupName,
            'energyContractName': energyContractName,
            'energyContractType': energyContractType,
            'DateKey': dateKey,
            'SingleMeterFixed': None,
            'DualMeterPeakFixed': None,
            'DualMeterDipFixed': None,
            'MeterExclNightFixed': None,
            'SingleMeterConsumptionMeterFactor': SingleMeterConsumptionMeterFactor,
            'SingleMeterConsumptionBalancingCost': SingleMeterConsumptionBalancingCost,
            'DualMeterPeakMeterFactor': DualMeterPeakMeterFactor,
            'DualMeterPeakBalancingCost': DualMeterPeakBalancingCost,
            'DualMeterDipMeterFactor': DualMeterDipMeterFactor,
            'DualMeterDipBalancingCost': DualMeterDipBalancingCost,
            'MeterExclNightMeterFactor': MeterExclNightMeterFactor,
            'MeterExclNightBalancingCost': MeterExclNightBalancingCost,
            'SingleMeterConsuptionInjectionMeterFactor': SingleMeterConsuptionInjectionMeterFactor,
            'SingleMeterConsuptionInjectionBalancingCost': SingleMeterConsuptionInjectionBalancingCost,
            'DualMeterPeakInjectionMeterFactor': DualMeterPeakInjectionMeterFactor,
            'DualMeterPeakInjectionBalancingCost': DualMeterPeakInjectionBalancingCost,
            'DualMeterDipInjectionMeterFactor': DualMeterDipInjectionMeterFactor,
            'DualMeterDipInjectionBalancingCost': DualMeterDipInjectionBalancingCost,
            'MeterExclNightInjection': None,
            'GreenElectricity': round(convert_to_float(GreenElectricity),4),
            'FixedFeeConsumption': round(convert_to_float(FixedFeeConsumption) / 12,4),
            'WKK': convert_to_float(KostenWKK)
        })

    df = pd.DataFrame(data_list) 
    path = find_repo_root() / 'data' / 'tarifCards'
    os.makedirs(path, exist_ok=True)
    df.to_csv(path / 'Octa+EcoClear.csv', index=False)



def OctaFixed():
    energySupName = "OCTA+"
    energyContractName = "OctaFixed"
    energyContractType = "Fixed"
    directory = find_repo_root() / 'data' / 'pdfs' / 'Octa+' / 'Octa+Fixed'
    data_list = []

    for file in os.listdir(directory):
        file_path = os.path.join(directory, file)
        dateKey = extractDateKey(file)
        [SingleMeterConsuption, DualMeterPeak, DualMeterDip, MeterExclNight] = [None, None, None, None]
        [SingleMeterConsuptionInjection, DualMeterPeakInjection, DualMeterDipInjection, MeterExclNightInjection] = [None, None, None, None]
        FixedFeeConsumption = None

        pdf = extract_words_from_pdf(file_path, 2)
        pdf = remove_newlines_with_space(pdf)

        pdfInLijnen = extract_lines_from_pdf_fitz(file_path, 1)
        
        for i, line in enumerate(pdfInLijnen):
            if line == "Gratis":  
                FixedFeeConsumption = pdfInLijnen[i + 1]
            
            if line == "5-sterren dienstverlening":
                SingleMeterConsuptionInjection = pdfInLijnen[i + 1]
                DualMeterPeakInjection = pdfInLijnen[i + 2]
                DualMeterDipInjection = pdfInLijnen[i + 3]

            if line == "Forfait zonnepanelen":
                SingleMeterConsuption = pdfInLijnen[i +2]
                DualMeterPeak = pdfInLijnen[i + 3]
                
            if line == "1 jaar gegarandeerd":
                DualMeterDip = pdfInLijnen[i + 1]
                MeterExclNight = pdfInLijnen[i + 2]

            if DualMeterDip == "Betaling":
                for i, line in enumerate(pdfInLijnen):
                    if line == "Geschatte prijzen":
                        DualMeterDip = pdfInLijnen[i + 1]
                        MeterExclNight = pdfInLijnen[i + 2]
                        break

        kostenWKKPattern = r"Kosten WKK\s+(\d+,\d+)"
        if dateKey == 20230101:
            kostenWKKPattern = r"Kosten WKK\s*-\s*(\d+,\d+)"
        match = re.search(kostenWKKPattern, pdf)
        KostenWKK = match.group(1) if match else None
        
                
        data_list.append({
            'energySupName': energySupName,
            'energyContractName': energyContractName,
            'energyContractType': energyContractType,
            'DateKey': dateKey,
            'SingleMeterFixed': convert_to_float(SingleMeterConsuption),
            'DualMeterPeakFixed': convert_to_float(DualMeterPeak),
            'DualMeterDipFixed': convert_to_float(DualMeterDip),
            'MeterExclNightFixed': convert_to_float(MeterExclNight),
            'SingleMeterConsumptionMeterFactor': None,
            'SingleMeterConsumptionBalancingCost': None,
            'DualMeterPeakMeterFactor': None,
            'DualMeterPeakBalancingCost': None,
            'DualMeterDipMeterFactor': None,
            'DualMeterDipBalancingCost': None,
            'MeterExclNightMeterFactor': None,
            'MeterExclNightBalancingCost': None,
            'SingleMeterConsuptionInjectionMeterFactor': None,
            'SingleMeterConsuptionInjectionBalancingCost': None,
            'DualMeterPeakInjectionMeterFactor': None,
            'DualMeterPeakInjectionBalancingCost': None,
            'DualMeterDipInjectionMeterFactor': None,
            'DualMeterDipInjectionBalancingCost': None,
            'MeterExclNightInjection': None,
            'GreenElectricity': None,
            'FixedFeeConsumption': round(convert_to_float(FixedFeeConsumption)/12, 4),
            'WKK': convert_to_float(KostenWKK)
        })

    df = pd.DataFrame(data_list)
    path = find_repo_root() / 'data' / 'tarifCards'
    os.makedirs(path, exist_ok=True)
    df.to_csv(path / 'Octa+Fixed.csv', index=False)

def OctaSmartVar():
    energySupName = "OCTA+"
    energyContractName = "OctaSmartVar"
    energyContractType = "Variable"
    directory = find_repo_root() / 'data' / 'pdfs' / 'Octa+' / 'Octa+SmartVariabel'
    data_list = []

    for file in os.listdir(directory):
        file_path = os.path.join(directory, file)
        dateKey = extractDateKey(file)
        FixedFeeConsumption = None
        GreenElectricity = None
        KostenWKK = None

        pdf = extract_words_from_pdf(file_path, 2)
        pdf = remove_newlines_with_space(pdf)

        # Definieer split functie binnen de scope
        def split(inp):
            inp = remove_newlines(inp)
            return inp.replace(")", "").replace(",", ".").split()

        pdfInLijnen = extract_lines_from_pdf_fitz(file_path, 1)
        for i, line in enumerate(pdfInLijnen):
            if line == "Gratis":  
                if i + 1 < len(pdfInLijnen):  
                    FixedFeeConsumption = pdfInLijnen[i + 1]
                    break  

        belpex_pattern = r"Belpex RLP \* -?\d+,\d+ [\+\-] -?\d+"
        matches = re.findall(belpex_pattern, pdf) 
        
        # Extractie van MeterFactor en BalancingCost met split, delen door 10 en afronden op 3 decimalen
        SingleMeterConsumptionMeterFactor = round(float(split(matches[0])[3]) / 10, 3)
        SingleMeterConsumptionBalancingCost = round(float(split(matches[0])[5]) / 10, 3)
        DualMeterPeakMeterFactor = round(float(split(matches[1])[3]) / 10, 3)
        DualMeterPeakBalancingCost = round(float(split(matches[1])[5]) / 10, 3)
        DualMeterDipMeterFactor = round(float(split(matches[2])[3]) / 10, 3)
        DualMeterDipBalancingCost = round(float(split(matches[2])[5]) / 10, 3)
        MeterExclNightMeterFactor = round(float(split(matches[3])[3]) / 10, 3)
        MeterExclNightBalancingCost = round(float(split(matches[3])[5]) / 10, 3)
        
        belpex_pattern_injection = r"Belpex (?:M )?\* \d+,\d+ [\+\–-] \d+,\d+(?!\s*€\/MWh)" 
        matches = re.findall(belpex_pattern_injection, pdf)
        if len(matches) == 4:
            matches = matches[1:]

        if len(matches) == 0:
            new_belpex_pattern_injection = r"Belpex (?:SPP )?\* \d+,\d+ [\+\–-] \d+,\d+(?!\s*€\/MWh)"
            matches = re.findall(new_belpex_pattern_injection, pdf)
            if len(matches) == 4:
                matches = matches[1:]

        # Controleer op aanwezigheid van "*" en pas index aan, delen door 10 en afronden op 3 decimalen
        if split(matches[0])[2] == "*":
            SingleMeterConsuptionInjectionMeterFactor = round(float(split(matches[0])[3]) / 10, 3)
            SingleMeterConsuptionInjectionBalancingCost = round(float(split(matches[0])[5]) / 10, 3)
            DualMeterPeakInjectionMeterFactor = round(float(split(matches[1])[3]) / 10, 3)
            DualMeterPeakInjectionBalancingCost = round(float(split(matches[1])[5]) / 10, 3)
            DualMeterDipInjectionMeterFactor = round(float(split(matches[2])[3]) / 10, 3)
            DualMeterDipInjectionBalancingCost = round(float(split(matches[2])[5]) / 10, 3)
        else:
            SingleMeterConsuptionInjectionMeterFactor = round(float(split(matches[0])[2]) / 10, 3)
            SingleMeterConsuptionInjectionBalancingCost = round(float(split(matches[0])[4]) / 10, 3)
            DualMeterPeakInjectionMeterFactor = round(float(split(matches[1])[2]) / 10, 3)
            DualMeterPeakInjectionBalancingCost = round(float(split(matches[1])[4]) / 10, 3)
            DualMeterDipInjectionMeterFactor = round(float(split(matches[2])[2]) / 10, 3)
            DualMeterDipInjectionBalancingCost = round(float(split(matches[2])[4]) / 10, 3)

        groeneStroomPattern = r"Kosten groene stroom\s+(\d+,\d+)"
        match = re.search(groeneStroomPattern, pdf) 
        GreenElectricity = match.group(1) if match else None

        kostenWKKPattern = r"Kosten WKK\s+(\d+,\d+)"
        if dateKey == 20230101:
            kostenWKKPattern = r"Kosten WKK\s*-\s*(\d+,\d+)"
        match = re.search(kostenWKKPattern, pdf)
        KostenWKK = match.group(1) if match else None
        
        data_list.append({
            'energySupName': energySupName,
            'energyContractName': energyContractName,
            'energyContractType': energyContractType,
            'DateKey': dateKey,
            'SingleMeterFixed': None,
            'DualMeterPeakFixed': None,
            'DualMeterDipFixed': None,
            'MeterExclNightFixed': None,
            'SingleMeterConsumptionMeterFactor': SingleMeterConsumptionMeterFactor,
            'SingleMeterConsumptionBalancingCost': SingleMeterConsumptionBalancingCost,
            'DualMeterPeakMeterFactor': DualMeterPeakMeterFactor,
            'DualMeterPeakBalancingCost': DualMeterPeakBalancingCost,
            'DualMeterDipMeterFactor': DualMeterDipMeterFactor,
            'DualMeterDipBalancingCost': DualMeterDipBalancingCost,
            'MeterExclNightMeterFactor': MeterExclNightMeterFactor,
            'MeterExclNightBalancingCost': MeterExclNightBalancingCost,
            'SingleMeterConsuptionInjectionMeterFactor': SingleMeterConsuptionInjectionMeterFactor,
            'SingleMeterConsuptionInjectionBalancingCost': SingleMeterConsuptionInjectionBalancingCost,
            'DualMeterPeakInjectionMeterFactor': DualMeterPeakInjectionMeterFactor,
            'DualMeterPeakInjectionBalancingCost': DualMeterPeakInjectionBalancingCost,
            'DualMeterDipInjectionMeterFactor': DualMeterDipInjectionMeterFactor,
            'DualMeterDipInjectionBalancingCost': DualMeterDipInjectionBalancingCost,
            'MeterExclNightInjection': None,
            'GreenElectricity': round(convert_to_float(GreenElectricity),4),
            'FixedFeeConsumption': round(convert_to_float(FixedFeeConsumption) / 12,4),
            'WKK': convert_to_float(KostenWKK)
        })

    df = pd.DataFrame(data_list)
    path = find_repo_root() / 'data' / 'tarifCards'
    os.makedirs(path, exist_ok=True)
    df.to_csv(path / 'Octa+SmartVar.csv', index=False)
                        
if __name__ == "__main__":
    print("1")
    TotalEnergiesPixie()
    print("2")
    TotalEnergiesPixelNextFixed()
    print("3")
    TotalEnergiesPixel()
    print("4")
    TotalEnergiesPixelEdrive()
    print("5")
    OctaPlusDynamic()
    print("6")
    Eneco()
    print("7")
    Dats24()
    print("8")
    Luminus()
    print("9")
    OctaFixed()
    print("10")
    OctaEcoClear()
    print("11")
    OctaSmartVar()
