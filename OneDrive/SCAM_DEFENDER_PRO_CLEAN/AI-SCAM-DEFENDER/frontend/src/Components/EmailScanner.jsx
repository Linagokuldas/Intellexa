import React, { useState } from 'react';
import Button from './Button';
import { apiRequest } from '../api/client';
import './Dashboard.css';

function EmailScanner() {
  const [subject, setSubject] = useState('');
  const [message, setMessage] = useState('');
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [useSandbox, setUseSandbox] = useState(false);

  const analyzeEmail = async () => {
    if (!subject.trim() && !message.trim()) {
      setError('Please enter subject or message content');
      return;
    }

    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const response = await apiRequest('/scan/email', {
        method: 'POST',
        body: JSON.stringify({ 
          subject: subject.trim(),
          message: message.trim(),
          use_sandbox: useSandbox
        })
      });

      setResult(response);
    } catch (err) {
      setError(err.message || 'Failed to analyze email');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="scanner-container">
      <h2>Email Scanner</h2>
      
      <div className="scanner-input">
        <input
          type="text"
          value={subject}
          onChange={(e) => setSubject(e.target.value)}
          placeholder="Email Subject"
          disabled={loading}
        />
        <textarea
          value={message}
          onChange={(e) => setMessage(e.target.value)}
          placeholder="Email Message Content"
          disabled={loading}
          rows={6}
        />
      </div>

      <div className="scanner-options">
        <label>
          <input
            type="checkbox"
            checked={useSandbox}
            onChange={(e) => setUseSandbox(e.target.checked)}
            disabled={loading}
          />
          Enable Sandbox Analysis (Advanced)
        </label>
      </div>

      <Button onClick={analyzeEmail} disabled={loading}>
        {loading ? 'Analyzing...' : 'Scan Email'}
      </Button>

      {error && (
        <div className="error-message">
          ⚠️ {error}
        </div>
      )}

      {result && (
        <div className={`result ${result.verdict === 'HAM' ? 'safe' : 'danger'}`}>
          <h3>
            {result.verdict === 'HAM' ? '✅ Safe' : '⚠️ Dangerous'}
          </h3>
          <div className="result-details">
            <p><strong>Risk Score:</strong> {result.risk_score}%</p>
            <p><strong>Confidence:</strong> {(result.confidence * 100).toFixed(1)}%</p>
            <p><strong>Model:</strong> {result.details.source}</p>
            {result.details.spam_probability && (
              <p><strong>Spam Probability:</strong> {(result.details.spam_probability * 100).toFixed(1)}%</p>
            )}
            {result.sandbox_analysis && (
              <div>
                <strong>Sandbox Analysis:</strong>
                <p>Verdict: {result.sandbox_analysis.verdict}</p>
                <p>Risk Score: {result.sandbox_analysis.risk_score}%</p>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}

export default EmailScanner;