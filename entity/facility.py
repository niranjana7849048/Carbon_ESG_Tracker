class Facility:
    def __init__(self, facility_id=None, name="", location="", facility_type=""):
        self._facility_id = facility_id
        self._name = name
        self._location = location
        self._facility_type = facility_type

    @property
    def facility_id(self): return self._facility_id
    @facility_id.setter
    def facility_id(self, value): self._facility_id = value
    @property
    def name(self): return self._name
    @name.setter
    def name(self, value): self._name = value
    @property
    def location(self): return self._location
    @location.setter
    def location(self, value): self._location = value
    @property
    def facility_type(self): return self._facility_type
    @facility_type.setter
    def facility_type(self, value): self._facility_type = value
