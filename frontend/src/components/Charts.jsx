import React from 'react';
import { PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

export default function Charts({ stats }) {
  const predictionData = [
    { name: 'Safe', value: stats.safe_urls, color: '#10b981' },
    { name: 'Suspicious', value: stats.suspicious_urls, color: '#f59e0b' },
    { name: 'Malicious', value: stats.malicious_urls, color: '#ef4444' },
  ].filter(d => d.value > 0);

  const riskData = [
    { name: 'Low', value: Math.round(stats.safe_urls * 0.8), color: '#10b981' },
    { name: 'Medium', value: stats.suspicious_urls, color: '#f59e0b' },
    { name: 'High', value: Math.round(stats.malicious_urls * 0.6), color: '#f97316' },
    { name: 'Critical', value: Math.round(stats.malicious_urls * 0.4), color: '#ef4444' },
  ].filter(d => d.value > 0);

  return (
    <div className="charts-grid">
      <div className="chart-container">
        <h3 className="card-title">Prediction Distribution</h3>
        {predictionData.length > 0 ? (
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie
                data={predictionData}
                cx="50%"
                cy="50%"
                labelLine={false}
                label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
                outerRadius={100}
                fill="#8884d8"
                dataKey="value"
              >
                {predictionData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.color} />
                ))}
              </Pie>
              <Tooltip />
              <Legend />
            </PieChart>
          </ResponsiveContainer>
        ) : (
          <div className="empty-state"><p>No data available. Analyze some URLs to see statistics.</p></div>
        )}
      </div>

      <div className="chart-container">
        <h3 className="card-title">Risk Level Distribution</h3>
        {riskData.length > 0 ? (
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={riskData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#2a3158" />
              <XAxis dataKey="name" stroke="#8b92b3" />
              <YAxis stroke="#8b92b3" />
              <Tooltip contentStyle={{ backgroundColor: '#1a1f3a', border: '1px solid #2a3158', borderRadius: '8px' }} />
              <Legend />
              <Bar dataKey="value" name="Count">
                {riskData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.color} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        ) : (
          <div className="empty-state"><p>No data available. Analyze some URLs to see statistics.</p></div>
        )}
      </div>
    </div>
  );
}