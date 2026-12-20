from decimal import Decimal
from datetime import date
from dao.carbon_esg_service import CarbonESGService
from dao.activity_log_dao import ActivityLogDAO
from exception.exceptions import (EmissionFactorException, TargetException,
                                  VerificationException, RecordNotFoundException,
                                  ValidationException)
from util.db_connection import DBConnection

class CarbonESGServiceImpl(CarbonESGService):
    connection = DBConnection

    @staticmethod
    def calculate_co2e(quantity, factor):
        if isinstance(quantity, float):
            quantity = Decimal(str(quantity))
        if isinstance(factor, float):
            factor = Decimal(str(factor))
        return quantity * factor

    def __init__(self, activity_log=None):
        self._activity_log = activity_log if activity_log is not None else ActivityLogDAO()

    def _cursor(self):
        return self.connection.get_connection().cursor()

    def _one(self, query, params):
        cursor = self._cursor()
        try:
            cursor.execute(query, params)
            return cursor.fetchone()
        finally:
            cursor.close()

    def add_facility(self, facility):
        cursor = self._cursor()
        try:
            cursor.execute(
                "INSERT INTO Facility(name, location, facility_type) OUTPUT INSERTED.facility_id VALUES(?, ?, ?)",
                (facility.name, facility.location, facility.facility_type))
            row = cursor.fetchone()
            self.connection.get_connection().commit()
            facility.facility_id = row[0]
            self._activity_log.insert("ADD_FACILITY", row[0], "system",
                                      {"name": facility.name, "location": facility.location})
            return row[0]
        except Exception:
            self.connection.get_connection().rollback()
            raise
        finally:
            cursor.close()

    def add_activity_type(self, activity_type):
        cursor = self._cursor()
        try:
            cursor.execute(
                "INSERT INTO ActivityType(name, unit, category) OUTPUT INSERTED.activity_type_id VALUES(?, ?, ?)",
                (activity_type.name, activity_type.unit, activity_type.category))
            row = cursor.fetchone()
            self.connection.get_connection().commit()
            activity_type.activity_type_id = row[0]
            self._activity_log.insert("ADD_ACTIVITY_TYPE", row[0], "system",
                                      {"name": activity_type.name, "unit": activity_type.unit})
            return row[0]
        except Exception:
            self.connection.get_connection().rollback()
            raise
        finally:
            cursor.close()

    def add_emission_factor(self, emission_factor):
        cursor = self._cursor()
        try:
            cursor.execute(
                "INSERT INTO EmissionFactor(activity_type_id, factor_year, factor_value, source) "
                "OUTPUT INSERTED.emission_factor_id VALUES(?, ?, ?, ?)",
                (emission_factor.activity_type_id, emission_factor.factor_year,
                 str(emission_factor.factor_value), emission_factor.source))
            row = cursor.fetchone()
            self.connection.get_connection().commit()
            emission_factor.emission_factor_id = row[0]
            self._activity_log.insert("ADD_EMISSION_FACTOR", row[0], "system",
                                      {"activity_type_id": emission_factor.activity_type_id,
                                       "factor_year": emission_factor.factor_year})
            return row[0]
        except Exception:
            self.connection.get_connection().rollback()
            raise
        finally:
            cursor.close()

    def log_activity(self, activity_record):
        cursor = self._cursor()
        try:
            activity_date = activity_record.activity_date
            if activity_date is None:
                if activity_record.activity_year is None:
                    raise ValidationException("Activity date is required.")
                activity_date = date(activity_record.activity_year, 1, 1)
            if isinstance(activity_date, str):
                activity_date = date.fromisoformat(activity_date)
            if not isinstance(activity_date, date):
                raise ValidationException("Activity date must be a valid date.")
            activity_year = activity_date.year
            cursor.execute(
                "SELECT factor_value FROM EmissionFactor "
                "WHERE activity_type_id = ? AND factor_year = ?",
                (activity_record.activity_type_id, activity_year))
            factor_row = cursor.fetchone()
            if factor_row is None:
                raise EmissionFactorException(
                    f"No emission factor exists for activity type "
                    f"{activity_record.activity_type_id} in {activity_year}.")

            quantity = activity_record.quantity
            factor = Decimal(str(factor_row[0]))
            co2e = self.calculate_co2e(quantity, factor)
            cursor.execute(
                "INSERT INTO ActivityRecord(facility_id, activity_type_id, activity_date, quantity, co2e, status, submitted_by) "
                "OUTPUT INSERTED.activity_record_id "
                "VALUES(?, ?, ?, ?, ?, 'Draft', ?)",
                (activity_record.facility_id, activity_record.activity_type_id,
                 activity_date, str(quantity), str(co2e),
                 activity_record.submitted_by))
            row = cursor.fetchone()
            self.connection.get_connection().commit()
            activity_record.activity_record_id = row[0]
            activity_record.status = "Draft"
            activity_record.activity_date = activity_date
            activity_record.co2e = co2e
            self._activity_log.insert("LOG_ACTIVITY", row[0], activity_record.submitted_by,
                                      {"quantity": str(quantity), "co2e": str(co2e),
                                       "activity_date": activity_date.isoformat()})
            return row[0]
        except Exception:
            self.connection.get_connection().rollback()
            raise
        finally:
            cursor.close()

    def submit_activity(self, activity_record_id, submitter):
        cursor = self._cursor()
        try:
            cursor.execute(
                "SELECT submitted_by, status FROM ActivityRecord "
                "WHERE activity_record_id = ?",
                (activity_record_id,))
            row = cursor.fetchone()
            if row is None:
                raise RecordNotFoundException("Activity record was not found.")
            if row[0] != submitter:
                raise VerificationException("Only the submitting person can submit this record.")
            if row[1] != "Draft":
                raise VerificationException("Only Draft records can be submitted.")
            cursor.execute(
                "UPDATE ActivityRecord SET status = 'Submitted' "
                "WHERE activity_record_id = ? AND status = 'Draft'",
                (activity_record_id,))
            if cursor.rowcount != 1:
                raise VerificationException("The activity record changed before it could be submitted.")
            self.connection.get_connection().commit()
            self._activity_log.insert(
                "SUBMIT_ACTIVITY", activity_record_id, submitter,
                {"previous_status": "Draft", "new_status": "Submitted"})
        except Exception:
            self.connection.get_connection().rollback()
            raise
        finally:
            cursor.close()

    def add_target(self, target):
        if target.baseline_year >= target.target_year:
            raise TargetException("Baseline year must be earlier than target year.")
        cursor = self._cursor()
        try:
            cursor.execute(
                "INSERT INTO ReductionTarget(facility_id, baseline_year, target_year, baseline_co2e, target_co2e) "
                "OUTPUT INSERTED.target_id VALUES(?, ?, ?, ?, ?)",
                (target.facility_id, target.baseline_year, target.target_year,
                 str(target.baseline_co2e), str(target.target_co2e)))
            row = cursor.fetchone()
            self.connection.get_connection().commit()
            target.target_id = row[0]
            self._activity_log.insert("ADD_TARGET", row[0], "system",
                                      {"facility_id": target.facility_id,
                                       "baseline_year": target.baseline_year,
                                       "target_year": target.target_year})
            return row[0]
        except Exception:
            self.connection.get_connection().rollback()
            raise
        finally:
            cursor.close()

    def add_initiative(self, initiative, facility_ids):
        cursor = self._cursor()
        try:
            cursor.execute(
                "INSERT INTO Initiative(name, description, start_year, end_year, estimated_reduction, status) "
                "OUTPUT INSERTED.initiative_id VALUES(?, ?, ?, ?, ?, ?)",
                (initiative.name, initiative.description, initiative.start_year,
                 initiative.end_year, str(initiative.estimated_reduction), initiative.status))
            row = cursor.fetchone()
            initiative_id = row[0]
            for facility_id in facility_ids:
                cursor.execute(
                    "INSERT INTO InitiativeFacility(initiative_id, facility_id) VALUES(?, ?)",
                    (initiative_id, facility_id))
            self.connection.get_connection().commit()
            initiative.initiative_id = initiative_id
            self._activity_log.insert("ADD_INITIATIVE", initiative_id, "system",
                                      {"facility_ids": facility_ids})
            return initiative_id
        except Exception:
            self.connection.get_connection().rollback()
            raise
        finally:
            cursor.close()

    def verify_activity(self, activity_record_id, verifier):
        cursor = self._cursor()
        try:
            cursor.execute(
                "SELECT submitted_by, status FROM ActivityRecord WHERE activity_record_id = ?",
                (activity_record_id,))
            row = cursor.fetchone()
            if row is None:
                raise RecordNotFoundException("Activity record was not found.")
            if row[0] == verifier:
                raise VerificationException("The submitting person cannot verify their own record.")
            if row[1] != "Submitted":
                raise VerificationException("Only Submitted records can be verified.")
            cursor.execute(
                "UPDATE ActivityRecord SET status = 'Verified', verified_by = ?, "
                "verified_date = SYSUTCDATETIME() "
                "WHERE activity_record_id = ? AND status = 'Submitted'",
                (verifier, activity_record_id))
            if cursor.rowcount != 1:
                raise VerificationException("The activity record changed before it could be verified.")
            self.connection.get_connection().commit()
            self._activity_log.insert("VERIFY_ACTIVITY", activity_record_id, verifier,
                                      {"previous_status": row[1], "new_status": "Verified"})
        except Exception:
            self.connection.get_connection().rollback()
            raise
        finally:
            cursor.close()

    def get_report_r1(self):
        cursor = self._cursor()
        try:
            cursor.execute(
                "SELECT f.name AS facility_name, YEAR(ar.activity_date) AS activity_year, "
                "DATEPART(QUARTER, ar.activity_date) AS activity_quarter, SUM(ar.co2e) AS total_co2e "
                "FROM ActivityRecord ar JOIN Facility f ON f.facility_id = ar.facility_id "
                "WHERE ar.status = 'Verified' "
                "GROUP BY f.name, YEAR(ar.activity_date), DATEPART(QUARTER, ar.activity_date) "
                "ORDER BY activity_year, facility_name, activity_quarter")
            return cursor.fetchall()
        finally:
            cursor.close()

    def get_report_r2(self):
        cursor = self._cursor()
        try:
            cursor.execute(
                "SELECT rt.target_id, f.name, rt.baseline_year, rt.target_year, "
                "rt.baseline_co2e, rt.target_co2e, COALESCE(SUM(ar.co2e),0) "
                "FROM ReductionTarget rt JOIN Facility f ON f.facility_id=rt.facility_id "
                "LEFT JOIN ActivityRecord ar ON ar.facility_id=rt.facility_id "
                "AND ar.status='Verified' AND YEAR(ar.activity_date) BETWEEN rt.baseline_year AND rt.target_year "
                "GROUP BY rt.target_id, f.name, rt.baseline_year, rt.target_year, rt.baseline_co2e, rt.target_co2e "
                "ORDER BY rt.target_id")
            return cursor.fetchall()
        finally:
            cursor.close()

    def get_report_r3(self):
        cursor = self._cursor()
        try:
            cursor.execute(
                "SELECT TOP 5 at.name, SUM(ar.co2e) "
                "FROM ActivityRecord ar JOIN ActivityType at ON at.activity_type_id=ar.activity_type_id "
                "WHERE ar.status='Verified' GROUP BY at.name ORDER BY SUM(ar.co2e) DESC")
            return cursor.fetchall()
        finally:
            cursor.close()
