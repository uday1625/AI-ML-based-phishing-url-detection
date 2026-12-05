import React from 'react';
import { Activity, ShieldCheck, AlertTriangle, ShieldAlert, TrendingUp } from 'lucide-react';

export default function StatsCards({ stats }) {
  const cards = [
    { label: 'Total Scans', value: stats.total_scans, icon: Activity, className: 'total' },
    { label: 'Safe URLs', value: stats.safe_urls, icon: ShieldCheck, className: 'safe' },
    { label: 'Suspicious', value: stats.suspicious_urls, icon: AlertTriangle, className: 'suspicious' },
    { label: 'Malicious', value: stats.malicious_urls, icon: ShieldAlert, className: 'malicious' },
    { label: 'Avg Risk Score', value: stats.average_risk_score.toFixed(1), icon: TrendingUp, className: 'avg' },
  ];

  return (
    <div className="stats-grid">
      {cards.map((card, idx) => (
        <div key={idx} className="stat-card">
          <div className={`stat-icon ${card.className}`}>
            <card.icon size={24} />
          </div>
          <div className="stat-value">{card.value}</div>
          <div className="stat-label">{card.label}</div>
        </div>
      ))}
    </div>
  );
}