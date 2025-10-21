import { FileText, Activity, Calendar } from 'lucide-react';

function Dashboard({ summary }) {
  if (!summary) {
    return (
      <div style={{ textAlign: 'center', padding: '40px', color: '#718096' }}>
        <Activity size={48} style={{ margin: '0 auto 16px', opacity: 0.5 }} />
        <p>Loading summary statistics...</p>
      </div>
    );
  }

  const recordTypes = summary.record_type_distribution || [];

  return (
    <div>
      <h2 style={{ fontSize: '24px', fontWeight: '700', marginBottom: '24px', color: '#1a202c' }}>
        Overview
      </h2>

      {/* Stats Cards */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))',
        gap: '20px',
        marginBottom: '30px'
      }}>
        <StatCard
          icon={<FileText size={24} />}
          title="Total Records"
          value={summary.total_records?.toLocaleString() || '0'}
          color="#667eea"
        />
        <StatCard
          icon={<Activity size={24} />}
          title="Record Types"
          value={recordTypes.length}
          color="#48bb78"
        />
        <StatCard
          icon={<Calendar size={24} />}
          title="Date Range"
          value={summary.date_range?.oldest ? 
            `${new Date(summary.date_range.oldest).toLocaleDateString()} - ${new Date(summary.date_range.newest).toLocaleDateString()}` 
            : 'N/A'}
          color="#ed8936"
          small={true}
        />
      </div>

      {/* Record Type Distribution */}
      <div style={{
        background: '#f7fafc',
        padding: '24px',
        borderRadius: '8px',
        border: '1px solid #e2e8f0'
      }}>
        <h3 style={{ fontSize: '18px', fontWeight: '600', marginBottom: '20px', color: '#2d3748' }}>
          Record Type Distribution
        </h3>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
          {recordTypes.map((type, idx) => (
            <div key={idx}>
              <div style={{
                display: 'flex',
                justifyContent: 'space-between',
                marginBottom: '8px',
                fontSize: '14px'
              }}>
                <span style={{ fontWeight: '500', color: '#4a5568' }}>{type._id}</span>
                <span style={{ color: '#718096' }}>{type.count} records</span>
              </div>
              <div style={{
                height: '8px',
                background: '#e2e8f0',
                borderRadius: '4px',
                overflow: 'hidden'
              }}>
                <div style={{
                  height: '100%',
                  background: `hsl(${idx * 60}, 70%, 60%)`,
                  width: `${(type.count / summary.total_records) * 100}%`,
                  transition: 'width 0.3s'
                }} />
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Quick Tips */}
      <div style={{
        marginTop: '30px',
        background: '#ebf8ff',
        padding: '20px',
        borderRadius: '8px',
        border: '1px solid #90cdf4'
      }}>
        <h3 style={{ fontSize: '16px', fontWeight: '600', marginBottom: '12px', color: '#2c5282' }}>
          💡 Quick Tips
        </h3>
        <ul style={{ color: '#2d3748', lineHeight: '1.8', paddingLeft: '20px' }}>
          <li>Use natural language to query your audit logs</li>
          <li>Ask about specific time periods: "last 30 days", "this quarter", etc.</li>
          <li>Request anomaly detection: "find anomalies in journal entries"</li>
          <li>Filter by record type: "show all invoices" or "vendor bills"</li>
        </ul>
      </div>
    </div>
  );
}

function StatCard({ icon, title, value, color, small = false }) {
  return (
    <div style={{
      background: 'white',
      padding: '20px',
      borderRadius: '8px',
      border: '1px solid #e2e8f0',
      boxShadow: '0 1px 3px rgba(0,0,0,0.1)'
    }}>
      <div style={{
        display: 'flex',
        alignItems: 'center',
        gap: '12px',
        marginBottom: '12px'
      }}>
        <div style={{ color: color }}>
          {icon}
        </div>
        <h4 style={{ fontSize: '14px', color: '#718096', fontWeight: '500' }}>
          {title}
        </h4>
      </div>
      <p style={{
        fontSize: small ? '16px' : '28px',
        fontWeight: '700',
        color: '#1a202c'
      }}>
        {value}
      </p>
    </div>
  );
}

export default Dashboard;