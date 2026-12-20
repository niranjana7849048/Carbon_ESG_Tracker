USE CarbonESG;
GO

CREATE OR ALTER PROCEDURE AddInitiativeWithFacilities
    @name NVARCHAR(100),
    @description NVARCHAR(500),
    @start_year INT,
    @end_year INT,
    @estimated_reduction DECIMAL(18,6),
    @facility_ids NVARCHAR(100)
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;
    BEGIN TRANSACTION;
    BEGIN TRY
        INSERT INTO Initiative(name, description, start_year, end_year, estimated_reduction, status)
        VALUES(@name, @description, @start_year, @end_year, @estimated_reduction, N'Planned');
        DECLARE @initiative_id INT = SCOPE_IDENTITY();

        INSERT INTO InitiativeFacility(initiative_id, facility_id)
        SELECT @initiative_id, TRY_CAST(value AS INT)
        FROM STRING_SPLIT(@facility_ids, N',')
        WHERE TRY_CAST(value AS INT) IS NOT NULL;

        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
        THROW;
    END CATCH
END;
GO
