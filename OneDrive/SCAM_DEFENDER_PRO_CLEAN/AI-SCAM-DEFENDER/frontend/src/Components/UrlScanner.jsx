import React, { useState } from 'react';
import Button from './Button';
import { apiRequest } from '../api/client';
import './Dashboard.css';

export default function UrlScanner() {
  const [url, setUrl] = useState('');
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleScan = async () => {
    if (!url.trim()) {
      setError('Please enter a URL to scan');
      return;
    }

    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const response = await apiRequest('/scan/url', {
        method: 'POST',
        body: JSON.stringify({ url: url.trim() })
      });

      setResult(response);
    } catch (err) {
      setError(err.message || 'Failed to scan URL');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="scanner">
      <h2>URL Scanner</h2>
      <div className="scanner-input">
        <input
          type="text"
          value={url}
          onChange={(e) => setUrl(e.target.value)}
          placeholder="Enter URL to scan"
          disabled={loading}
          onKeyPress={(e) => e.key === 'Enter' && handleScan()}
        />
        <Button onClick={handleScan} disabled={loading}>
          {loading ? 'Scanning...' : 'Scan'}
        </Button>
      </div>
      
      {error && (
        <div className="error-message">
          ⚠️ {error}
        </div>
      )}
      
      {result && (
        <div className={`result ${result.verdict === 'SAFE' ? 'safe' : 'unsafe'}`}>
          <h3>
            {result.verdict === 'SAFE' ? '✅ Safe' : '⚠️ Malicious'}
          </h3>
          <div className="result-details">
            <p><strong>Risk Score:</strong> {result.risk_score}%</p>
            <p><strong>Confidence:</strong> {(result.confidence * 100).toFixed(1)}%</p>
            <p><strong>Model:</strong> {result.details.model}</p>
            {result.details.suspicious_indicators && result.details.suspicious_indicators.length > 0 && (
              <div>
                <strong>Suspicious Indicators:</strong>
                <ul>
                  {result.details.suspicious_indicators.map((indicator, index) => (
                    <li key={index}>{indicator}</li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}