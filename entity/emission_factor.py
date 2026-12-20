from decimal import Decimal

class EmissionFactor:
    def __init__(self, emission_factor_id=None, activity_type_id=None, factor_year=None,
                 factor_value=Decimal("0"), source=""):
        self._emission_factor_id = emission_factor_id
        self._activity_type_id = activity_type_id
        self._factor_year = factor_year
        self._factor_value = factor_value
        self._source = source

    @property
    def emission_factor_id(self): return self._emission_factor_id
    @emission_factor_id.setter
    def emission_factor_id(self, value): self._emission_factor_id = value
    @property
    def activity_type_id(self): return self._activity_type_id
    @activity_type_id.setter
    def activity_type_id(self, value): self._activity_type_id = value
    @property
    def factor_year(self): return self._factor_year
    @factor_year.setter
    def factor_year(self, value): self._factor_year = value
    @property
    def factor_value(self): return self._factor_value
    @factor_value.setter
    def factor_value(self, value): self._factor_value = value
    @property
    def source(self): return self._source
    @source.setter
    def source(self, value): self._source = value
