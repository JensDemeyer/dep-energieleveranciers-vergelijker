from dotenv import load_dotenv
import subprocess
import createTabels
from ConnectDatabase import create_ssh_tunnel, connect_db, close_ssh_tunnel
import os


load_dotenv()
DBPASS = str(os.getenv('DB_PASSWORD'))

# Create the dim tabels with pandas DataFrame
print("cooking table Dataframes 🍳")
# dimDateDf = createTabels.create_dim_date()
# dimTimeDf = createTabels.create_dim_time()
# dimWeatherStationsDf = createTabels.create_dim_weather_stations()
# dimUserDf = createTabels.create_dim_user()
# dimContractsDf = createTabels.create_dim_contracts()
# dimSupliersDf = createTabels.create_dim_supliers()

# factWeatherDf = createTabels.create_fact_weather(path="data/automatedCsv/aws_1dayAuto.csv")
# factBelpexDf = createTabels.create_fact_belpex()
# factContributionDf = createTabels.create_fact_Contribution()
# factTransportDf = createTabels.create_fact_transport()
# factConsuptionDf = createTabels.create_fact_consumption()
# factEnergyPriceDf = createTabels.create_fact_energy()

if not os.path.exists(createTabels.find_repo_root() / "data" / "procesedData"):
        os.makedirs(createTabels.find_repo_root() / "data" / "procesedData")
        
print("Writing tables to csv 🍳")
# dimDateDf.to_csv(createTabels.find_repo_root() / "data" / "procesedData" / "DimDate.csv", index=False)
# dimTimeDf.to_csv(createTabels.find_repo_root() / "data" / "procesedData" / "DimTime.csv", index=False)
# dimWeatherStationsDf.to_csv(createTabels.find_repo_root() / "data" / "procesedData" / "DimWeatherStations.csv", index=False)
# dimUserDf.to_csv(createTabels.find_repo_root() / "data" / "procesedData" / "DimUser.csv", index=False)
# dimContractsDf.to_csv(createTabels.find_repo_root() / "data" / "procesedData" / "DimContracts.csv", index=False)
# dimSupliersDf.to_csv(createTabels.find_repo_root() / "data" / "procesedData" / "DimEnergySupliers.csv", index=False)

# factWeatherDf.to_csv(createTabels.find_repo_root() / "data" / "procesedData" / "FactWeather.csv", index=True, index_label="WeatherKey")
# factBelpexDf.to_csv(createTabels.find_repo_root() / "data" / "procesedData" / "FactBelpex.csv", index=False)
# factContributionDf.to_csv(createTabels.find_repo_root() / "data" / "procesedData" / "FactContribution.csv", index=True, index_label="ContributionKey")
# factTransportDf.to_csv(createTabels.find_repo_root() / "data" / "procesedData" / "FactTransport.csv", index=True, index_label="TransportKey")
# factConsuptionDf.to_csv(createTabels.find_repo_root() / "data" / "procesedData" / "FactConsuption.csv", index=True, index_label="ConsuptionKey")
# factEnergyPriceDf.to_csv(createTabels.find_repo_root() / "data" / "procesedData" / "FactEnergyPrice.csv", index=True, index_label="EnergyPriceKey")
# factEnergyPriceDf.to_csv(createTabels.find_repo_root() / "data" / "procesedData" / "FactEnergyPrice.csv", index=True, index_label="EnergyPriceKey")

print("connecting to database ...😴")

create_ssh_tunnel()

conn = connect_db()
cursor = conn.cursor()

print("connected 👍")

print("inserting records ... 🛜")

def pushTable(TableName):
    """
    THIS IS FOR LOCAL DB ONLY
    """
    cursor.execute(f"""
                BULK INSERT {TableName}
                FROM '{createTabels.find_repo_root()}\data\procesedData\{TableName}.csv'
                WITH (
                    FORMAT = 'CSV',
                    FIRSTROW = 2, -- Skip header
                    FIELDTERMINATOR = ',',
                    FIELDQUOTE = '\',
                    ROWTERMINATOR = '\r\n'
                );
    """)

def bcp_import(table_name, database="DEPProject", server="127.0.0.1,1500", user="SA", password=DBPASS):
    """
    Optimized BCP import with real-time batch progress.
    """
    csv_file = f"{createTabels.find_repo_root()}\\data\\procesedData\\{table_name}.csv"
    
    cmd = [
        "bcp",
        f"{database}.dbo.{table_name}",
        "in",
        csv_file,
        "-c",       # Use native mode for speed (ideal for large datasets)
        "-t,",      # Field terminator is a comma
        "-r", "\r\n",  # Row terminator
        "-S", server,
        "-U", user,
        "-P", password,
        "-b", "10000",  # Batch size (adjust based on your system)
        "-m", "0",       # Ignore row errors (set to 0 to allow all rows)
        "-h", "TABLOCK",  # Use table lock for speed
        "-F", "2"  # Skip first row (header)
    ]
    
    try:
        # Start the bcp process
        process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        
        # Read and print real-time batch progress
        for line in process.stdout:
            print(line.strip())  # Print each batch update as it happens
        
        process.wait()  # Wait for the process to finish

        # Check if the process completed successfully
        if process.returncode == 0:
            print(f"BCP import for {table_name} completed successfully.")
        else:
            raise subprocess.CalledProcessError(process.returncode, cmd)
    
    except subprocess.CalledProcessError as e:
        print(f"Error importing {table_name}. Exit code: {e.returncode}")
        print(f"Error details: {e.stderr}")
        raise

# bcp_import("DimDate")
# bcp_import("DimTime")
# bcp_import("DimWeatherStations")
# bcp_import("DimUser")
# bcp_import("DimContracts")
# bcp_import("DimEnergySupliers")

conn.commit()

# bcp_import("FactWeather")
bcp_import("FactBelpex")
# bcp_import("FactContribution")
# bcp_import("FactTransport")
# bcp_import("FactConsuption")
# bcp_import("FactEnergyPrice")


print("Finished inserting records 🛜 ✅")

conn.commit()
conn.close()
close_ssh_tunnel()


