USE CarbonESG;
GO

CREATE OR ALTER VIEW VerifiedActivityView AS
SELECT ar.activity_record_id, ar.facility_id, f.name AS facility_name,
       ar.activity_type_id, at.name AS activity_type_name, ar.activity_year,
       ar.quantity, ar.co2e, ar.status
FROM ActivityRecord ar
JOIN Facility f ON f.facility_id = ar.facility_id
JOIN ActivityType at ON at.activity_type_id = ar.activity_type_id
WHERE ar.status = 'Verified';
GO

-- R1: Emissions per facility per quarter
SELECT facility_name,
       activity_year,
       ((DATEPART(MONTH, submitted_date) - 1) / 3 + 1) AS quarter,
       SUM(co2e) AS total_co2e
FROM VerifiedActivityView v
JOIN ActivityRecord ar ON ar.activity_record_id = v.activity_record_id
GROUP BY facility_name, activity_year, ((DATEPART(MONTH, submitted_date) - 1) / 3 + 1)
ORDER BY activity_year, facility_name, quarter;

-- R2: Progress against each target
SELECT rt.target_id, f.name AS facility_name, rt.baseline_year, rt.target_year,
       rt.baseline_co2e, rt.target_co2e,
       COALESCE(SUM(v.co2e),0) AS verified_emissions,
       (rt.baseline_co2e - COALESCE(SUM(v.co2e),0)) AS estimated_reduction
FROM ReductionTarget rt
JOIN Facility f ON f.facility_id = rt.facility_id
LEFT JOIN VerifiedActivityView v ON v.facility_id = rt.facility_id
                               AND v.activity_year BETWEEN rt.baseline_year AND rt.target_year
GROUP BY rt.target_id, f.name, rt.baseline_year, rt.target_year, rt.baseline_co2e, rt.target_co2e;

-- R3: Five biggest emission sources
SELECT TOP (5) activity_type_name, SUM(co2e) AS total_co2e
FROM VerifiedActivityView
GROUP BY activity_type_name
ORDER BY total_co2e DESC;
