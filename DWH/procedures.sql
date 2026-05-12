-- SP 1: Verbruik en injectie per maand per gebruiker
CREATE PROCEDURE GetVerbruikInjectie
    @EANKey NVARCHAR(50),
    @Year INT,
    @Month INT
AS
BEGIN
    SELECT 
        SUM(Volume_Consumption_kWh) AS TotalConsumption,
        SUM(Volume_Injection_kWh) AS TotalInjection
    FROM FactConsuption fc
    JOIN DimDate dd ON fc.DateKey = dd.DateKey
    WHERE fc.EANKey = @EANKey AND dd.Year = @Year AND dd.Month = @Month
END

-- SP 2: Gemiddeld zonuren per dag voor laatste 31 dagen
CREATE PROCEDURE GetGemiddeldeZonuren
    @WeatherStationKey INT
AS
BEGIN
    SELECT AVG(SunDuration) AS AvgSunDuration
    FROM (
        SELECT TOP 31 SunDuration
        FROM FactWeather
        WHERE WeatherStationKey = @WeatherStationKey AND SunDuration IS NOT NULL
        ORDER BY DateKey DESC
    ) AS Last31
END

-- SP 3: Belpex prijs en RLP per uur
CREATE PROCEDURE UpdateInsertBelpexValue
    @Date        DATE,
    @Time        TIME,
    @BelpexPrice FLOAT = NULL,
    @BelpexRLP   FLOAT = NULL
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    BEGIN TRY
        BEGIN TRANSACTION;

        -- 1) Input validatie
        IF @BelpexPrice IS NULL AND @BelpexRLP IS NULL
            THROW 51000, 'Geef minstens één prijs op: BelpexPrice of BelpexRLP.', 1;

        -- 2) Bereken surrogate keys
        DECLARE  
            @DateKey INT = CONVERT(INT, CONVERT(VARCHAR(8), @Date, 112)), 
            @TimeKey INT = (DATEPART(HOUR, @Time) * 100) + DATEPART(MINUTE, @Time);

        -- 3) Vul DimDate aan indien nodig (zonder "Date" kolom in DimDate)
        IF NOT EXISTS (SELECT 1 FROM DimDate WHERE DateKey = @DateKey)
        BEGIN
            INSERT INTO DimDate (
                DateKey,
                [Year],
                [Month],
                [Day]
            )
            VALUES (
                @DateKey,
                @DateKey / 10000,
                (@DateKey / 100) % 100,
                @DateKey % 100
            );
        END

        -- 4) Vul DimTime aan indien nodig
        IF NOT EXISTS (SELECT 1 FROM DimTime WHERE TimeKey = @TimeKey)
        BEGIN
            INSERT INTO DimTime (
                TimeKey,
                [FullTime],
                [Hour],
                [Minutes]
            )
            VALUES (
                @TimeKey,
                @Time,
                DATEPART(HOUR, @Time),
                DATEPART(MINUTE, @Time)
            );
        END

        -- 5) Upsert in FactBelpex
        IF EXISTS (
            SELECT 1 
            FROM FactBelpex 
            WHERE DateKey = @DateKey 
              AND TimeKey = @TimeKey
        )
        BEGIN
            UPDATE FactBelpex
            SET 
                BelpexPrice        = COALESCE(@BelpexPrice,   BelpexPrice),
                Belpex_RLP_MPrice  = COALESCE(@BelpexRLP,     Belpex_RLP_MPrice)
            WHERE DateKey = @DateKey 
              AND TimeKey = @TimeKey;
        END
        ELSE
        BEGIN
            INSERT INTO FactBelpex (
                DateKey,
                TimeKey,
                BelpexPrice,
                Belpex_RLP_MPrice
            )
            VALUES (
                @DateKey,
                @TimeKey,
                @BelpexPrice,
                @BelpexRLP
            );
        END

        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF XACT_STATE() <> 0
            ROLLBACK TRANSACTION;

        THROW;
    END CATCH
END
GO
