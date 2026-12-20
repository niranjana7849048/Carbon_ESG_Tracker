import unittest
from datetime import date
from decimal import Decimal

from dao.carbon_esg_service_impl import CarbonESGServiceImpl
from entity.activity_record import ActivityRecord
from entity.facility import Facility
from entity.reduction_target import ReductionTarget
from exception.exceptions import (EmissionFactorException, RecordNotFoundException,
                                  TargetException, ValidationException,
                                  VerificationException)
from main.main_module import MainModule


class FakeCursor:
    def __init__(self, rows=()):
        self.rows = list(rows)
        self.calls = []
        self.closed = False
        self.rowcount = 1

    def execute(self, query, params=()):
        self.calls.append((query, params))
        return self

    def fetchone(self):
        return self.rows.pop(0) if self.rows else None

    def fetchall(self):
        return self.rows

    def close(self):
        self.closed = True


class FakeConnection:
    def __init__(self, cursor):
        self._cursor = cursor
        self.commits = 0
        self.rollbacks = 0

    def cursor(self):
        return self._cursor

    def get_connection(self):
        return self

    def commit(self):
        self.commits += 1

    def rollback(self):
        self.rollbacks += 1


class FakeActivityLog:
    def __init__(self):
        self.entries = []

    def insert(self, operation_name, record_id, performer, details):
        self.entries.append((operation_name, record_id, performer, details))


class CarbonESGTests(unittest.TestCase):
    def make_service(self, rows=()):
        cursor = FakeCursor(rows)
        connection = FakeConnection(cursor)
        activity_log = FakeActivityLog()
        service = CarbonESGServiceImpl(activity_log)
        service.connection = connection
        return service, cursor, connection, activity_log

    def test_facility_properties_are_encapsulated(self):
        facility = Facility(name="Lab")
        facility.location = "City"
        self.assertEqual("Lab", facility.name)
        self.assertEqual("City", facility.location)

    def test_activity_record_derives_year_from_activity_date(self):
        record = ActivityRecord(activity_date=date(2024, 7, 9))
        self.assertEqual(2024, record.activity_year)

    def test_activity_record_accepts_iso_activity_date(self):
        record = ActivityRecord(activity_date="2024-10-12")
        self.assertEqual(date(2024, 10, 12), record.activity_date)
        self.assertEqual(2024, record.activity_year)

    def test_co2e_uses_decimal_quantity_and_factor(self):
        result = CarbonESGServiceImpl.calculate_co2e(
            Decimal("100"), Decimal("0.42"))
        self.assertEqual(Decimal("42.00"), result)

    def test_co2e_converts_float_inputs_without_float_math(self):
        result = CarbonESGServiceImpl.calculate_co2e(0.1, 0.2)
        self.assertEqual(Decimal("0.02"), result)
        self.assertIsInstance(result, Decimal)

    def test_activity_uses_factor_matching_activity_date_year(self):
        service, cursor, connection, activity_log = self.make_service([
            (Decimal("0.39"),), (57,)
        ])
        record = ActivityRecord(
            facility_id=4, activity_type_id=1, activity_date=date(2024, 11, 3),
            quantity=Decimal("100"), submitted_by="analyst")

        record_id = service.log_activity(record)

        self.assertEqual(57, record_id)
        self.assertEqual(date(2024, 11, 3), record.activity_date)
        self.assertEqual(Decimal("39.00"), record.co2e)
        self.assertEqual("Draft", record.status)
        self.assertEqual((1, 2024), cursor.calls[0][1])
        self.assertIn("activity_date", cursor.calls[1][0])
        self.assertEqual(date(2024, 11, 3), cursor.calls[1][1][2])
        self.assertEqual(1, connection.commits)
        self.assertEqual("LOG_ACTIVITY", activity_log.entries[0][0])

    def test_activity_can_use_legacy_year_as_january_first(self):
        service, cursor, _, _ = self.make_service([
            (Decimal("0.4"),), (58,)
        ])
        record = ActivityRecord(
            facility_id=1, activity_type_id=1, activity_year=2023,
            quantity=Decimal("2"), submitted_by="analyst")

        service.log_activity(record)

        self.assertEqual((1, 2023), cursor.calls[0][1])
        self.assertEqual(date(2023, 1, 1), cursor.calls[1][1][2])

    def test_activity_without_date_or_year_is_rejected(self):
        service, _, connection, _ = self.make_service()
        record = ActivityRecord(facility_id=1, activity_type_id=1)
        with self.assertRaises(ValidationException):
            service.log_activity(record)
        self.assertEqual(1, connection.rollbacks)

    def test_missing_yearly_factor_is_rejected_without_inserting(self):
        service, cursor, connection, _ = self.make_service([None])
        record = ActivityRecord(
            facility_id=1, activity_type_id=1, activity_date=date(2025, 1, 1),
            quantity=Decimal("10"), submitted_by="analyst")
        with self.assertRaises(EmissionFactorException):
            service.log_activity(record)
        self.assertEqual(1, len(cursor.calls))
        self.assertEqual(1, connection.rollbacks)

    def test_submit_changes_draft_to_submitted_and_logs(self):
        service, cursor, connection, activity_log = self.make_service([
            ("analyst1", "Draft")
        ])

        service.submit_activity(13, "analyst1")

        self.assertIn("SET status = 'Submitted'", cursor.calls[1][0])
        self.assertEqual(1, connection.commits)
        self.assertEqual(
            ("SUBMIT_ACTIVITY", 13, "analyst1",
             {"previous_status": "Draft", "new_status": "Submitted"}),
            activity_log.entries[0])

    def test_only_submitter_can_submit_record(self):
        service, cursor, connection, activity_log = self.make_service([
            ("analyst1", "Draft")
        ])
        with self.assertRaises(VerificationException):
            service.submit_activity(13, "analyst2")
        self.assertEqual(1, len(cursor.calls))
        self.assertEqual(1, connection.rollbacks)
        self.assertEqual([], activity_log.entries)

    def test_only_draft_record_can_be_submitted(self):
        service, cursor, connection, _ = self.make_service([
            ("analyst1", "Submitted")
        ])
        with self.assertRaises(VerificationException):
            service.submit_activity(13, "analyst1")
        self.assertEqual(1, len(cursor.calls))
        self.assertEqual(1, connection.rollbacks)

    def test_submitting_missing_record_raises_not_found(self):
        service, _, _, _ = self.make_service([None])
        with self.assertRaises(RecordNotFoundException):
            service.submit_activity(999, "analyst1")

    def test_verifier_cannot_verify_own_record(self):
        service, cursor, connection, _ = self.make_service([
            ("analyst1", "Submitted")
        ])
        with self.assertRaises(VerificationException):
            service.verify_activity(13, "analyst1")
        self.assertEqual(1, len(cursor.calls))
        self.assertEqual(1, connection.rollbacks)

    def test_different_person_verifies_submitted_record(self):
        service, cursor, connection, activity_log = self.make_service([
            ("analyst1", "Submitted")
        ])

        service.verify_activity(13, "verifier1")

        self.assertIn("SET status = 'Verified'", cursor.calls[1][0])
        self.assertEqual(("verifier1", 13), cursor.calls[1][1])
        self.assertEqual(1, connection.commits)
        self.assertEqual("VERIFY_ACTIVITY", activity_log.entries[0][0])

    def test_complete_draft_submit_verify_workflow(self):
        service, cursor, connection, activity_log = self.make_service([
            ("analyst1", "Draft"),
            ("analyst1", "Submitted"),
        ])

        service.submit_activity(13, "analyst1")
        service.verify_activity(13, "verifier1")

        self.assertIn("SET status = 'Submitted'", cursor.calls[1][0])
        self.assertIn("SET status = 'Verified'", cursor.calls[3][0])
        self.assertEqual(2, connection.commits)
        self.assertEqual(
            ["SUBMIT_ACTIVITY", "VERIFY_ACTIVITY"],
            [entry[0] for entry in activity_log.entries])

    def test_draft_record_cannot_be_verified(self):
        service, cursor, connection, _ = self.make_service([
            ("analyst1", "Draft")
        ])
        with self.assertRaises(VerificationException):
            service.verify_activity(13, "verifier1")
        self.assertEqual(1, len(cursor.calls))
        self.assertEqual(1, connection.rollbacks)

    def test_verified_record_cannot_be_verified_twice(self):
        service, cursor, connection, _ = self.make_service([
            ("analyst1", "Verified")
        ])
        with self.assertRaises(VerificationException):
            service.verify_activity(13, "verifier1")
        self.assertEqual(1, len(cursor.calls))
        self.assertEqual(1, connection.rollbacks)

    def test_verifying_missing_record_raises_not_found(self):
        service, _, _, _ = self.make_service([None])
        with self.assertRaises(RecordNotFoundException):
            service.verify_activity(999, "verifier1")

    def test_target_rejects_baseline_not_before_target(self):
        service, _, _, _ = self.make_service()
        target = ReductionTarget(
            facility_id=1, baseline_year=2025, target_year=2025)
        with self.assertRaises(TargetException):
            service.add_target(target)

    def test_target_accepts_baseline_before_target(self):
        service, cursor, connection, _ = self.make_service([(24,)])
        target = ReductionTarget(
            facility_id=1, baseline_year=2023, target_year=2025,
            baseline_co2e=Decimal("120"), target_co2e=Decimal("96"))

        self.assertEqual(24, service.add_target(target))
        self.assertEqual(1, connection.commits)
        self.assertIn("INSERT INTO ReductionTarget", cursor.calls[0][0])

    def test_r1_groups_by_activity_date_quarter_and_verified_only(self):
        service, cursor, _, _ = self.make_service()
        service.get_report_r1()
        query = cursor.calls[0][0].upper()
        self.assertIn("DATEPART(QUARTER, AR.ACTIVITY_DATE)", query)
        self.assertIn("YEAR(AR.ACTIVITY_DATE)", query)
        self.assertIn("AR.STATUS = 'VERIFIED'", query)
        self.assertNotIn("SUBMITTED_DATE", query)

    def test_r2_uses_verified_activity_date_year(self):
        service, cursor, _, _ = self.make_service()
        service.get_report_r2()
        query = cursor.calls[0][0].upper()
        self.assertIn("YEAR(AR.ACTIVITY_DATE)", query)
        self.assertIn("AR.STATUS='VERIFIED'", query)

    def test_r3_returns_top_five_verified_sources_query(self):
        service, cursor, _, _ = self.make_service()
        service.get_report_r3()
        query = cursor.calls[0][0].upper()
        self.assertIn("TOP 5", query)
        self.assertIn("AR.STATUS='VERIFIED'", query)

    def test_read_int_rejects_empty_input(self):
        from unittest.mock import patch
        with patch("builtins.input", return_value=""):
            with self.assertRaises(ValidationException):
                MainModule._read_int("Number: ")

    def test_read_date_rejects_invalid_format(self):
        from unittest.mock import patch
        with patch("builtins.input", return_value="not-a-date"):
            with self.assertRaises(ValidationException):
                MainModule._read_date("Date: ")

    def test_read_date_accepts_iso_format(self):
        from unittest.mock import patch
        with patch("builtins.input", return_value="2024-02-29"):
            self.assertEqual(date(2024, 2, 29), MainModule._read_date("Date: "))


if __name__ == "__main__":
    unittest.main()
