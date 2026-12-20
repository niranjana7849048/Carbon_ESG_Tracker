from configparser import ConfigParser
from pathlib import Path

class PropertyReader:
    def __init__(self, filename="db.properties"):
        self._filename = str(Path(__file__).resolve().parent.parent / filename)

    def read(self):
        with open(self._filename, "r", encoding="utf-8") as stream:
            content = "[settings]\n" + stream.read()
        parser = ConfigParser()
        parser.read_string(content)
        return dict(parser["settings"])

    def get_connection_string(self):
        settings = self.read()
        return (
            f"DRIVER={{ODBC Driver 18 for SQL Server}};"
            f"SERVER={settings['sql.server']},{settings['sql.port']};"
            f"DATABASE={settings['sql.database']};"
            f"UID={settings['sql.username']};PWD={settings['sql.password']};"
            "Encrypt=yes;TrustServerCertificate=yes;"
        )
