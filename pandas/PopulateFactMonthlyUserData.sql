WITH ConsumptionCTE AS (
    SELECT
        EANKey,
        MIN(f.DateKey) AS StartDate,
        SUM(Volume_Consumption_kWh) AS TotalVolumeUsage,
        SUM(Volume_Injection_kWh) AS TotalVolumeInjection,
		MAX(Volume_Consumption_kWh) * 4 AS MonthPeek,
		SUM(CASE WHEN TimeKey BETWEEN 070000 AND 215959 AND d.Day NOT IN ('Saturday', 'Sunday') 
			THEN Volume_Consumption_kWh ELSE 0 END) AS TotalVolumeUsageDay,
		SUM(CASE WHEN TimeKey BETWEEN 070000 AND 215959 AND d.Day NOT IN ('Saturday', 'Sunday') 
			THEN Volume_Injection_kWh ELSE 0 END) AS TotalVolumeInjectionDay,
		SUM(CASE WHEN TimeKey NOT BETWEEN 070000 AND 215959 OR d.Day IN ('Saturday', 'Sunday') 
			THEN Volume_Consumption_kWh ELSE 0 END) AS TotalVolumeUsageNight,
		SUM(CASE WHEN TimeKey NOT BETWEEN 070000 AND 215959 OR d.Day IN ('Saturday', 'Sunday') 
			THEN Volume_Injection_kWh ELSE 0 END) AS TotalVolumeInjectionNight
    FROM FactConsuption f join DimDate d ON f.DateKey = d.DateKey
    GROUP BY LEFT(f.DateKey, 6), EANKey
)
INSERT INTO FactMonthlyUserData (
    UserKey, Year, Month, StartDate, 
    MonthVolumeUsage, MonthVolumeInjection, MonthPeek,
    MonthVolumeUsageDay, MonthVolumeInjectionDay, MonthVolumeUsageNight, MonthVolumeInjectionNight
)
SELECT
	EANKey as UserKey,
	left(StartDate, 4) as year,
	cast(right(left(StartDate, 6), 2) as int) as month,
	StartDate,
	TotalVolumeUsage,
	TotalVolumeInjection,
	MonthPeek,
	TotalVolumeUsageDay,
	TotalVolumeInjectionDay,
	TotalVolumeUsageNight,
	TotalVolumeInjectionNight
FROM ConsumptionCTE
ORDER BY EANKey, StartDate;
