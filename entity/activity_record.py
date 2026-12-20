from datetime import date
from decimal import Decimal

class ActivityRecord:
    def __init__(self, activity_record_id=None, facility_id=None, activity_type_id=None,
                 activity_year=None, quantity=Decimal("0"), co2e=Decimal("0"),
                 status="Draft", submitted_by="", submitted_date=None,
                 activity_date=None):
        self._activity_record_id = activity_record_id
        self._facility_id = facility_id
        self._activity_type_id = activity_type_id
        self._activity_year = activity_year
        self._activity_date = None
        if activity_date is not None:
            self.activity_date = activity_date
        self._quantity = quantity
        self._co2e = co2e
        self._status = status
        self._submitted_by = submitted_by
        self._submitted_date = submitted_date

    @property
    def activity_record_id(self): return self._activity_record_id
    @activity_record_id.setter
    def activity_record_id(self, value): self._activity_record_id = value
    @property
    def facility_id(self): return self._facility_id
    @facility_id.setter
    def facility_id(self, value): self._facility_id = value
    @property
    def activity_type_id(self): return self._activity_type_id
    @activity_type_id.setter
    def activity_type_id(self, value): self._activity_type_id = value
    @property
    def activity_year(self): return self._activity_year
    @activity_year.setter
    def activity_year(self, value): self._activity_year = value
    @property
    def activity_date(self): return self._activity_date
    @activity_date.setter
    def activity_date(self, value):
        if isinstance(value, str):
            value = date.fromisoformat(value)
        self._activity_date = value
        self._activity_year = value.year if value else None
    @property
    def quantity(self): return self._quantity
    @quantity.setter
    def quantity(self, value): self._quantity = value
    @property
    def co2e(self): return self._co2e
    @co2e.setter
    def co2e(self, value): self._co2e = value
    @property
    def status(self): return self._status
    @status.setter
    def status(self, value): self._status = value
    @property
    def submitted_by(self): return self._submitted_by
    @submitted_by.setter
    def submitted_by(self, value): self._submitted_by = value
    @property
    def submitted_date(self): return self._submitted_date
    @submitted_date.setter
    def submitted_date(self, value): self._submitted_date = value
