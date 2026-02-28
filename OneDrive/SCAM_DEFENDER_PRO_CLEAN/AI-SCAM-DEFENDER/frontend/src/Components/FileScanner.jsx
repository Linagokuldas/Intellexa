import React, { useState } from 'react';
import Button from './Button';
import { apiRequest } from '../api/client';
import './Dashboard.css';

function FileScanner() {
  const [file, setFile] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [useSandbox, setUseSandbox] = useState(false);

  const analyzeFile = async () => {
    if (!file) {
      setError('Please select a file to scan');
      return;
    }

    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const formData = new FormData();
      formData.append('file', file);
      if (useSandbox) {
        formData.append('use_sandbox', 'true');
      }

      const response = await fetch('/api/scan/file', {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const result = await response.json();
      setResult(result);
    } catch (err) {
      setError(err.message || 'Failed to analyze file');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="scanner-container">
      <h2>File Scanner</h2>
      
      <div className="scanner-input">
        <input
          type="file"
          onChange={(e) => setFile(e.target.files[0])}
          disabled={loading}
        />
        {file && (
          <div className="file-info">
            <p><strong>Selected:</strong> {file.name}</p>
            <p><strong>Size:</strong> {(file.size / 1024).toFixed(2)} KB</p>
          </div>
        )}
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

      <Button onClick={analyzeFile} disabled={!file || loading}>
        {loading ? 'Analyzing...' : 'Scan File'}
      </Button>

      {error && (
        <div className="error-message">
          ⚠️ {error}
        </div>
      )}

      {result && (
        <div className={`result ${result.verdict === 'GOODWARE' ? 'safe' : 'danger'}`}>
          <h3>
            {result.verdict === 'GOODWARE' ? '✅ Safe' : '⚠️ Malware'}
          </h3>
          <div className="result-details">
            <p><strong>File:</strong> {result.input_excerpt}</p>
            <p><strong>Risk Score:</strong> {result.risk_score}%</p>
            <p><strong>Confidence:</strong> {(result.confidence * 100).toFixed(1)}%</p>
            {result.details.xgboost_probability && (
              <p><strong>XGBoost Probability:</strong> {(result.details.xgboost_probability * 100).toFixed(1)}%</p>
            )}
            {result.details.random_forest_probability && (
              <p><strong>Random Forest Probability:</strong> {(result.details.random_forest_probability * 100).toFixed(1)}%</p>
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

export default FileScanner;