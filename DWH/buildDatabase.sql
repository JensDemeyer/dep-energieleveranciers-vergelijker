    IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='DimDate' AND xtype='U')
    CREATE TABLE DimDate (
        DateKey INT PRIMARY KEY,
        Day NVARCHAR(20),
        Week INT,
        Month INT,
        Quarter INT,
        Year INT,
        Fiscal_Year INT,
        EndOfMonth DATE,
        EOM_YN VARCHAR(20),
        EndOfQuarter DATE,
        EOQ_YN VARCHAR(20)
    );

    CREATE UNIQUE NONCLUSTERED INDEX idx_DateKey
    ON DimDate(DateKey)
    WITH (IGNORE_DUP_KEY = ON);



    IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='DimTime' AND xtype='U')
    CREATE TABLE DimTime (
        TimeKey INT PRIMARY KEY,
        FullTime TIME,
        Hour INT,
        Minutes INT,
        Seconds INT,
        AM_PM VARCHAR(2),
        Hour12 INT
    );

    CREATE UNIQUE NONCLUSTERED INDEX idx_TimeKey
    ON DimTime(TimeKey)
    WITH (IGNORE_DUP_KEY = ON);


    IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='DimWeatherStations' AND xtype='U')
    CREATE TABLE DimWeatherStations (
        WeatherStationKey INT PRIMARY KEY,
        WeatherStationID INT,
        Name Text,
        Point Text,
        Latitude DECIMAL(18,8),
        Longitude DECIMAL(18,8),
        Altitude DECIMAL(18,8)
    );

    CREATE UNIQUE NONCLUSTERED INDEX idx_WeatherStationKey
    ON DimWeatherStations(WeatherStationKey)
    WITH (IGNORE_DUP_KEY = ON);


    IF NOT EXISTS (SELECT * FROM sys.tables WHERE name='FactWeather')
    CREATE TABLE FactWeather (
        WeatherKey INT PRIMARY KEY IDENTITY,
        DateKey INT FOREIGN KEY REFERENCES DimDate(DateKey),
        TimeKey INT FOREIGN KEY REFERENCES DimTime(TimeKey),
        WeatherStationKey INT FOREIGN KEY REFERENCES DimWeatherStations(WeatherStationKey),
        PrecipQuantity DECIMAL(18,8),
        TempAvg DECIMAL(18,8),
        TempMax DECIMAL(18,8),
        TempMin DECIMAL(18,8),
        TempGrassPt100Avg DECIMAL(18,8),
        TempSoilAvg DECIMAL(18,8),
        TempSoilAvg5cm DECIMAL(18,8),
        TempSoilAvg10cm DECIMAL(18,8),
        TempSoilAvg20cm DECIMAL(18,8),
        TempSoilAvg50cm DECIMAL(18,8),
        WindSpeed10m DECIMAL(18,8),
        WindSpeedAvg30m DECIMAL(18,8),
        WindGustsSpeed DECIMAL(18,8),
        HumidityRelShelterAvg DECIMAL(18,8),
        Pressure DECIMAL(18,8),
        SunDuration DECIMAL(18,8),
        ShortWaveFromSkyAvg DECIMAL(18,8),
        SunIntAvg DECIMAL(18,8)
    );


    CREATE UNIQUE NONCLUSTERED INDEX idx_WeatherKey
    ON FactWeather(WeatherKey)
    WITH (IGNORE_DUP_KEY = ON);

    IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='FactBelpex' AND xtype='U')
    CREATE TABLE FactBelpex (
        DateKey INT FOREIGN KEY REFERENCES DimDate(DateKey),
        TimeKey INT FOREIGN KEY REFERENCES DimTime(TimeKey),
        BelpexPrice DECIMAL(18,8) NULL,
        Belpex_RLP_MPrice DECIMAL(18,8) NULL,
    );

    IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='DimContracts' AND xtype='U')
    CREATE TABLE DimContracts (
        ContractKey INT NOT NULL IDENTITY PRIMARY KEY,
        ContractName VARCHAR(100) Null,
        ContractType VARCHAR(100) Null,
    );

    CREATE UNIQUE NONCLUSTERED INDEX idx_ContractKey
    ON DimContracts(ContractKey)
    WITH (IGNORE_DUP_KEY = ON);

    IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='DimEnergySupliers' AND xtype='U')
    CREATE TABLE DimEnergySupliers (
        SuplierKey INT NOT NULL IDENTITY PRIMARY KEY,
        SuplierName VARCHAR(100) Null,
    );

    CREATE UNIQUE NONCLUSTERED INDEX idx_SuplierKey
    ON DimEnergySupliers(SuplierKey)
    WITH (IGNORE_DUP_KEY = ON);


    IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='FactContribution' AND xtype='U')
    CREATE TABLE FactContribution (
        ContributionKey INT NOT NULL IDENTITY PRIMARY KEY,
        StartDate INT FOREIGN KEY REFERENCES DimDate(DateKey),
        EndDate INT FOREIGN KEY REFERENCES DimDate(DateKey),
        EnergieContribution DECIMAL(18,8) NULL,
        FederalContr0_3000 DECIMAL(18,8) NULL,
        FederalContr3000_20000 DECIMAL(18,8) NULL,
        FederalContr20000_50000 DECIMAL(18,8) NULL,
        FederalContr50000_100000 DECIMAL(18,8) NULL,
        ContrEnergyFundResUser DECIMAL(18,8) NULL,
        ContrEnergyFundNtResUser DECIMAL(18,8) NULL,
    );

    CREATE UNIQUE NONCLUSTERED INDEX idx_ContributionKey
    ON FactContribution(ContributionKey)
    WITH (IGNORE_DUP_KEY = ON);

    IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='FactTransport' AND xtype='U')
    CREATE TABLE FactTransport (
        TransportKey INT NOT NULL IDENTITY PRIMARY KEY,
        StartDate INT FOREIGN KEY REFERENCES DimDate(DateKey),
        EndDate INT FOREIGN KEY REFERENCES DimDate(DateKey),
        GridOperatorName VARCHAR(80),
        CapacityTariffDM DECIMAL(18,8) NULL,
        Consumption_TariffDM_Normal DECIMAL(18,8) NULL,
        Consumption_TariffDM_ExclNight DECIMAL(18,8) NULL,
        Capacity_TariffKM DECIMAL(18,8) NULL,
        Consumption_TariffKM_Normal DECIMAL(18,8) NULL,
        Consumption_TariffKM_ExclNight DECIMAL (18, 8) NULL,
        ProsumerTariff DECIMAL(18,8) NULL,
        TariffDataManageYearAndMonthMeters DECIMAL(18,8) NULL,
        TariffDataManagementQuartersMeters DECIMAL(18,8) NULL,
    );

    CREATE UNIQUE NONCLUSTERED INDEX idx_FactTransport
    ON FactTransport(TransportKey)
    WITH (IGNORE_DUP_KEY = ON);

    IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='DimUser' AND xtype='U')
    CREATE TABLE DimUser (
        EANKey INT,
        HeatPumpIndicator BIT NULL,
        ElectricVehicleIndicator BIT NULL,
        PVInstallationIndicator BIT NULL,
        ContractCategory VARCHAR(100) NULL,
        UserType VARCHAR(100) NULL,
    );

    CREATE UNIQUE NONCLUSTERED INDEX idx_EANKey
    ON DimUser(EANKey)
    WITH (IGNORE_DUP_KEY = ON);

    IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='FactConsuption' AND xtype='U')
    CREATE TABLE FactConsuption (
        ConsuptionKey INT NOT NULL IDENTITY PRIMARY KEY,
        EANKey INT FOREIGN KEY REFERENCES DimUser(EANKey),
        DateKey INT FOREIGN KEY REFERENCES DimDate(DateKey),
        TimeKey INT FOREIGN KEY REFERENCES DimTime(TimeKey),
        Volume_Consumption_kWh DECIMAL(18,8) NULL,
        Volume_Injection_kWh DECIMAL(18,8) NULL,
        IsDay BIT NULL,
    );

    CREATE UNIQUE NONCLUSTERED INDEX idx_ConsuptionKey
    ON FactConsuption(ConsuptionKey)
    WITH (IGNORE_DUP_KEY = ON);

    IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='FactEnergyPrice' AND xtype='U')
    CREATE TABLE FactEnergyPrice (
        EnergyPriceKey INT PRIMARY KEY NOT NULL,
        energySupKey INT FOREIGN KEY REFERENCES DimEnergySupliers(SuplierKey),
        energyContractKey INT FOREIGN KEY REFERENCES DimContracts(ContractKey),
        DateKey INT FOREIGN KEY REFERENCES DimDate(DateKey),
        SingleMeterFixed DECIMAL(20,9) NULL,
        DualMeterPeakFixed DECIMAL(20,9) NULL,
        DualMeterDipFixed DECIMAL(20,9) NULL,
        MeterExclNightFixed DECIMAL(20,9) NULL,
        SingleMeterConsumptionMeterFactor DECIMAL(20,9) NULL, 
        SingleMeterConsumptionBalancingCost DECIMAL(20,9) NULL, 
        DualMeterPeakMeterFactor DECIMAL(20,9) NULL, 
        DualMeterPeakBalancingCost DECIMAL(20,9) NULL, 
        DualMeterDipMeterFactor DECIMAL(20,9) NULL, 
        DualMeterDipBalancingCost DECIMAL(20,9) NULL, 
        MeterExclNightMeterFactor DECIMAL(20,9) NULL, 
        MeterExclNightBalancingCost DECIMAL(20,9) NULL, 
        SingleMeterConsumptionInjectionMeterFactor DECIMAL(20,9) NULL, 
        SingleMeterConsumptionInjectionBalancingCost DECIMAL(20,9) NULL, 
        DualMeterPeakInjectionMeterFactor DECIMAL(20,9) NULL, 
        DualMeterPeakInjectionBalancingCost DECIMAL(20,9) NULL, 
        DualMeterDipInjectionMeterFactor DECIMAL(20,9) NULL, 
        DualMeterDipInjectionBalancingCost DECIMAL(20,9) NULL, 
        MeterExclNightInjectionMeterFactor DECIMAL(20,9) NULL,
        MeterExclNightInjectionBalancingCost DECIMAL(20,9) NULL,
        GreenElectricity DECIMAL(20,9) NULL,
        FixedFeeConsumption DECIMAL(20,9) NULL,
        WKK DECIMAL(20,9) NULL
    );

    CREATE UNIQUE NONCLUSTERED INDEX idx_EnergyPriceKey
    ON FactEnergyPrice(EnergyPriceKey)
    WITH (IGNORE_DUP_KEY = ON);


    IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='FactMonthlyUserData' AND xtype='U')
    CREATE TABLE FactMonthlyUserData (
        UserKey INT FOREIGN KEY REFERENCES DimUser(EANKey),
        StartDate INT FOREIGN KEY REFERENCES DimDate(DateKey),
        Year INT,
        Month INT,
        MonthVolumeUsage DECIMAL(20, 9),
        MonthVolumeInjection DECIMAL(20, 9),
        MonthPeek DECIMAL(20, 9),
        MonthVolumeUsageDay DECIMAL(20, 9),
        MonthVolumeInjectionDay DECIMAL(20, 9),
        MonthVolumeUsageNight DECIMAL(20, 9),
        MonthVolumeInjectionNight DECIMAL(20, 9),
    );


    CREATE UNIQUE NONCLUSTERED INDEX idx_UserKeyStartDate
    ON FactMonthlyUserData(UserKey, StartDate)
    WITH (IGNORE_DUP_KEY = ON);