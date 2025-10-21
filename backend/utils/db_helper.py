from pymongo import MongoClient
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
import re
from config import config

class DatabaseHelper:
    def __init__(self):
        self.client = MongoClient(config.MONGODB_URI)
        self.db = self.client[config.DATABASE_NAME]
        self.collection = self.db[config.COLLECTION_NAME]
    
    def get_all_records(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get all audit records with a limit"""
        records = list(self.collection.find({}, {"_id": 0}).limit(limit))
        return records
    
    def query_by_record_type(self, record_type: str, limit: int = 100) -> List[Dict[str, Any]]:
        """Query records by type (Invoice, Journal Entry, etc.)"""
        query = {"recordType": {"$regex": record_type, "$options": "i"}}
        records = list(self.collection.find(query, {"_id": 0}).limit(limit))
        return records

    def query_by_status(self, status: str, limit: int = 100) -> List[Dict[str, Any]]:
        """Query records by status"""
        query = {
            "field": "Status",
            "newValue": {"$regex": status, "$options": "i"}
        }
        records = list(self.collection.find(query, {"_id": 0}).limit(limit))
        return records
    
    def query_by_date_range(self, start_date: str, end_date: str, limit: int = 100) -> List[Dict[str, Any]]:
        """Query records within a date range"""
        try:
            # Parse strings to datetime for proper comparison
            start = datetime.strptime(start_date, "%Y-%m-%d")
            end = datetime.strptime(end_date, "%Y-%m-%d")
            query = {
                "createdDate": {
                    "$gte": start.strftime("%Y-%m-%d %H:%M:%S"),
                    "$lte": end.strftime("%Y-%m-%d 23:59:59")
                }
            }
            records = list(self.collection.find(query, {"_id": 0}).limit(limit))
            return records
        except Exception as e:
            print(f"Date parsing error: {e}")
            return []
    
    def query_pending_approvals(self, days: int = 90, limit: int = 100) -> List[Dict[str, Any]]:
        """Get pending approval items"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        query = {
            "field": "Status",
            "createdDate": {
                "$gte": start_date.strftime("%Y-%m-%d %H:%M:%S"),
                "$lte": end_date.strftime("%Y-%m-%d %H:%M:%S")
            }
        }
        records = list(self.collection.find(query, {"_id": 0}).limit(limit))
        return records
    
    def query_by_amount_range(self, min_amount: float, max_amount: float, limit: int = 100) -> List[Dict[str, Any]]:
        """Query records by amount range"""
        query = {
            "field": "Amount",
            "$or": [
                {"oldValue": {"$gte": min_amount, "$lte": max_amount}},
                {"newValue": {"$gte": min_amount, "$lte": max_amount}}
            ]
        }
        records = list(self.collection.find(query, {"_id": 0}).limit(limit))
        return records
    
    def detect_anomalies(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Detect potential anomalies in the data"""
        anomalies = []
        
        # Find records with large amount changes (>50% difference)
        records = list(self.collection.find({"field": "Amount"}, {"_id": 0}).limit(limit * 2))
        
        for record in records:
            old_val = float(record.get("oldValue", 0))
            new_val = float(record.get("newValue", 0))
            
            if old_val > 0:
                change_percent = abs((new_val - old_val) / old_val) * 100
                if change_percent > 50:
                    record["anomaly_type"] = "Large Amount Change"
                    record["change_percent"] = round(change_percent, 2)
                    anomalies.append(record)
        
        return anomalies[:limit]
    
    def get_summary_stats(self) -> Dict[str, Any]:
        """Get summary statistics"""
        pipeline = [
            {
                "$group": {
                    "_id": "$recordType",
                    "count": {"$sum": 1}
                }
            }
        ]
        
        record_counts = list(self.collection.aggregate(pipeline))
        
        return {
            "total_records": self.collection.count_documents({}),
            "record_type_distribution": record_counts,
            "date_range": self._get_date_range()
        }
    
    def _get_date_range(self) -> Dict[str, str]:
        """Get the date range of records"""
        oldest = self.collection.find_one(sort=[("createdDate", 1)])
        newest = self.collection.find_one(sort=[("createdDate", -1)])
        
        return {
            "oldest": oldest.get("createdDate", "") if oldest else "",
            "newest": newest.get("createdDate", "") if newest else ""
        }
    
    def execute_custom_query(self, query: Dict[str, Any], limit: int = 100) -> List[Dict[str, Any]]:
        """Execute a custom MongoDB query"""
        try:
            records = list(self.collection.find(query, {"_id": 0}).limit(limit))
            return records
        except Exception as e:
            print(f"Error executing query: {e}")
            return []
    
    def close(self):
        """Close the database connection"""
        self.client.close()

# Create a singleton instance
db_helper = DatabaseHelper()