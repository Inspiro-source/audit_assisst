import sys
sys.path.append('backend')
from backend.utils.db_helper import db_helper

print('Testing DB connection...')
try:
    records = db_helper.get_all_records(5)
    print('DB connected successfully')
    print('Sample records:', len(records))
    if records:
        print('First record:', records[0])
except Exception as e:
    print('DB error:', e)
