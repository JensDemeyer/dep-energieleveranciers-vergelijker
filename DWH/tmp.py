from datetime import datetime, timedelta
import requests
import csv
from pathlib import Path

def find_repo_root():
    current_dir = Path(__file__).resolve()
    while current_dir != current_dir.parent:
        if (current_dir / '.git').exists():  # Check if .git exists in this directory
            return current_dir
        current_dir = current_dir.parent
    return None

def generate_date_range(start_date, end_date):
    start = datetime.strptime(start_date, "%Y-%m-%d")
    end = datetime.strptime(end_date, "%Y-%m-%d")
    delta = timedelta(days=1)
    while start <= end:
        yield start.strftime("%Y-%m-%d")
        start += delta

def getWeatherDataForDate(date):
    url = f"https://opendata.meteo.be/service/ows?service=WFS&version=2.0.0&request=GetFeature&typenames=aws:aws_1day&outputformat=application/json&CQL_FILTER=((BBOX(the_geom,3.122,49.620,6.073,51.348,%27EPSG:4326%27))%20AND%20(timestamp%20between%20%27{date}+00:00:00%27%20AND%20%27{date}+23:59:59%27))"
    return requests.get(url).json()

def getFieldsFromData(date):
    data = getWeatherDataForDate(date)
    targetProperties = [
        "code", "timestamp", "precip_quantity", "temp_avg", "temp_max", "temp_min", 
        "temp_grass_pt100_avg", "temp_soil_avg", "temp_soil_avg_5cm", "temp_soil_avg_10cm", 
        "temp_soil_avg_20cm", "temp_soil_avg_50cm", "wind_speed_10m", "wind_speed_avg_30m", 
        "wind_gusts_speed", "humidity_rel_shelter_avg", "pressure", "sun_duration", 
        "short_wave_from_sky_avg", "sun_int_avg", "qc_flags"
    ]
    extracted_data = []
    
    for feature in data.get("features", []):
        properties = feature.get("properties", {})
        geometry = feature.get("geometry", {})
        extracted_data.append({
            "FID": feature.get("id", {}),
            "the_geom": f"POINT ({geometry.get('coordinates', [None, None])[0]}, {geometry.get('coordinates', [None, None])[1]})",
            **{field: properties.get(field, None) for field in targetProperties}
        })
    return extracted_data

def addToCsv():
    path = find_repo_root() / "data" / "automatedCsv" / "aws_1dayAuto.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    
    start_date = "2025-02-01"
    end_date = "2025-03-10"
    
    with path.open(mode="a", newline="") as csvfile:
        writer = None
        for date in generate_date_range(start_date, end_date):
            data = getFieldsFromData(date)
            if not data:
                continue
            
            if writer is None:
                fieldnames = data[0].keys()
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                if csvfile.tell() == 0:
                    writer.writeheader()
            
            writer.writerows(data)

if __name__ == "__main__":
    addToCsv()