from pymongo import MongoClient
from util.property_reader import PropertyReader

class MongoConnection:
    @staticmethod
    def get_database():
        settings = PropertyReader().read()
        client = MongoClient(settings["mongodb.uri"])
        return client[settings["mongodb.database"]]
