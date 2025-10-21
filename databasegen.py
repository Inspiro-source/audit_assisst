import pandas as pd
import random
from faker import Faker
from datetime import datetime, timedelta
from pymongo import MongoClient

# =============== CONFIGURATION ==================
NUM_RECORDS = 1000000  # change to any number you like
DB_NAME = "netsuite_audit_db"
COLLECTION_NAME = "audit_logs"

# 👉 Replace this with your MongoDB connection string
MONGO_URI = "mongodb://localhost:27017"  # or your Atlas URI
# =================================================

# Initialize Faker and MongoDB
fake = Faker()
client = MongoClient(MONGO_URI)
db = client[DB_NAME]
collection = db[COLLECTION_NAME]

# Optional: Clear old data before inserting new
collection.delete_many({})
print(f"🧹 Cleared existing records in '{COLLECTION_NAME}' collection.")

record_types = ["Invoice", "Journal Entry", "Vendor Bill", "Purchase Order"]
fields = ["Amount", "Status", "DueDate", "CustomerName"]
contexts = ["USER_INTERFACE", "WEB_SERVICE", "SCRIPT", "IMPORT", "WORKFLOW"]
statuses = ["Pending Approval", "Approved", "Paid", "Cancelled"]

records = []

for _ in range(NUM_RECORDS):
    record_type = random.choice(record_types)
    field = random.choice(fields)

    # Context-aware value generation
    if field == "Amount":
        old_value = fake.pyfloat(left_digits=5, right_digits=2, positive=True, min_value=500, max_value=50000)
        new_value = round(old_value + random.uniform(-500, 5000), 2)
    elif field == "Status":
        old_value = random.choice(statuses)
        new_value = random.choice([s for s in statuses if s != old_value])
    elif field == "DueDate":
        old_value = (datetime.now() - timedelta(days=random.randint(20, 90))).strftime("%Y-%m-%d")
        new_value = (datetime.now() + timedelta(days=random.randint(1, 60))).strftime("%Y-%m-%d")
    else:  # CustomerName
        old_value = fake.name()
        new_value = fake.name()

    record = {
        "recordType": record_type,
        "recordId": fake.uuid4()[:8],
        "field": field,
        "oldValue": old_value,
        "newValue": new_value,
        "createdBy": fake.name(),
        "context": random.choice(contexts),
        "createdDate": (datetime.now() - timedelta(days=random.randint(1, 365))).strftime("%Y-%m-%d %H:%M:%S"),
        "ipAddress": fake.ipv4(),
        "location": fake.city(),
        "department": random.choice(["Finance", "Operations", "Procurement", "HR"]),
        "actionType": random.choice(["EDIT", "CREATE", "DELETE"])
    }

    records.append(record)

# Insert all records in one go
result = collection.insert_many(records)
print(f"✅ Inserted {len(result.inserted_ids)} mock audit records into MongoDB.")

# Optional: Convert to DataFrame for quick look
df = pd.DataFrame(records)
print(df.head(5))
