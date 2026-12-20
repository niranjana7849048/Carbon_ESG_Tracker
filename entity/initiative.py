from decimal import Decimal

class Initiative:
    def __init__(self, initiative_id=None, name="", description="", start_year=None,
                 end_year=None, estimated_reduction=Decimal("0"), status="Planned"):
        self._initiative_id = initiative_id
        self._name = name
        self._description = description
        self._start_year = start_year
        self._end_year = end_year
        self._estimated_reduction = estimated_reduction
        self._status = status

    @property
    def initiative_id(self): return self._initiative_id
    @initiative_id.setter
    def initiative_id(self, value): self._initiative_id = value
    @property
    def name(self): return self._name
    @name.setter
    def name(self, value): self._name = value
    @property
    def description(self): return self._description
    @description.setter
    def description(self, value): self._description = value
    @property
    def start_year(self): return self._start_year
    @start_year.setter
    def start_year(self, value): self._start_year = value
    @property
    def end_year(self): return self._end_year
    @end_year.setter
    def end_year(self, value): self._end_year = value
    @property
    def estimated_reduction(self): return self._estimated_reduction
    @estimated_reduction.setter
    def estimated_reduction(self, value): self._estimated_reduction = value
    @property
    def status(self): return self._status
    @status.setter
    def status(self, value): self._status = value
