from decimal import Decimal

class ReductionTarget:
    def __init__(self, target_id=None, facility_id=None, baseline_year=None, target_year=None,
                 baseline_co2e=Decimal("0"), target_co2e=Decimal("0")):
        self._target_id = target_id
        self._facility_id = facility_id
        self._baseline_year = baseline_year
        self._target_year = target_year
        self._baseline_co2e = baseline_co2e
        self._target_co2e = target_co2e

    @property
    def target_id(self): return self._target_id
    @target_id.setter
    def target_id(self, value): self._target_id = value
    @property
    def facility_id(self): return self._facility_id
    @facility_id.setter
    def facility_id(self, value): self._facility_id = value
    @property
    def baseline_year(self): return self._baseline_year
    @baseline_year.setter
    def baseline_year(self, value): self._baseline_year = value
    @property
    def target_year(self): return self._target_year
    @target_year.setter
    def target_year(self, value): self._target_year = value
    @property
    def baseline_co2e(self): return self._baseline_co2e
    @baseline_co2e.setter
    def baseline_co2e(self, value): self._baseline_co2e = value
    @property
    def target_co2e(self): return self._target_co2e
    @target_co2e.setter
    def target_co2e(self, value): self._target_co2e = value
