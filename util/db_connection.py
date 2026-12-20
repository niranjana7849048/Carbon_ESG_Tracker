import pyodbc
from util.property_reader import PropertyReader

class DBConnection:
    _connection = None

    @classmethod
    def get_connection(cls):
        if cls._connection is None:
            cls._connection = pyodbc.connect(PropertyReader().get_connection_string())
        return cls._connection
