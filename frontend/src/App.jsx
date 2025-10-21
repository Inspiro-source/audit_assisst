import { useState, useEffect } from 'react';
import axios from 'axios';
import { Search, AlertCircle, TrendingUp, FileText, Database } from 'lucide-react';
import Dashboard from './components/Dashboard';
import RecordTable from './components/RecordTable';
import Charts from './components/Charts';

const API_BASE = 'http://localhost:8000';

function App() {
  const [query, setQuery] = useState('');
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState(null);
  const [summary, setSummary] = useState(null);
  const [error, setError] = useState(null);
  const [activeTab, setActiveTab] = useState('query');

  useEffect(() => {
    fetchSummary();
  }, []);

  const fetchSummary = async () => {
    try {
      const response = await axios.get(`${API_BASE}/summary`);
      setSummary(response.data);
    } catch (err) {
      console.error('Failed to fetch summary:', err);
    }
  };

  const handleQuery = async (e) => {
    e.preventDefault();
    if (!query.trim()) return;

    setLoading(true);
    setError(null);

    try {
      const response = await axios.post(`${API_BASE}/query`, {
        query: query
      });
      setResults(response.data);
      setActiveTab('results');
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to process query');
      console.error('Query error:', err);
    } finally {
      setLoading(false);
    }
  };

  const exampleQueries = [
    "Show all invoices pending approval this quarter",
    "Find anomalies in journal entries",
    "Show vendor bills from last 30 days",
    "List all purchase orders with large amounts"
  ];

  return (
    <div style={{ minHeight: '100vh', padding: '20px' }}>
      <div style={{ maxWidth: '1400px', margin: '0 auto' }}>
        {/* Header */}
        <div style={{
          background: 'white',
          borderRadius: '12px',
          padding: '30px',
          marginBottom: '20px',
          boxShadow: '0 4px 6px rgba(0,0,0,0.1)'
        }}>
          <h1 style={{
            fontSize: '32px',
            fontWeight: 'bold',
            color: '#1a202c',
            marginBottom: '10px',
            display: 'flex',
            alignItems: 'center',
            gap: '12px'
          }}>
            <Database size={36} color="#667eea" />
            NetSuite Audit Assistant
          </h1>
          <p style={{ color: '#718096', fontSize: '16px' }}>
            AI-powered audit log analysis with natural language queries
          </p>
        </div>

        {/* Query Input */}
        <div style={{
          background: 'white',
          borderRadius: '12px',
          padding: '30px',
          marginBottom: '20px',
          boxShadow: '0 4px 6px rgba(0,0,0,0.1)'
        }}>
          <form onSubmit={handleQuery}>
            <div style={{ position: 'relative' }}>
              <input
                type="text"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Ask anything about your audit logs... e.g., 'Show all invoices pending approval this quarter'"
                style={{
                  width: '100%',
                  padding: '16px 50px 16px 20px',
                  fontSize: '16px',
                  border: '2px solid #e2e8f0',
                  borderRadius: '8px',
                  outline: 'none',
                  transition: 'border-color 0.2s'
                }}
                onFocus={(e) => e.target.style.borderColor = '#667eea'}
                onBlur={(e) => e.target.style.borderColor = '#e2e8f0'}
              />
              <button
                type="submit"
                disabled={loading}
                style={{
                  position: 'absolute',
                  right: '10px',
                  top: '50%',
                  transform: 'translateY(-50%)',
                  background: loading ? '#cbd5e0' : '#667eea',
                  color: 'white',
                  border: 'none',
                  borderRadius: '6px',
                  padding: '10px 20px',
                  cursor: loading ? 'not-allowed' : 'pointer',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '8px',
                  fontWeight: '600',
                  transition: 'background 0.2s'
                }}
                onMouseEnter={(e) => !loading && (e.target.style.background = '#5a67d8')}
                onMouseLeave={(e) => !loading && (e.target.style.background = '#667eea')}
              >
                <Search size={18} />
                {loading ? 'Searching...' : 'Search'}
              </button>
            </div>
          </form>

          {/* Example Queries */}
          <div style={{ marginTop: '20px' }}>
            <p style={{ fontSize: '14px', color: '#718096', marginBottom: '10px', fontWeight: '600' }}>
              Try these examples:
            </p>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '10px' }}>
              {exampleQueries.map((ex, idx) => (
                <button
                  key={idx}
                  onClick={() => setQuery(ex)}
                  style={{
                    padding: '8px 16px',
                    background: '#f7fafc',
                    border: '1px solid #e2e8f0',
                    borderRadius: '20px',
                    fontSize: '13px',
                    color: '#4a5568',
                    cursor: 'pointer',
                    transition: 'all 0.2s'
                  }}
                  onMouseEnter={(e) => {
                    e.target.style.background = '#edf2f7';
                    e.target.style.borderColor = '#667eea';
                  }}
                  onMouseLeave={(e) => {
                    e.target.style.background = '#f7fafc';
                    e.target.style.borderColor = '#e2e8f0';
                  }}
                >
                  {ex}
                </button>
              ))}
            </div>
          </div>

          {/* Error Display */}
          {error && (
            <div style={{
              marginTop: '20px',
              padding: '16px',
              background: '#fff5f5',
              border: '1px solid #fc8181',
              borderRadius: '8px',
              display: 'flex',
              alignItems: 'center',
              gap: '12px',
              color: '#c53030'
            }}>
              <AlertCircle size={20} />
              <span>{error}</span>
            </div>
          )}
        </div>

        {/* Tabs */}
        <div style={{
          background: 'white',
          borderRadius: '12px',
          marginBottom: '20px',
          boxShadow: '0 4px 6px rgba(0,0,0,0.1)',
          overflow: 'hidden'
        }}>
          <div style={{ display: 'flex', borderBottom: '2px solid #e2e8f0' }}>
            <button
              onClick={() => setActiveTab('query')}
              style={{
                flex: 1,
                padding: '16px',
                background: activeTab === 'query' ? '#667eea' : 'transparent',
                color: activeTab === 'query' ? 'white' : '#4a5568',
                border: 'none',
                cursor: 'pointer',
                fontWeight: '600',
                fontSize: '15px',
                transition: 'all 0.2s'
              }}
            >
              <FileText size={18} style={{ display: 'inline', marginRight: '8px', verticalAlign: 'middle' }} />
              Dashboard
            </button>
            <button
              onClick={() => setActiveTab('results')}
              style={{
                flex: 1,
                padding: '16px',
                background: activeTab === 'results' ? '#667eea' : 'transparent',
                color: activeTab === 'results' ? 'white' : '#4a5568',
                border: 'none',
                cursor: 'pointer',
                fontWeight: '600',
                fontSize: '15px',
                transition: 'all 0.2s'
              }}
            >
              <TrendingUp size={18} style={{ display: 'inline', marginRight: '8px', verticalAlign: 'middle' }} />
              Results
            </button>
          </div>

          {/* Tab Content */}
          <div style={{ padding: '30px' }}>
            {activeTab === 'query' && (
              <Dashboard summary={summary} />
            )}

            {activeTab === 'results' && results && (
              <div>
                {/* Summary Section */}
                <div style={{
                  background: '#f7fafc',
                  padding: '20px',
                  borderRadius: '8px',
                  marginBottom: '20px',
                  border: '1px solid #e2e8f0'
                }}>
                  <h3 style={{ fontSize: '18px', fontWeight: '600', marginBottom: '12px', color: '#2d3748' }}>
                    Summary
                  </h3>
                  <p style={{ color: '#4a5568', lineHeight: '1.6' }}>{results.summary}</p>
                </div>

                {/* Query Interpretation */}
                <div style={{
                  background: '#fffaf0',
                  padding: '16px',
                  borderRadius: '8px',
                  marginBottom: '20px',
                  border: '1px solid #fbd38d'
                }}>
                  <h4 style={{ fontSize: '14px', fontWeight: '600', marginBottom: '8px', color: '#744210' }}>
                    Query Interpretation:
                  </h4>
                  <pre style={{
                    fontSize: '12px',
                    color: '#744210',
                    background: 'white',
                    padding: '12px',
                    borderRadius: '4px',
                    overflow: 'auto'
                  }}>
                    {results.query_interpretation}
                  </pre>
                </div>

                {/* Anomalies */}
                {results.anomalies && results.anomalies.length > 0 && (
                  <div style={{
                    background: '#fff5f5',
                    padding: '20px',
                    borderRadius: '8px',
                    marginBottom: '20px',
                    border: '1px solid #fc8181'
                  }}>
                    <h3 style={{
                      fontSize: '18px',
                      fontWeight: '600',
                      marginBottom: '12px',
                      color: '#c53030',
                      display: 'flex',
                      alignItems: 'center',
                      gap: '8px'
                    }}>
                      <AlertCircle size={20} />
                      Detected Anomalies ({results.anomalies.length})
                    </h3>
                    <RecordTable records={results.anomalies} showAnomalies={true} />
                  </div>
                )}

                {/* Results Table */}
                <div>
                  <h3 style={{ fontSize: '18px', fontWeight: '600', marginBottom: '16px', color: '#2d3748' }}>
                    Records ({results.results.length})
                  </h3>
                  <RecordTable records={results.results} />
                </div>

                {/* Charts */}
                {results.results.length > 0 && (
                  <div style={{ marginTop: '30px' }}>
                    <Charts records={results.results} />
                  </div>
                )}
              </div>
            )}

            {activeTab === 'results' && !results && (
              <div style={{ textAlign: 'center', padding: '60px 20px', color: '#718096' }}>
                <Search size={48} style={{ margin: '0 auto 16px', opacity: 0.5 }} />
                <p style={{ fontSize: '18px' }}>No results yet. Try searching above!</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;