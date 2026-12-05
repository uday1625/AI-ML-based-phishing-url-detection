import React, { useState, useEffect } from 'react';
import { History, RefreshCw } from 'lucide-react';
import { getHistory, clearHistory } from '../services/api';
import HistoryTable from '../components/HistoryTable';

export default function HistoryPage() {
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    loadHistory();
  }, []);

  const loadHistory = async () => {
    setLoading(true);
    setError('');
    try {
      const data = await getHistory(0, 100);
      setHistory(data);
    } catch (err) {
      setError('Failed to load history');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleClear = async () => {
    if (!window.confirm('Are you sure you want to clear all history?')) return;
    try {
      await clearHistory();
      setHistory([]);
    } catch (err) {
      setError('Failed to clear history');
    }
  };

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.5rem' }}>
        <h1 className="page-title">Scan History</h1>
        <button className="btn btn-secondary" onClick={loadHistory}>
          <RefreshCw size={18} /> Refresh
        </button>
      </div>
      <p className="page-subtitle">View all your previous URL scans and their results.</p>

      {error && <div className="error-message">⚠️ {error}</div>}

      {loading ? (
        <div className="loading">
          <div className="spinner"></div>
          <p>Loading history...</p>
        </div>
      ) : (
        <HistoryTable history={history} onClear={handleClear} />
      )}
    </div>
  );
}