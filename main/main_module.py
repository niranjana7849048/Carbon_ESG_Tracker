from decimal import Decimal, InvalidOperation

from dao.carbon_esg_service_impl import CarbonESGServiceImpl
from dao.activity_log_dao import ActivityLogDAO
from entity.facility import Facility
from entity.activity_type import ActivityType
from entity.emission_factor import EmissionFactor
from entity.activity_record import ActivityRecord
from entity.reduction_target import ReductionTarget
from entity.initiative import Initiative
from exception.exceptions import CarbonESGException, ValidationException

class MainModule:
    def __init__(self, service=None, activity_log=None):
        self._activity_log = activity_log or ActivityLogDAO()
        self._service = service or CarbonESGServiceImpl(self._activity_log)

    @staticmethod
    def _read_int(prompt):
        try:
            value = input(prompt).strip()
            if not value:
                raise ValidationException("Value cannot be empty.")
            return int(value)
        except (ValueError, ValidationException) as exc:
            raise ValidationException("Please enter a valid whole number.") from exc

    @staticmethod
    def _read_decimal(prompt):
        try:
            value = input(prompt).strip()
            if not value:
                raise ValidationException("Value cannot be empty.")
            number = Decimal(value)
            if number < 0:
                raise ValidationException("Value cannot be negative.")
            return number
        except (InvalidOperation, ValidationException) as exc:
            if isinstance(exc, ValidationException):
                raise
            raise ValidationException("Please enter a valid decimal number.") from exc

    @staticmethod
    def _read_text(prompt):
        value = input(prompt).strip()
        if not value:
            raise ValidationException("Value cannot be empty.")
        return value

    def _add_facility(self):
        facility = Facility(
            name=self._read_text("Facility name: "),
            location=self._read_text("Location: "),
            facility_type=self._read_text("Facility type: "))
        print("Facility ID:", self._service.add_facility(facility))

    def _add_activity_type(self):
        activity_type = ActivityType(
            name=self._read_text("Activity type name: "),
            unit=self._read_text("Unit: "),
            category=self._read_text("Category: "))
        print("Activity type ID:", self._service.add_activity_type(activity_type))

    def _add_emission_factor(self):
        emission_factor = EmissionFactor(
            activity_type_id=self._read_int("Activity type ID: "),
            factor_year=self._read_int("Factor year: "),
            factor_value=self._read_decimal("Factor value: "),
            source=self._read_text("Source: "))
        print("Emission factor ID:", self._service.add_emission_factor(emission_factor))

    def _log_activity(self):
        record = ActivityRecord(
            facility_id=self._read_int("Facility ID: "),
            activity_type_id=self._read_int("Activity type ID: "),
            activity_year=self._read_int("Activity year: "),
            quantity=self._read_decimal("Quantity: "),
            submitted_by=self._read_text("Submitted by: "))
        print("Activity record ID:", self._service.log_activity(record))
        print("Calculated CO2e:", record.co2e)

    def _add_target(self):
        target = ReductionTarget(
            facility_id=self._read_int("Facility ID: "),
            baseline_year=self._read_int("Baseline year: "),
            target_year=self._read_int("Target year: "),
            baseline_co2e=self._read_decimal("Baseline CO2e: "),
            target_co2e=self._read_decimal("Target CO2e: "))
        print("Target ID:", self._service.add_target(target))

    def _add_initiative(self):
        initiative = Initiative(
            name=self._read_text("Initiative name: "),
            description=self._read_text("Description: "),
            start_year=self._read_int("Start year: "),
            end_year=self._read_int("End year: "),
            estimated_reduction=self._read_decimal("Estimated reduction: "),
            status="Planned")
        ids_text = self._read_text("Facility IDs (comma separated): ")
        try:
            facility_ids = [int(item.strip()) for item in ids_text.split(",") if item.strip()]
            if not facility_ids:
                raise ValueError
        except ValueError as exc:
            raise ValidationException("Facility IDs must be comma-separated integers.") from exc
        print("Initiative ID:", self._service.add_initiative(initiative, facility_ids))

    def _verify_activity(self):
        record_id = self._read_int("Activity record ID: ")
        verifier = self._read_text("Verifier name: ")
        self._service.verify_activity(record_id, verifier)
        print("Activity record verified.")

    def _show_report(self, name, rows):
        print(f"\n{name}")
        if not rows:
            print("No verified records found.")
            return
        for row in rows:
            print(" | ".join(str(value) for value in row))

    def _show_activity_log(self):
        record_id = self._read_int("Record ID to find (or 0 for all): ")
        if record_id:
            documents = self._activity_log.find_by_record_id(record_id)
        else:
            documents = self._activity_log.find_by_date_range(
                __import__("datetime").datetime(2000, 1, 1),
                __import__("datetime").datetime.now())
        for document in documents:
            print(document)
        print("Counts by operation:")
        for row in self._activity_log.count_by_operation():
            print(row["_id"], row["count"])

    def run(self):
        while True:
            print("\n=== Carbon Footprint and ESG Reporting Tracker ===")
            print("1. Add facility")
            print("2. Add activity type")
            print("3. Add emission factor")
            print("4. Log activity")
            print("5. Add reduction target")
            print("6. Add initiative")
            print("7. Verify activity")
            print("8. R1 Emissions per facility per quarter")
            print("9. R2 Progress against targets")
            print("10. R3 Five biggest emission sources")
            print("11. Activity log")
            print("0. Exit")
            try:
                choice = input("Choose an option: ").strip()
                if choice == "0": break
                if choice == "1": self._add_facility()
                elif choice == "2": self._add_activity_type()
                elif choice == "3": self._add_emission_factor()
                elif choice == "4": self._log_activity()
                elif choice == "5": self._add_target()
                elif choice == "6": self._add_initiative()
                elif choice == "7": self._verify_activity()
                elif choice == "8": self._show_report("R1", self._service.get_report_r1())
                elif choice == "9": self._show_report("R2", self._service.get_report_r2())
                elif choice == "10": self._show_report("R3", self._service.get_report_r3())
                elif choice == "11": self._show_activity_log()
                else: print("Invalid menu option.")
            except CarbonESGException as exc:
                print("Application error:", exc)
            except Exception as exc:
                print("Unexpected error:", exc)
        print("Goodbye.")

def main():
    MainModule().run()

if __name__ == "__main__":
    main()
