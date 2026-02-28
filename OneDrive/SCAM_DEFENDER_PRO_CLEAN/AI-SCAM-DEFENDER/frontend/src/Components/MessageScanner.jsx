import React, { useState } from 'react';
import Button from './Button';
import { apiRequest } from '../api/client';
import './Dashboard.css';

function MessageScanner() {
  const [message, setMessage] = useState('');
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const analyzeMessage = async () => {
    if (!message.trim()) {
      setError('Please enter a message to analyze');
      return;
    }

    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const response = await apiRequest('/scan/message', {
        method: 'POST',
        body: JSON.stringify({ message: message.trim() })
      });

      setResult(response);
    } catch (err) {
      setError(err.message || 'Failed to analyze message');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="scanner-container">
      <h2>Message Scanner</h2>
      
      <div className="scanner-input">
        <textarea
          value={message}
          onChange={(e) => setMessage(e.target.value)}
          placeholder="Enter SMS/text message to analyze"
          disabled={loading}
          rows={6}
          onKeyPress={(e) => e.key === 'Enter' && e.ctrlKey && analyzeMessage()}
        />
      </div>

      <Button onClick={analyzeMessage} disabled={loading}>
        {loading ? 'Analyzing...' : 'Scan Message'}
      </Button>

      {error && (
        <div className="error-message">
          ⚠️ {error}
        </div>
      )}

      {result && (
        <div className={`result ${result.verdict === 'SAFE' ? 'safe' : 'danger'}`}>
          <h3>
            {result.verdict === 'SAFE' ? '✅ Safe' : '⚠️ Scam'}
          </h3>
          <div className="result-details">
            <p><strong>Risk Score:</strong> {result.risk_score}%</p>
            <p><strong>Confidence:</strong> {(result.confidence * 100).toFixed(1)}%</p>
            <p><strong>Model:</strong> {result.details.model}</p>
            {result.details.scam_probability && (
              <p><strong>Scam Probability:</strong> {(result.details.scam_probability * 100).toFixed(1)}%</p>
            )}
            {result.details.class_probabilities && (
              <div>
                <strong>Class Probabilities:</strong>
                <ul>
                  {Object.entries(result.details.class_probabilities).map(([cls, prob]) => (
                    <li key={cls}>{cls}: {(prob * 100).toFixed(1)}%</li>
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

export default MessageScanner;