USE CarbonESG;
GO

INSERT INTO Facility(name, location, facility_type) VALUES
(N'North Plant',N'North Region',N'Manufacturing'),
(N'South Plant',N'South Region',N'Manufacturing'),
(N'Data Center 1',N'Central Region',N'Infrastructure'),
(N'Head Office',N'Capital City',N'Office'),
(N'Warehouse A',N'West Region',N'Logistics');

INSERT INTO ActivityType(name, unit, category) VALUES
(N'Electricity',N'kWh',N'Scope 2'),
(N'Natural Gas',N'm3',N'Scope 1'),
(N'Diesel',N'litre',N'Scope 1'),
(N'Business Travel',N'km',N'Scope 3'),
(N'Refrigerant Refill',N'kg',N'Scope 1');

INSERT INTO EmissionFactor(activity_type_id, factor_year, factor_value, source) VALUES
(1,2023,0.000420,N'National Grid 2023'),
(1,2024,0.000390,N'National Grid 2024'),
(2,2024,0.001900,N'Agency Standard'),
(3,2024,0.002680,N'Agency Standard'),
(4,2024,0.000150,N'Travel Standard'),
(5,2024,0.002100,N'Refrigerant Standard');

INSERT INTO ActivityRecord(facility_id, activity_type_id, activity_date, quantity, co2e, status, submitted_by) VALUES
(1,1,'2023-02-15',100000,42.000000,N'Verified',N'analyst1'),
(1,1,'2024-04-15',120000,46.800000,N'Verified',N'analyst1'),
(2,2,'2024-05-10',25000,47.500000,N'Submitted',N'analyst2'),
(3,1,'2024-07-12',90000,35.100000,N'Verified',N'analyst1'),
(4,4,'2024-08-03',50000,7.500000,N'Draft',N'analyst3'),
(5,3,'2024-09-20',15000,40.200000,N'Verified',N'analyst2'),
(1,3,'2024-10-25',8000,21.440000,N'Submitted',N'analyst1'),
(2,1,'2024-02-08',60000,23.400000,N'Verified',N'analyst3'),
(4,1,'2024-03-19',35000,13.650000,N'Verified',N'analyst2'),
(5,2,'2024-11-07',18000,34.200000,N'Draft',N'analyst3'),
(3,2,'2024-12-18',22000,41.800000,N'Verified',N'analyst1'),
(1,5,'2024-01-30',1200,2.520000,N'Submitted',N'analyst2'),
(2,4,'2024-06-11',30000,4.500000,N'Verified',N'analyst1'),
(4,3,'2024-04-05',5000,13.400000,N'Verified',N'analyst3'),
(5,4,'2024-08-30',40000,6.000000,N'Submitted',N'analyst2');

INSERT INTO ReductionTarget(facility_id, baseline_year, target_year, baseline_co2e, target_co2e) VALUES
(1,2023,2025,120.000000,96.000000),
(2,2023,2026,130.000000,104.000000),
(3,2023,2025,90.000000,72.000000),
(4,2023,2027,60.000000,42.000000),
(5,2023,2025,100.000000,70.000000);

INSERT INTO Initiative(name, description, start_year, end_year, estimated_reduction, status) VALUES
(N'Solar Roof',N'Reduce grid electricity',2024,2026,25.000000,N'Active'),
(N'Fleet Upgrade',N'Replace diesel vehicles',2024,2027,18.000000,N'Active'),
(N'Building Retrofit',N'Improve HVAC efficiency',2024,2025,12.000000,N'Planned'),
(N'Refrigerant Management',N'Prevent refrigerant leaks',2024,2028,8.000000,N'Active'),
(N'Travel Reduction',N'Reduce business travel',2024,2026,5.000000,N'Planned');

INSERT INTO InitiativeFacility(initiative_id, facility_id) VALUES
(1,1),(1,3),(2,1),(2,5),(3,2),(3,4),(4,3),(4,5),(5,4),(5,2);
GO
