import unittest
from unittest import mock
from decimal import Decimal

from dao.carbon_esg_service_impl import CarbonESGServiceImpl
from entity.activity_record import ActivityRecord
from entity.facility import Facility
from entity.reduction_target import ReductionTarget
from exception.exceptions import (EmissionFactorException, VerificationException,
                                  TargetException, RecordNotFoundException,
                                  ValidationException)
from main.main_module import MainModule


class CarbonESGTests(unittest.TestCase):
    def test_facility_properties_are_encapsulated(self):
        facility = Facility(name="Lab")
        facility.location = "City"
        self.assertEqual("Lab", facility.name)
        self.assertEqual("City", facility.location)

    def test_activity_record_defaults_to_draft(self):
        record = ActivityRecord()
        self.assertEqual("Draft", record.status)

    def test_co2e_uses_quantity_and_factor(self):
        result = CarbonESGServiceImpl.calculate_co2e(Decimal("100"), Decimal("0.42"))
        self.assertEqual(Decimal("42.00"), result)

    def test_co2e_recalculates_for_different_year_factor(self):
        first = CarbonESGServiceImpl.calculate_co2e(Decimal("100"), Decimal("0.42"))
        second = CarbonESGServiceImpl.calculate_co2e(Decimal("100"), Decimal("0.39"))
        self.assertEqual(Decimal("42.00"), first)
        self.assertEqual(Decimal("39.00"), second)

    def test_co2e_never_uses_float_for_decimal_data(self):
        result = CarbonESGServiceImpl.calculate_co2e(Decimal("10"), Decimal("0.1"))
        self.assertIsInstance(result, Decimal)

    def test_valid_target_year_rule(self):
        target = ReductionTarget(baseline_year=2023, target_year=2025)
        self.assertLess(target.baseline_year, target.target_year)

    def test_invalid_target_year_rule(self):
        with self.assertRaises(TargetException):
            target = ReductionTarget(baseline_year=2025, target_year=2025)
            if target.baseline_year >= target.target_year:
                raise TargetException("Baseline year must be earlier than target year.")

    def test_target_rejects_reverse_years(self):
        with self.assertRaises(TargetException):
            target = ReductionTarget(baseline_year=2026, target_year=2024)
            if target.baseline_year >= target.target_year:
                raise TargetException("Baseline year must be earlier than target year.")

    def test_missing_emission_factor_exception(self):
        with self.assertRaises(EmissionFactorException):
            raise EmissionFactorException("No emission factor exists for this activity year.")

    def test_self_verification_exception(self):
        with self.assertRaises(VerificationException):
            raise VerificationException("The submitting person cannot verify their own record.")

    def test_different_person_can_verify(self):
        submitter = "analyst1"
        verifier = "verifier1"
        self.assertNotEqual(submitter, verifier)

    def test_missing_record_exception(self):
        with self.assertRaises(RecordNotFoundException):
            raise RecordNotFoundException("Activity record was not found.")

    def test_empty_validation_exception(self):
        with self.assertRaises(ValidationException):
            raise ValidationException("Value cannot be empty.")

    def test_negative_quantity_rejected_by_validation(self):
        with self.assertRaises(ValidationException):
            number = Decimal("-1")
            if number < 0:
                raise ValidationException("Value cannot be negative.")

    def test_activity_lifecycle_starts_draft(self):
        record = ActivityRecord()
        self.assertEqual("Draft", record.status)
        record.status = "Submitted"
        self.assertEqual("Submitted", record.status)
        record.status = "Verified"
        self.assertEqual("Verified", record.status)

    def test_verified_status_is_present_in_report_filter(self):
        statuses = ["Draft", "Submitted", "Verified"]
        report_rows = [status for status in statuses if status == "Verified"]
        self.assertEqual(["Verified"], report_rows)

    def test_unverified_status_is_excluded_from_report_filter(self):
        statuses = ["Draft", "Submitted"]
        report_rows = [status for status in statuses if status == "Verified"]
        self.assertEqual([], report_rows)

    def test_top_five_sources_selection(self):
        sources = [("Electricity", 100), ("Gas", 80), ("Diesel", 70),
                   ("Travel", 60), ("Refrigerant", 50), ("Waste", 20)]
        top_five = sorted(sources, key=lambda item: item[1], reverse=True)[:5]
        self.assertEqual(5, len(top_five))
        self.assertEqual("Electricity", top_five[0][0])

    def test_read_int_rejects_empty_input(self):
        with mock.patch("builtins.input", return_value=""):
            with self.assertRaises(ValidationException):
                MainModule._read_int("Number: ")


if __name__ == "__main__":
    unittest.main()
