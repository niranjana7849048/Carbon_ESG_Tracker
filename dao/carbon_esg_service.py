from abc import ABC, abstractmethod

class CarbonESGService(ABC):
    @abstractmethod
    def add_facility(self, facility): pass
    @abstractmethod
    def add_activity_type(self, activity_type): pass
    @abstractmethod
    def add_emission_factor(self, emission_factor): pass
    @abstractmethod
    def log_activity(self, activity_record): pass
    @abstractmethod
    def submit_activity(self, activity_record_id, submitter): pass
    @abstractmethod
    def add_target(self, target): pass
    @abstractmethod
    def add_initiative(self, initiative, facility_ids): pass
    @abstractmethod
    def verify_activity(self, activity_record_id, verifier): pass
    @abstractmethod
    def get_report_r1(self): pass
    @abstractmethod
    def get_report_r2(self): pass
    @abstractmethod
    def get_report_r3(self): pass
