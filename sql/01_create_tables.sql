IF DB_ID(N'CarbonESG') IS NULL
BEGIN
    CREATE DATABASE CarbonESG;
END;
GO
USE CarbonESG;
GO

CREATE TABLE Facility (
    facility_id INT IDENTITY(1,1) PRIMARY KEY,
    name NVARCHAR(100) NOT NULL UNIQUE,
    location NVARCHAR(150) NOT NULL,
    facility_type NVARCHAR(50) NOT NULL
);

CREATE TABLE ActivityType (
    activity_type_id INT IDENTITY(1,1) PRIMARY KEY,
    name NVARCHAR(100) NOT NULL UNIQUE,
    unit NVARCHAR(30) NOT NULL,
    category NVARCHAR(50) NOT NULL
);

CREATE TABLE EmissionFactor (
    emission_factor_id INT IDENTITY(1,1) PRIMARY KEY,
    activity_type_id INT NOT NULL,
    factor_year INT NOT NULL,
    factor_value DECIMAL(18,6) NOT NULL,
    source NVARCHAR(150) NOT NULL,
    CONSTRAINT FK_EmissionFactor_ActivityType FOREIGN KEY(activity_type_id) REFERENCES ActivityType(activity_type_id),
    CONSTRAINT UQ_EmissionFactor UNIQUE(activity_type_id, factor_year),
    CONSTRAINT CK_EmissionFactor_Positive CHECK(factor_value >= 0)
);

CREATE TABLE ActivityRecord (
    activity_record_id INT IDENTITY(1,1) PRIMARY KEY,
    facility_id INT NOT NULL,
    activity_type_id INT NOT NULL,
    activity_date DATE NOT NULL,
    quantity DECIMAL(18,6) NOT NULL,
    co2e DECIMAL(18,6) NOT NULL,
    status NVARCHAR(20) NOT NULL CONSTRAINT CK_Activity_Status CHECK(status IN ('Draft','Submitted','Verified')),
    submitted_by NVARCHAR(100) NOT NULL,
    submitted_date DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME(),
    verified_by NVARCHAR(100) NULL,
    verified_date DATETIME2 NULL,
    CONSTRAINT FK_ActivityRecord_Facility FOREIGN KEY(facility_id) REFERENCES Facility(facility_id),
    CONSTRAINT FK_ActivityRecord_ActivityType FOREIGN KEY(activity_type_id) REFERENCES ActivityType(activity_type_id),
    CONSTRAINT CK_ActivityQuantity_Positive CHECK(quantity >= 0)
);

CREATE TABLE ReductionTarget (
    target_id INT IDENTITY(1,1) PRIMARY KEY,
    facility_id INT NOT NULL,
    baseline_year INT NOT NULL,
    target_year INT NOT NULL,
    baseline_co2e DECIMAL(18,6) NOT NULL,
    target_co2e DECIMAL(18,6) NOT NULL,
    CONSTRAINT FK_ReductionTarget_Facility FOREIGN KEY(facility_id) REFERENCES Facility(facility_id),
    CONSTRAINT CK_TargetYears CHECK(baseline_year < target_year),
    CONSTRAINT CK_TargetCo2e CHECK(baseline_co2e >= 0 AND target_co2e >= 0)
);

CREATE TABLE Initiative (
    initiative_id INT IDENTITY(1,1) PRIMARY KEY,
    name NVARCHAR(100) NOT NULL UNIQUE,
    description NVARCHAR(500) NULL,
    start_year INT NOT NULL,
    end_year INT NOT NULL,
    estimated_reduction DECIMAL(18,6) NOT NULL,
    status NVARCHAR(30) NOT NULL CONSTRAINT CK_Initiative_Status CHECK(status IN ('Planned','Active','Completed','Cancelled'))
);

CREATE TABLE InitiativeFacility (
    initiative_id INT NOT NULL,
    facility_id INT NOT NULL,
    PRIMARY KEY(initiative_id, facility_id),
    CONSTRAINT FK_InitiativeFacility_Initiative FOREIGN KEY(initiative_id) REFERENCES Initiative(initiative_id),
    CONSTRAINT FK_InitiativeFacility_Facility FOREIGN KEY(facility_id) REFERENCES Facility(facility_id)
);
GO
