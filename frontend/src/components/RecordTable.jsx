function RecordTable({ records, showAnomalies = false }) {
  if (!records || records.length === 0) {
    return (
      <div style={{
        textAlign: 'center',
        padding: '40px',
        color: '#718096',
        background: '#f7fafc',
        borderRadius: '8px'
      }}>
        No records to display
      </div>
    );
  }

  return (
    <div style={{ overflowX: 'auto' }}>
      <table style={{
        width: '100%',
        borderCollapse: 'collapse',
        background: 'white',
        borderRadius: '8px',
        overflow: 'hidden',
        boxShadow: '0 1px 3px rgba(0,0,0,0.1)'
      }}>
        <thead>
          <tr style={{ background: '#f7fafc', borderBottom: '2px solid #e2e8f0' }}>
            <th style={headerStyle}>Record Type</th>
            <th style={headerStyle}>Record ID</th>
            <th style={headerStyle}>Field</th>
            <th style={headerStyle}>Old Value</th>
            <th style={headerStyle}>New Value</th>
            <th style={headerStyle}>Created By</th>
            <th style={headerStyle}>Date</th>
            {showAnomalies && <th style={headerStyle}>Anomaly</th>}
          </tr>
        </thead>
        <tbody>
          {records.map((record, idx) => (
            <tr
              key={idx}
              style={{
                borderBottom: '1px solid #e2e8f0',
                transition: 'background 0.2s'
              }}
              onMouseEnter={(e) => e.currentTarget.style.background = '#f7fafc'}
              onMouseLeave={(e) => e.currentTarget.style.background = 'white'}
            >
              <td style={cellStyle}>
                <span style={{
                  padding: '4px 12px',
                  background: getTypeColor(record.recordType),
                  borderRadius: '12px',
                  fontSize: '12px',
                  fontWeight: '600',
                  color: 'white'
                }}>
                  {record.recordType}
                </span>
              </td>
              <td style={cellStyle}>
                <code style={{
                  background: '#edf2f7',
                  padding: '2px 8px',
                  borderRadius: '4px',
                  fontSize: '12px',
                  color: '#2d3748'
                }}>
                  {record.recordId}
                </code>
              </td>
              <td style={cellStyle}>{record.field}</td>
              <td style={cellStyle}>
                {formatValue(record.oldValue, record.field)}
              </td>
              <td style={cellStyle}>
                {formatValue(record.newValue, record.field)}
              </td>
              <td style={cellStyle}>{record.createdBy}</td>
              <td style={cellStyle}>
                <span style={{ fontSize: '13px', color: '#718096' }}>
                  {new Date(record.createdDate).toLocaleString()}
                </span>
              </td>
              {showAnomalies && (
                <td style={cellStyle}>
                  {record.anomaly_type && (
                    <div style={{ fontSize: '12px' }}>
                      <div style={{ fontWeight: '600', color: '#c53030' }}>
                        {record.anomaly_type}
                      </div>
                      <div style={{ color: '#718096' }}>
                        {record.change_percent}% change
                      </div>
                    </div>
                  )}
                </td>
              )}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

const headerStyle = {
  padding: '12px 16px',
  textAlign: 'left',
  fontSize: '13px',
  fontWeight: '600',
  color: '#4a5568',
  textTransform: 'uppercase',
  letterSpacing: '0.5px'
};

const cellStyle = {
  padding: '12px 16px',
  fontSize: '14px',
  color: '#2d3748'
};

function getTypeColor(type) {
  const colors = {
    'Invoice': '#667eea',
    'Journal Entry': '#48bb78',
    'Vendor Bill': '#ed8936',
    'Purchase Order': '#9f7aea'
  };
  return colors[type] || '#718096';
}

function formatValue(value, field) {
  if (field === 'Amount') {
    return `$${Number(value).toLocaleString()}`;
  }
  return value;
}

export default RecordTable;