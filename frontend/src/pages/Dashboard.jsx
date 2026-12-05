import React, { useState, useEffect } from 'react';
import { Search, Trash2, ShieldCheck, ShieldAlert, AlertTriangle, ChevronDown, ChevronUp } from 'lucide-react';
import { analyzeUrl, getStatistics } from '../services/api';
import StatsCards from '../components/StatsCards';
import Charts from '../components/Charts';

export default function Dashboard() {
  const [url, setUrl] = useState('');
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [stats, setStats] = useState(null);
  const [showFeatures, setShowFeatures] = useState(false);

  useEffect(() => {
    loadStats();
  }, []);

  const loadStats = async () => {
    try {
      const data = await getStatistics();
      setStats(data);
    } catch (err) {
      console.error('Failed to load stats:', err);
    }
  };

  const handleAnalyze = async (e) => {
    e.preventDefault();
    if (!url.trim()) {
      setError('Please enter a URL');
      return;
    }

    setLoading(true);
    setError('');
    setResult(null);
    setShowFeatures(false);

    try {
      const data = await analyzeUrl(url.trim());
      setResult(data);
      await loadStats();
    } catch (err) {
      setError(err.response?.data?.detail || err.message || 'Analysis failed');
    } finally {
      setLoading(false);
    }
  };

  const handleClear = () => {
    setUrl('');
    setResult(null);
    setError('');
    setShowFeatures(false);
  };

  const getPredictionClass = (prediction) => {
    if (prediction === 'Legitimate') return 'legitimate';
    if (prediction === 'Suspicious') return 'suspicious';
    return 'phishing';
  };

  const getRiskClass = (riskLevel) => riskLevel.toLowerCase();

  return (
    <div>
      <h1 className="page-title">AI Phishing & Malicious URL Detection</h1>
      <p className="page-subtitle">
        Enter a URL to analyze it using our trained ML model. Real-time detection with explainable AI.
      </p>

      <section className="analyzer-section">
        <div className="analyzer-card">
          <form onSubmit={handleAnalyze}>
            <div className="url-input-group">
              <input
                type="text"
                className="url-input"
                placeholder="Enter URL to analyze (e.g., https://example.com)"
                value={url}
                onChange={(e) => setUrl(e.target.value)}
                disabled={loading}
              />
              <button type="submit" className="btn btn-primary" disabled={loading}>
                <Search size={18} />
                {loading ? 'Analyzing...' : 'Analyze URL'}
              </button>
              <button type="button" className="btn btn-secondary" onClick={handleClear}>
                <Trash2 size={18} />
                Clear
              </button>
            </div>
          </form>

          {error && <div className="error-message">⚠️ {error}</div>}

          {loading && (
            <div className="loading">
              <div className="spinner"></div>
              <p>Analyzing URL...</p>
            </div>
          )}

          {result && !loading && (
            <div className={`result-card ${getPredictionClass(result.prediction)}`}>
              <div className="result-header">
                <div>
                  <h2 style={{ fontSize: '1.5rem', marginBottom: '0.5rem' }}>Analysis Result</h2>
                  <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem', wordBreak: 'break-all' }}>
                    {result.url}
                  </p>
                </div>
                <div className={`prediction-badge ${getPredictionClass(result.prediction)}`}>
                  {result.prediction === 'Legitimate' && <ShieldCheck size={20} />}
                  {result.prediction === 'Suspicious' && <AlertTriangle size={20} />}
                  {result.prediction === 'Phishing/Malicious' && <ShieldAlert size={20} />}
                  {result.prediction}
                </div>
              </div>

              <div className="result-metrics">
                <div className="metric">
                  <div className="metric-label">Risk Score</div>
                  <div className="metric-value">{result.risk_score}/100</div>
                </div>
                <div className="metric">
                  <div className="metric-label">Confidence</div>
                  <div className="metric-value">{(result.confidence * 100).toFixed(1)}%</div>
                </div>
                <div className="metric">
                  <div className="metric-label">Risk Level</div>
                  <div className="metric-value">{result.risk_level}</div>
                </div>
              </div>

              <div className="risk-bar-container">
                <div className="risk-bar">
                  <div
                    className={`risk-bar-fill ${getRiskClass(result.risk_level)}`}
                    style={{ width: `${result.risk_score}%` }}
                  ></div>
                </div>
              </div>

              <div style={{ marginTop: '1.5rem' }}>
                <h3 style={{ fontSize: '1.1rem', marginBottom: '0.75rem' }}>🔍 Why this classification?</h3>
                <ul className="reasons-list">
                  {result.reasons.map((reason, idx) => (
                    <li key={idx} className="reason-item">{reason}</li>
                  ))}
                </ul>
              </div>

              <div style={{ marginTop: '1.5rem' }}>
                <button className="btn btn-secondary" onClick={() => setShowFeatures(!showFeatures)}>
                  {showFeatures ? <ChevronUp size={18} /> : <ChevronDown size={18} />}
                  {showFeatures ? 'Hide' : 'Show'} Extracted Features ({Object.keys(result.features).length})
                </button>

                {showFeatures && result.features && (
                  <div className="features-grid">
                    {Object.entries(result.features).map(([key, value]) => (
                      <div key={key} className="feature-item">
                        <span className="feature-name">{key}</span>
                        <span className="feature-value">
                          {typeof value === 'number' ? value.toFixed(2) : String(value)}
                        </span>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          )}
        </div>
      </section>

      {stats && <StatsCards stats={stats} />}
      {stats && <Charts stats={stats} />}
    </div>
  );
}