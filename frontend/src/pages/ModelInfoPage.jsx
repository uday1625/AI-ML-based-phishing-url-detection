import React, { useState, useEffect } from 'react';
import { Brain, AlertCircle } from 'lucide-react';
import { getModelInfo } from '../services/api';

export default function ModelInfoPage() {
  const [modelInfo, setModelInfo] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    loadModelInfo();
  }, []);

  const loadModelInfo = async () => {
    setLoading(true);
    setError('');
    try {
      const data = await getModelInfo();
      setModelInfo(data);
    } catch (err) {
      setError('Failed to load model information. Make sure the backend is running and model is trained.');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="loading">
        <div className="spinner"></div>
        <p>Loading model information...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div>
        <h1 className="page-title">Model Information</h1>
        <div className="error-message">
          <AlertCircle size={20} /> {error}
        </div>
      </div>
    );
  }

  if (!modelInfo) return null;

  const metrics = [
    { label: 'Accuracy', value: (modelInfo.accuracy * 100).toFixed(2) + '%' },
    { label: 'Precision', value: (modelInfo.precision * 100).toFixed(2) + '%' },
    { label: 'Recall', value: (modelInfo.recall * 100).toFixed(2) + '%' },
    { label: 'F1-Score', value: (modelInfo.f1_score * 100).toFixed(2) + '%' },
    { label: 'ROC-AUC', value: (modelInfo.roc_auc * 100).toFixed(2) + '%' },
  ];

  const matrix = modelInfo.confusion_matrix;

  return (
    <div>
      <h1 className="page-title">Model Performance</h1>
      <p className="page-subtitle">ML model trained on 61,657 real URLs using Random Forest algorithm.</p>

      <div className="card" style={{ marginBottom: '2rem' }}>
        <div className="card-header">
          <h2 className="card-title" style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <Brain size={24} color="var(--accent-cyan)" />
            {modelInfo.model_name}
          </h2>
        </div>
        <p style={{ color: 'var(--text-secondary)' }}>
          Primary classification model selected based on highest F1-score among Logistic Regression, 
          Decision Tree, and Random Forest candidates.
        </p>
      </div>

      <div className="metrics-grid">
        {metrics.map((metric, idx) => (
          <div key={idx} className="metric-card">
            <div className="metric-label" style={{ fontSize: '0.9rem', marginBottom: '0.5rem' }}>{metric.label}</div>
            <div className="metric-value">{metric.value}</div>
          </div>
        ))}
      </div>

      <div className="card">
        <div className="card-header">
          <h3 className="card-title">Confusion Matrix</h3>
        </div>
        <p style={{ color: 'var(--text-secondary)', marginBottom: '1rem', fontSize: '0.9rem' }}>
          Shows model prediction accuracy on test dataset.
        </p>
        <div className="confusion-matrix">
          <div className="matrix-cell tn">
            <div className="matrix-label">True Negative (Legitimate)</div>
            <div className="matrix-value">{matrix[0][0]}</div>
          </div>
          <div className="matrix-cell fp">
            <div className="matrix-label">False Positive</div>
            <div className="matrix-value">{matrix[0][1]}</div>
          </div>
          <div className="matrix-cell fn">
            <div className="matrix-label">False Negative</div>
            <div className="matrix-value">{matrix[1][0]}</div>
          </div>
          <div className="matrix-cell tp">
            <div className="matrix-label">True Positive (Malicious)</div>
            <div className="matrix-value">{matrix[1][1]}</div>
          </div>
        </div>
      </div>

      <div className="card" style={{ marginTop: '2rem', borderColor: 'var(--warning)' }}>
        <div style={{ display: 'flex', gap: '0.75rem', alignItems: 'flex-start' }}>
          <AlertCircle size={24} color="var(--warning)" style={{ flexShrink: 0 }} />
          <div>
            <h4 style={{ marginBottom: '0.5rem', color: 'var(--warning)' }}>Important Disclaimer</h4>
            <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>
              These metrics are based on the dataset used for training/testing and do not guarantee 
              real-world detection performance. The model should be used as an auxiliary tool, not as the 
              sole determinant of URL safety. Always exercise caution when clicking unknown links.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}