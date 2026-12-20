class ActivityType:
    def __init__(self, activity_type_id=None, name="", unit="", category=""):
        self._activity_type_id = activity_type_id
        self._name = name
        self._unit = unit
        self._category = category

    @property
    def activity_type_id(self): return self._activity_type_id
    @activity_type_id.setter
    def activity_type_id(self, value): self._activity_type_id = value
    @property
    def name(self): return self._name
    @name.setter
    def name(self, value): self._name = value
    @property
    def unit(self): return self._unit
    @unit.setter
    def unit(self, value): self._unit = value
    @property
    def category(self): return self._category
    @category.setter
    def category(self, value): self._category = value
