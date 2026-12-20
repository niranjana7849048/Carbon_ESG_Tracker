class InitiativeFacility:
    def __init__(self, initiative_id=None, facility_id=None):
        self._initiative_id = initiative_id
        self._facility_id = facility_id

    @property
    def initiative_id(self): return self._initiative_id
    @initiative_id.setter
    def initiative_id(self, value): self._initiative_id = value
    @property
    def facility_id(self): return self._facility_id
    @facility_id.setter
    def facility_id(self, value): self._facility_id = value
