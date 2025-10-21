import sys
sys.path.append('backend')
from backend.utils.db_helper import db_helper

print('Testing DB connection...')
try:
    stats = db_helper.get_summary_stats()
    print('DB connected successfully')
    print('Total records:', stats['total_records'])
except Exception as e:
    print('DB error:', e)
