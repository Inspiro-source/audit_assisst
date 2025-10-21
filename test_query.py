import sys
sys.path.append('backend')
from backend.app import convert_nl_to_query, generate_summary
from backend.utils.db_helper import db_helper

print('Testing query processing...')

# Test NL conversion
query = "Show all invoices pending approval this quarter"
params = convert_nl_to_query(query)
print('Query params:', params)

# Test DB query
try:
    records = db_helper.execute_custom_query({}, limit=5)
    print('Records found:', len(records))
    if records:
        print('Sample record:', records[0])
except Exception as e:
    print('DB query error:', e)

# Test summary generation
if records:
    summary = generate_summary(records, query)
    print('Summary:', summary)
else:
    print('No records to summarize')
