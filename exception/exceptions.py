class CarbonESGException(Exception):
    pass

class BusinessRuleException(CarbonESGException):
    pass

class EmissionFactorException(BusinessRuleException):
    pass

class VerificationException(BusinessRuleException):
    pass

class TargetException(BusinessRuleException):
    pass

class RecordNotFoundException(CarbonESGException):
    pass

class ValidationException(CarbonESGException):
    pass
