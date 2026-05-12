import pandas as pd
import numpy as np
from pandas.tseries.offsets import MonthEnd, QuarterEnd
from pathlib import Path
import os
import re

def find_repo_root():
    current_dir = Path(__file__).resolve()
    while current_dir != current_dir.parent:
        if (current_dir / '.git').exists():  # Check if .git exists in this directory
            return current_dir
        current_dir = current_dir.parent

def create_dim_date(start_date='2010-01-01', end_date='2026-01-01'):
    df_date = pd.DataFrame({"Date": pd.date_range(start=start_date, end=end_date, freq='D')})

    def get_end_of_month(pd_date):
        return pd_date if pd_date.is_month_end else pd_date + MonthEnd(1)

    def get_end_of_quarter(pd_date):
        return pd_date if pd_date.is_quarter_end else pd_date + QuarterEnd(1)
    
    df_date["DateKey"] = df_date["Date"].dt.strftime("%Y%m%d").astype(int)
    df_date["Day"] = df_date["Date"].dt.day_name()
    df_date["Week"] = df_date["Date"].dt.isocalendar().week
    df_date["Month"] = df_date["Date"].dt.month
    df_date["Quarter"] = df_date["Date"].dt.quarter
    df_date["Year"] = df_date["Date"].dt.year
    df_date["Fiscal_Year"] = df_date["Date"].dt.to_period("Y-JUN").dt.year
    df_date["EndOfMonth"] = df_date["Date"].apply(get_end_of_month)
    df_date["EOM_YN"] = df_date["Date"].dt.is_month_end
    df_date["EndOfQuarter"] = df_date["Date"].apply(get_end_of_quarter)
    df_date["EOQ_YN"] = df_date["Date"].dt.is_quarter_end

    df_date = df_date.reindex(columns=["DateKey", "Day", "Week", "Month", "Quarter",
                     "Year", "Fiscal_Year", "EndOfMonth", "EOM_YN", "EndOfQuarter", "EOQ_YN"])
    return df_date

def create_dim_time():
    """
    Creates a Time Dimension DataFrame with columns:
    TimeKey, Hour, Minutes, Seconds, FullTime, TimeAM_PM
    """
    
    # Generate time values for a full 24-hour period
    time_range = pd.date_range("00:00:00", "23:59:59", freq="Min").time
    
    # Create DataFrame
    df_time = pd.DataFrame({
        "TimeKey": [int(t.strftime("%H%M%S")) for t in time_range],
        "FullTime": [t.strftime("%H:%M:%S") for t in time_range],
        "Hour": [t.hour for t in time_range],
        "Minutes": [t.minute for t in time_range],
        "Seconds": [t.second for t in time_range],
        "AM_PM": [t.strftime("%p") for t in time_range],
        "Hour12": [0 if t.hour == 0 else t.hour % 12 for t in time_range]  # Correct hour12 for midnight
    })

    
    return df_time

def create_dim_weather_stations():

    repoRoot = find_repo_root()
    csvPath = repoRoot / 'data' / 'input' / 'aws_station.csv'
    df_weatherStations = pd.read_csv(csvPath, engine="pyarrow")

    def extract_coordinates(geom):
        # funny chatgpt regex magic to get the longitude and latitude
        match = re.match(r'POINT\s?\(\s?([-+]?[0-9]*\.?[0-9]+)\s+([-+]?[0-9]*\.?[0-9]+)\s?\)', geom)
        if match:
            longitude = float(match.group(1))
            latitude = float(match.group(2))
            return round(longitude, 3), round(latitude, 3)
        else:
            return None, None
        
    df_weatherStations[['longitude', 'latitude']] = df_weatherStations['the_geom'].apply(lambda x: pd.Series(extract_coordinates(x)))

    # Create the WeatherStationKey starting at 1
    df_weatherStations['WeatherStationKey'] = range(1, len(df_weatherStations) + 1)

    # Rename the necessary columns
    df_weatherStations.rename(columns={
        'code': 'WeatherStationID',  # Rename 'code' to 'WeatherStationID'
        'name': 'Name',  # Rename 'name' to 'Name'
        'the_geom': 'Point',  # Rename 'the_geom' to 'Point'
        'altitude': 'Altitude'  # Keep 'altitude' as 'Altitude'
    }, inplace=True)

    df_weatherStations = df_weatherStations.reindex(columns=['WeatherStationKey', 'WeatherStationID', 'Name', 'Point', 'longitude', 'latitude', 'Altitude'])

    return df_weatherStations

def create_fact_weather(path="data/input/aws_1day.csv"):
    repoRoot = find_repo_root()
    csvPath = repoRoot / path
    df_meteo = pd.read_csv(csvPath, sep=',', engine="pyarrow")
    df_meteo = df_meteo.drop(['FID', 'the_geom', 'qc_flags'], axis=1)

    df_stations = create_dim_weather_stations()
    
    df_meteo = df_meteo.merge(df_stations, how='inner', left_on="code", right_on="WeatherStationID")
    df_meteo = df_meteo.drop(['Name', 'Point', 'latitude', 'longitude', 'Altitude', 'WeatherStationID'], axis=1)
    df_meteo['timestamp'] = df_meteo['timestamp'].astype(str)
    df_meteo['DateKey'] = (df_meteo['timestamp'].str[0:4] + df_meteo['timestamp'].str[5:7] + df_meteo['timestamp'].str[8:10]).astype(str).astype(int)
    df_meteo['Time'] = 000000
    df_time = create_dim_time()
    df_meteo = df_meteo.merge(df_time, how='inner', left_on="Time", right_on='TimeKey')


    df_meteo = df_meteo.drop(['timestamp', 'Time', 'Hour', 'Minutes', 'AM_PM',], axis=1)
    df_meteo = df_meteo.rename(columns={
    "precip_quantity": "PrecipQuantity",
    "temp_avg": "TempAvg",
    "temp_max": "TempMax",
    "temp_min": "TempMin",
    "temp_grass_pt100_avg": "TempGrassPt100Avg",
    "temp_soil_avg": "TempSoilAvg",
    "temp_soil_avg_5cm": "TempSoilAvg5cm",
    "temp_soil_avg_10cm": "TempSoilAvg10cm",
    "temp_soil_avg_20cm": "TempSoilAvg20cm",
    "temp_soil_avg_50cm": "TempSoilAvg50cm",
    "wind_speed_10m" : "WindSpeed10m",
    "wind_speed_avg_30m": "WindSpeedAvg30m",
    "wind_gusts_speed": "WindGustsSpeed", 
    "humidity_rel_shelter_avg": "HumidityRelShelterAvg",
    "short_wave_from_sky_avg": "ShortWaveFromSkyAvg",
    "pressure" : "Pressure",
    "sun_duration" : "SunDuration",
    "sun_int_avg": "SunIntAvg"})

    df_meteo_reorder = df_meteo.reindex(columns=[
    'DateKey', 'TimeKey', 'WeatherStationKey', 'PrecipQuantity', 'TempAvg',
    'TempMax', 'TempMin', 'TempGrassPt100Avg', 'TempSoilAvg', 'TempSoilAvg5cm',
    'TempSoilAvg10cm', 'TempSoilAvg20cm', 'TempSoilAvg50cm', 'WindSpeed10m', 'WindSpeedAvg30m',
    'WindGustsSpeed', 'HumidityRelShelterAvg', 'Pressure', 'SunDuration',
    'ShortWaveFromSkyAvg', 'SunIntAvg'
    ])

    df_meteo_reorder.replace([np.nan], [None], inplace=True)
    columns_to_convert = ['PrecipQuantity', 'TempAvg', 'TempMax', 'TempMin',
                      'TempGrassPt100Avg', 'TempSoilAvg', 'TempSoilAvg5cm', 
                      'TempSoilAvg10cm', 'TempSoilAvg20cm', 'TempSoilAvg50cm', 
                      'WindSpeed10m', 'WindSpeedAvg30m', 'WindGustsSpeed', 
                      'HumidityRelShelterAvg', 'Pressure', 'SunDuration',
                      'ShortWaveFromSkyAvg', 'SunIntAvg']
                      

    # Convert the selected columns to float
    df_meteo_reorder[columns_to_convert] = df_meteo_reorder[columns_to_convert].apply(pd.to_numeric, errors='coerce')
    return df_meteo_reorder
def create_fact_belpex():
    repoRoot = find_repo_root()
    csvPath1 = repoRoot / 'data' / 'input' / 'BelpexFilter.csv'
    df_belpex = pd.read_csv(csvPath1, sep=';', engine="pyarrow")

    csvPath2 = repoRoot / 'data' / 'input' / 'belpex_RLP_MPrice.csv'
    df_belpex_rlp_mprice = pd.read_csv(csvPath2, sep=',', engine="pyarrow")

    df_belpex['datetime'] = pd.to_datetime(df_belpex['Date'], format='%d/%m/%Y %H:%M:%S')

    df_belpex['DateKey'] = df_belpex['datetime'].dt.strftime('%Y%m%d').astype(int)
    df_belpex['TimeKey'] = df_belpex['datetime'].dt.strftime('%H%M%S').astype(int)

    df_belpex = df_belpex.rename(columns={'Euro': 'BelpexPrice'})

    # Clean BelpexPrice (remove euro sign and convert to float)
    df_belpex['BelpexPrice'] = (
        df_belpex['BelpexPrice']
        .str.replace('€', '', regex=False)  # Remove euro sign
        .str.replace(',', '.', regex=False) # Replace comma with dot
        .astype(float)                      # Convert to float
    )

    df_belpex = df_belpex.drop(['Date', 'datetime'], axis=1)


    # Extract YearMonth from DateKey (the first 6 digits)
    df_belpex['YearMonth'] = df_belpex['DateKey'].astype(str).str[:6]  # This gives 'YYYYMM'

    # Ensure DateKey is in the correct format for merge
    df_belpex_rlp_mprice['YearMonth'] = df_belpex_rlp_mprice['DateKey'].astype(str).str[:6]

    # Merge the monthly prices (the average price) into df_belpex based on YearMonth
    df_belpex = df_belpex.merge(
        df_belpex_rlp_mprice[['YearMonth', 'belpex_RLP_Mprice']],  # Use YearMonth for merging
        how='left', 
        on='YearMonth',  # Merge on YearMonth
    )

    # Ensure the belpex_RLP_Mprice is filled for all rows within the same month
    df_belpex['belpex_RLP_Mprice'] = df_belpex.groupby('YearMonth')['belpex_RLP_Mprice'].transform('ffill')

    # Drop unnecessary columns and rename correctly
    df_belpex = df_belpex.drop(columns=['YearMonth'])  # Drop the YearMonth column after merge
    
    df_belpex.replace([np.nan], [None], inplace=True)

    df_belpex = df_belpex.reindex(columns=['DateKey', 'TimeKey', 'BelpexPrice', 'belpex_RLP_Mprice'])
    # Return the final dataframe
    return df_belpex

def create_fact_Contribution():
    repoRoot = find_repo_root()
    csvPath = repoRoot / 'data' / 'input' / 'Bijdragen.csv'
    df_Contribution = pd.read_csv(csvPath, sep=',', engine="pyarrow")

    def toDateKey(Coll):
        return Coll.astype(str).str.split('/').apply(lambda x: int(''.join(x[::-1])))

    df_Contribution['Van'] = toDateKey(df_Contribution['Van'])
    df_Contribution['Tot'] = toDateKey(df_Contribution['Tot'])
        
    df_Contribution = df_Contribution.rename(columns={
        'Energiebijdrage': 'EnergieContribution',
        'Van': 'StartDate',
        'Tot': 'EndDate', 
        'Federale_bijdrage_0_3000': 'FederalContr0_3000',
        'Federale_bijdrage_3000_20000': 'FederalContr3000_20000',
        'Federale_bijdrage_20000_50000': 'FederalContr20000_50000',
        'Federale_bijdrage_50000_100000': 'FederalContr50000_100000',
        'Bijdrage_energiefonds_residentiële_gebruiker': 'ContrEnergyFundResUser',
        'Bijdrage_energiefonds_niet_residentiële_gebruiker': 'ContrEnergyFundNtResUser'
    })

    return df_Contribution

    
def create_fact_transport():
    repoRoot = find_repo_root()
    csvPath = repoRoot / 'data' / 'input' / 'Transport en distributiekosten.csv'
    df_transport = pd.read_csv(csvPath, sep=',')

    def toDateKey(Coll):
        return Coll.astype(str).str.split('/').apply(lambda x: int(''.join(x[::-1])))

    df_transport['Van'] = toDateKey(df_transport['Van'])
    df_transport['Tot'] = toDateKey(df_transport['Tot'])


    df_transport = df_transport.rename(columns={
        'Intercommunale': 'GridOperatorName',
        'Van': 'StartDate',
        'Tot': 'EndDate',
        'Capaciteitstarief_Digitale_meter': 'CapacityTariffDM',
        'Afnametarief_Digitale_meter_Normaal': 'Consumption_TariffDM_Normal',
        'Afnametarief_Digitale_meter_Exclusief_nacht': 'Consumption_TariffDM_ExclNight',
        'Capaciteitstarief_Klassieke_meter': 'Capacity_TariffKM',
        'Afnametarief_Klassieke_meter_Normaal': 'Consumption_TariffKM_Normal',
        'Afnametarief_Klassieke_meter_Exclusief_nacht': 'Consumption_TariffKM_ExclNight',
        'Prosumententarief': 'ProsumerTariff',
        'Tarief_databeheer_Jaar_en_maandgelezen_meters': 'TariffDataManageYearAndMonthMeters',
        'Tarief_databeheer_Kwartiergelezen_meters': 'TariffDataManagementQuartersMeters'
    })

    df_transport = df_transport.reindex(columns=['StartDate', 'EndDate', 'GridOperatorName', 'CapacityTariffDM', 'Consumption_TariffDM_Normal',
                                                       'Consumption_TariffDM_ExclNight', 'Capacity_TariffKM', 'Consumption_TariffKM_Normal', 'Consumption_TariffKM_ExclNight',
                                                       'ProsumerTariff', 'TariffDataManageYearAndMonthMeters', 'TariffDataManagementQuartersMeters'])

    return df_transport

def create_dim_user():
    repoRoot = find_repo_root()
    csvPath = repoRoot / 'data' / 'input' / 'P6269_1_50_DMK_Sample_Elek.csv'

    # Define the columns to read
    usecols = ['EAN_ID', 'Warmtepomp_Indicator', 'Elektrisch_Voertuig_Indicator', 'PV-Installatie_Indicator', 'Contract_Categorie']

    # Read the CSV with the correct separator
    df_user = pd.read_csv(csvPath, sep=";", usecols=usecols, engine="pyarrow")

    df_user = df_user.drop_duplicates(subset=['EAN_ID'])

    # Rename columns
    df_user = df_user.rename(columns={
        'EAN_ID': 'EANKey',
        'Warmtepomp_Indicator': 'HeatPumpIndicator',
        'Elektrisch_Voertuig_Indicator': 'ElectricVehicleIndicator',
        'PV-Installatie_Indicator': 'PVInstallationIndicator',
        'Contract_Categorie': 'ContractCategory'
    })

    return df_user

def create_fact_consumption():
    repoRoot = find_repo_root()
    csvPath = repoRoot / 'data' / 'input' / 'P6269_1_50_DMK_Sample_Elek.csv'

    dtype_dict = {
        'EAN_ID': 'int32',
        'Datum': 'str',
        'Datum_Startuur': 'str',
        'Volume_Afname_kWh': 'float64',  # Use float64 to prevent loss of precision
        'Volume_Injectie_kWh': 'float64'
    }

    usecols = ['EAN_ID', 'Datum', 'Datum_Startuur', 'Volume_Afname_kWh', 'Volume_Injectie_kWh']
    df_consumption = pd.read_csv(csvPath, sep=";", engine="pyarrow", dtype=dtype_dict, usecols=usecols)

    df_consumption = df_consumption.rename(columns={
        'EAN_ID': 'EANKey',
        'Datum': 'DateKey',
        'Datum_Startuur': 'TimeKey',
        'Volume_Afname_kWh': 'Volume_Consumption_kWh',
        'Volume_Injectie_kWh': 'Volume_Injection_kWh'
    })

    # Convert TimeKey first, then extract DateKey
    df_consumption['TimeKey'] = df_consumption['TimeKey'].str[11:19].str.replace(':', '')

    # Extract DateKey
    df_consumption['DateKey'] = df_consumption['DateKey'].str.replace('-', '')

    # Round and format float values to exactly 8 decimal places
    df_consumption['Volume_Consumption_kWh'] = df_consumption['Volume_Consumption_kWh'].apply(lambda x: format(x, ".8f"))
    df_consumption['Volume_Injection_kWh'] = df_consumption['Volume_Injection_kWh'].apply(lambda x: format(x, ".8f"))

    # Vectorized operation for IsDay column (True for hours between 6 and 21, False otherwise)
    df_consumption['IsDay'] = df_consumption['TimeKey'].str.slice(0, 2).astype(int).between(6, 21).astype(int)

    # Reorganize columns
    df_consumption = df_consumption[['EANKey', 'DateKey', 'TimeKey', 
                                     'Volume_Consumption_kWh', 'Volume_Injection_kWh', 'IsDay']]

    return df_consumption

def create_dim_supliers():
    directory = find_repo_root() / 'data' / 'tarifCards'
    files = os.listdir(directory)
    # Load the first file to establish column order
    df = pd.read_csv(os.path.join(directory, files[0]), usecols=['energySupName'])
    column_order = df.columns.tolist()

    for file in files[1:]:  # Start from the second file
        file_path = os.path.join(directory, file)

        new_df = pd.read_csv(file_path, usecols=['energySupName'])
        new_df = new_df.reindex(columns=column_order)

        # Append new data
        df = pd.concat([df, new_df], ignore_index=True)
    
    df = df.drop_duplicates().reset_index(drop=True)
    df.insert(0, 'SupplierKey', range(1, len(df) + 1))
    df = df.rename(columns={
        "energySupName": "SuplierName"
    })

    return df

def create_dim_contracts():
    directory = find_repo_root() / 'data' / 'tarifCards'
    files = os.listdir(directory)
    # Load the first file to establish column order
    df = pd.read_csv(os.path.join(directory, files[0]), usecols=['energyContractName', 'energyContractType'])
    column_order = df.columns.tolist()

    for file in files[1:]:  # Start from the second file
        file_path = os.path.join(directory, file)

        new_df = pd.read_csv(file_path, usecols=['energyContractName', 'energyContractType'])
        new_df = new_df.reindex(columns=column_order)

        # Append new data
        df = pd.concat([df, new_df], ignore_index=True)
    
    df = df.drop_duplicates().reset_index(drop=True)
    df.insert(0, 'ContractKey', range(1, len(df) + 1))
    df = df.rename(columns={
        "energyContractType": "ContractType",
        "energyContractName": "ContractName"
    })

    return df

def create_fact_energy():
    directory = find_repo_root() / 'data' / 'tarifCards'
    files = os.listdir(directory)
    # Load the first file to establish column order
    df = pd.read_csv(os.path.join(directory, files[0]), dtype={"DateKey": "Int64"})
    column_order = df.columns.tolist()
    namesDf = create_dim_supliers()
    contractsDf = create_dim_contracts()

    for file in files[1:]:  # Start from the second file
        file_path = os.path.join(directory, file)

        new_df = pd.read_csv(file_path, dtype={"DateKey": "Int64"})
        new_df = new_df.reindex(columns=column_order, fill_value=None)

        # Append new data
        df = pd.concat([df, new_df], ignore_index=True)

    df = df.merge(namesDf, how='inner', left_on="energySupName", right_on="SuplierName")
    df = df.merge(contractsDf, how='inner', left_on=["energyContractName", "energyContractType"], right_on=["ContractName", "ContractType"])
    df["energySupName"] = df["SupplierKey"]
    df["energyContractName"] = df["ContractKey"]
    df = df.drop(columns=["SupplierKey", "SuplierName", "ContractKey", "ContractName", "ContractType", "energyContractType"])
    df = df.rename(columns={
        "energySupName": "energySupKey",
        "energyContractName": "energyContractKey"
    })
    return df