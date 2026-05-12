CREATE TRIGGER trg_SetUserType
ON DimUser
AFTER INSERT
AS
BEGIN
    UPDATE d
    SET UserType = 
        CASE 
            WHEN i.PVInstallationIndicator = 1 AND i.HeatPumpIndicator = 0 AND i.ElectricVehicleIndicator = 0 THEN 'Met zonnepanelen'
            WHEN i.PVInstallationIndicator = 0 AND i.HeatPumpIndicator = 0 AND i.ElectricVehicleIndicator = 0 THEN 'Zonder zonnepanelen'
            WHEN i.PVInstallationIndicator = 1 AND i.HeatPumpIndicator = 1 AND i.ElectricVehicleIndicator = 0 THEN 'Met warmtepomp en met zonnepanelen'
            WHEN i.PVInstallationIndicator = 1 AND i.HeatPumpIndicator = 0 AND i.ElectricVehicleIndicator = 1 THEN 'Met zonnepanelen en een thuisopladend elektrisch voertuig'
            WHEN i.PVInstallationIndicator = 0 AND i.HeatPumpIndicator = 0 AND i.ElectricVehicleIndicator = 1 THEN 'Zonder zonnepanelen en met een thuisopladend elektrisch voertuig'
            ELSE 'Onbekend'
        END
    FROM DimUser d
    INNER JOIN inserted i ON d.EANKey = i.EANKey;
END;
