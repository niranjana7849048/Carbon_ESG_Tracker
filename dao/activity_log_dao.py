from datetime import datetime, timezone

class ActivityLogDAO:
    def __init__(self, database=None):
        self._database = database
        self._collection = None

    def _get_collection(self):
        if self._collection is None:
            if self._database is not None:
                self._collection = self._database["activity_log"]
                return self._collection
            from util.mongo_connection import MongoConnection
            self._collection = MongoConnection.get_database()["activity_log"]
        return self._collection

    def insert(self, operation_name, record_id, performer, details):
        document = {
            "operation_name": operation_name,
            "record_id": record_id,
            "performer": performer,
            "date_time": datetime.now(timezone.utc),
            "details": details,
        }
        return self._get_collection().insert_one(document).inserted_id

    def find_by_record_id(self, record_id):
        return list(self._get_collection().find({"record_id": record_id}))

    def find_by_date_range(self, start, end):
        return list(self._get_collection().find({"date_time": {"$gte": start, "$lte": end}}))

    def count_by_operation(self):
        pipeline = [
            {"$group": {"_id": "$operation_name", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}},
        ]
        return list(self._get_collection().aggregate(pipeline))
