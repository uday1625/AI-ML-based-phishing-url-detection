import React from 'react';
import { Trash2, ShieldCheck, AlertTriangle, ShieldAlert } from 'lucide-react';

export default function HistoryTable({ history, onClear }) {
  const getPredictionIcon = (prediction) => {
    if (prediction === 'Legitimate') return <ShieldCheck size={16} color="#10b981" />;
    if (prediction === 'Suspicious') return <AlertTriangle size={16} color="#f59e0b" />;
    return <ShieldAlert size={16} color="#ef4444" />;
  };

  const getPredictionClass = (prediction) => {
    if (prediction === 'Legitimate') return 'legitimate';
    if (prediction === 'Suspicious') return 'suspicious';
    return 'phishing';
  };

  const formatDate = (dateString) => new Date(dateString).toLocaleString();

  if (!history || history.length === 0) {
    return <div className="empty-state"><p>No scan history yet. Analyze some URLs to see history.</p></div>;
  }

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
        <h3 className="card-title">Recent Scans</h3>
        <button className="btn btn-danger" onClick={onClear}>
          <Trash2 size={16} /> Clear History
        </button>
      </div>
      <div className="table-container">
        <table className="data-table">
          <thead>
            <tr>
              <th>URL</th>
              <th>Prediction</th>
              <th>Risk Score</th>
              <th>Confidence</th>
              <th>Risk Level</th>
              <th>Time</th>
            </tr>
          </thead>
          <tbody>
            {history.map((item) => (
              <tr key={item.id}>
                <td className="url-cell" title={item.url}>{item.url}</td>
                <td>
                  <span style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                    {getPredictionIcon(item.prediction)} {item.prediction}
                  </span>
                </td>
                <td>{item.risk_score}</td>
                <td>{(item.confidence * 100).toFixed(1)}%</td>
                <td>
                  <span className={`prediction-badge ${getPredictionClass(item.prediction)}`} style={{ fontSize: '0.8rem', padding: '0.25rem 0.5rem' }}>
                    {item.risk_level}
                  </span>
                </td>
                <td style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>{formatDate(item.scan_time)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}