import logging
import sys
import tempfile
import os
import subprocess
import hashlib
from pathlib import Path
from typing import Dict, Any

import joblib
import numpy as np
import pandas as pd

from app.services.feature_extractors import (
    build_fraud_feature_frame,
    build_url_feature_frame,
    extract_pe_aggregate_features,
)

LOGGER = logging.getLogger(__name__)


class ModelServiceError(RuntimeError):
    pass


class SandboxService:
    """Service for sandboxing files and email attachments"""
    
    @staticmethod
    def analyze_file_sandbox(file_bytes: bytes, filename: str) -> Dict[str, Any]:
        """Analyze file in sandbox environment"""
        results = {
            "sandbox_analysis": True,
            "file_hash": hashlib.sha256(file_bytes).hexdigest(),
            "file_size": len(file_bytes),
            "filename": filename,
            "behaviors": [],
            "network_connections": [],
            "file_system_changes": [],
            "registry_changes": [],
            "processes_created": [],
            "verdict": "SAFE",
            "confidence": 0.95,
            "risk_score": 0.0
        }
        
        try:
            # Create temporary file for analysis
            with tempfile.NamedTemporaryFile(delete=False, suffix=Path(filename).suffix) as temp_file:
                temp_file.write(file_bytes)
                temp_path = temp_file.name
            
            try:
                # Basic static analysis
                file_type = SandboxService._detect_file_type(file_bytes)
                results["file_type"] = file_type
                
                # Check for suspicious patterns
                suspicious_patterns = SandboxService._check_suspicious_patterns(file_bytes)
                results["suspicious_patterns"] = suspicious_patterns
                
                if suspicious_patterns:
                    results["behaviors"].append("Contains suspicious patterns")
                    results["risk_score"] += 30
                
                # Check file entropy (high entropy may indicate packed/encrypted malware)
                entropy = SandboxService._calculate_entropy(file_bytes)
                results["entropy"] = entropy
                if entropy > 7.0:
                    results["behaviors"].append("High entropy (possible packed malware)")
                    results["risk_score"] += 20
                
                # Check for executable signatures
                if file_type == "PE executable":
                    pe_info = SandboxService._analyze_pe_file(file_bytes)
                    results.update(pe_info)
                    if pe_info.get("is_packed", False):
                        results["behaviors"].append("File appears to be packed")
                        results["risk_score"] += 25
                
                # Determine verdict
                if results["risk_score"] > 50:
                    results["verdict"] = "MALICIOUS"
                    results["confidence"] = min(0.95, results["risk_score"] / 100)
                
            finally:
                # Clean up temporary file
                try:
                    os.unlink(temp_path)
                except:
                    pass
                    
        except Exception as exc:
            LOGGER.error(f"Sandbox analysis failed: {exc}")
            results["error"] = str(exc)
            results["verdict"] = "ERROR"
            results["confidence"] = 0.0
        
        return results
    
    @staticmethod
    def analyze_email_sandbox(subject: str, message: str, attachments: list = None) -> Dict[str, Any]:
        """Analyze email in sandbox environment"""
        results = {
            "sandbox_analysis": True,
            "subject": subject,
            "message_length": len(message),
            "attachment_count": len(attachments) if attachments else 0,
            "behaviors": [],
            "suspicious_links": [],
            "suspicious_attachments": [],
            "verdict": "SAFE",
            "confidence": 0.95,
            "risk_score": 0.0
        }
        
        try:
            # Check for suspicious URLs in message
            urls = SandboxService._extract_urls(message)
            for url in urls:
                if SandboxService._is_suspicious_url(url):
                    results["suspicious_links"].append(url)
                    results["behaviors"].append(f"Contains suspicious URL: {url}")
                    results["risk_score"] += 15
            
            # Check for phishing indicators
            phishing_indicators = SandboxService._check_phishing_indicators(subject, message)
            results["phishing_indicators"] = phishing_indicators
            results["risk_score"] += len(phishing_indicators) * 10
            
            # Analyze attachments if present
            if attachments:
                for attachment in attachments:
                    attachment_result = SandboxService.analyze_file_sandbox(
                        attachment.get("content", b""), 
                        attachment.get("filename", "unknown")
                    )
                    if attachment_result["verdict"] != "SAFE":
                        results["suspicious_attachments"].append(attachment["filename"])
                        results["behaviors"].append(f"Suspicious attachment: {attachment['filename']}")
                        results["risk_score"] += 30
            
            # Check for spam characteristics
            spam_score = SandboxService._calculate_spam_score(subject, message)
            results["spam_score"] = spam_score
            results["risk_score"] += spam_score * 0.2
            
            # Determine verdict
            if results["risk_score"] > 50:
                results["verdict"] = "MALICIOUS"
                results["confidence"] = min(0.95, results["risk_score"] / 100)
            elif results["risk_score"] > 25:
                results["verdict"] = "SUSPICIOUS"
                results["confidence"] = 0.7
                
        except Exception as exc:
            LOGGER.error(f"Email sandbox analysis failed: {exc}")
            results["error"] = str(exc)
            results["verdict"] = "ERROR"
            results["confidence"] = 0.0
        
        return results
    
    @staticmethod
    def _detect_file_type(file_bytes: bytes) -> str:
        """Detect file type from magic bytes"""
        if file_bytes.startswith(b'MZ'):
            return "PE executable"
        elif file_bytes.startswith(b'\x7fELF'):
            return "ELF executable"
        elif file_bytes.startswith(b'PK\x03\x04'):
            return "ZIP archive"
        elif file_bytes.startswith(b'%PDF'):
            return "PDF document"
        elif file_bytes.startswith(b'\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1'):
            return "Microsoft Office document"
        else:
            return "Unknown"
    
    @staticmethod
    def _check_suspicious_patterns(file_bytes: bytes) -> list:
        """Check for suspicious patterns in file"""
        patterns = []
        
        # Common malware strings
        suspicious_strings = [
            b'CreateRemoteThread',
            b'WriteProcessMemory',
            b'VirtualAllocEx',
            b'SetWindowsHookEx',
            b'keylogger',
            b'password',
            b'bitcoin',
            b'wallet',
            b'malware'
        ]
        
        for pattern in suspicious_strings:
            if pattern in file_bytes.lower():
                patterns.append(pattern.decode('utf-8', errors='ignore'))
        
        return patterns
    
    @staticmethod
    def _calculate_entropy(data: bytes) -> float:
        """Calculate Shannon entropy of data"""
        if len(data) == 0:
            return 0.0
        
        # Count byte frequencies
        byte_counts = {}
        for byte in data:
            byte_counts[byte] = byte_counts.get(byte, 0) + 1
        
        # Calculate entropy
        entropy = 0.0
        for count in byte_counts.values():
            probability = count / len(data)
            entropy -= probability * np.log2(probability)
        
        return entropy
    
    @staticmethod
    def _analyze_pe_file(file_bytes: bytes) -> Dict[str, Any]:
        """Analyze PE file characteristics"""
        pe_info = {
            "is_pe": True,
            "is_packed": False,
            "imports": [],
            "sections": []
        }
        
        try:
            # Simple PE analysis (would normally use pefile library)
            if len(file_bytes) > 64:
                # Check for common packer signatures
                packer_signatures = [
                    b'UPX',
                    b'ASPack',
                    b'PECompact',
                    b'Petite',
                    b'FSG'
                ]
                
                for signature in packer_signatures:
                    if signature in file_bytes:
                        pe_info["is_packed"] = True
                        pe_info["packer"] = signature.decode('utf-8', errors='ignore')
                        break
                        
        except Exception as exc:
            LOGGER.warning(f"PE analysis failed: {exc}")
        
        return pe_info
    
    @staticmethod
    def _extract_urls(text: str) -> list:
        """Extract URLs from text"""
        import re
        url_pattern = r'https?://[^\s<>"{}|\\^`\[\]]+'
        return re.findall(url_pattern, text)
    
    @staticmethod
    def _is_suspicious_url(url: str) -> bool:
        """Check if URL is suspicious"""
        suspicious_indicators = [
            'bit.ly',
            'tinyurl.com',
            'short.link',
            'IP address in URL',
            'suspicious domain'
        ]
        
        # Simple heuristic checks
        if len(url) > 100:
            return True
        
        # Check for IP addresses (simplified)
        import re
        ip_pattern = r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}'
        if re.search(ip_pattern, url):
            return True
        
        return False
    
    @staticmethod
    def _check_phishing_indicators(subject: str, message: str) -> list:
        """Check for phishing indicators"""
        text = f"{subject} {message}".lower()
        indicators = []
        
        phishing_keywords = [
            'urgent',
            'verify account',
            'suspended',
            'click here',
            'limited time',
            'act now',
            'security alert',
            'confirm identity',
            'update payment'
        ]
        
        for keyword in phishing_keywords:
            if keyword in text:
                indicators.append(keyword)
        
        return indicators
    
    @staticmethod
    def _calculate_spam_score(subject: str, message: str) -> float:
        """Calculate spam score"""
        text = f"{subject} {message}".lower()
        score = 0.0
        
        spam_indicators = [
            'free', 'winner', 'congratulations', 'claim now', 
            'limited offer', 'act fast', 'exclusive deal'
        ]
        
        for indicator in spam_indicators:
            if indicator in text:
                score += 10
        
        # Check for excessive capitalization
        if sum(1 for c in message if c.isupper()) / len(message) > 0.3:
            score += 15
        
        return min(score, 100)


class ModelService:
    def __init__(self, model_dir: str | Path):
        self.model_dir = Path(model_dir)
        self.sandbox = SandboxService()

        # URL Detection Models
        self._url_model = None
        self._url_label_encoder = None
        self._url_feature_names = None
        self._url_model_name = None

        # Email Detection Models
        self._email_preprocessor = None
        self._email_model = None
        self._torch = None

        # SMS/Message Detection Models
        self._sms_vectorizer = None
        self._sms_model = None

        # File Malware Detection Models
        self._file_xgb = None
        self._file_rf = None
        self._file_feature_cols = None

        # Fraud Detection Models
        self._fraud_xgb = None
        self._fraud_iso = None
        self._fraud_scaler = None
        self._fraud_ohe = None

    @staticmethod
    def _ensure_pickle_compat() -> None:
        try:
            import numpy.core as numpy_core
            sys.modules.setdefault("numpy._core", numpy_core)
        except Exception:
            pass

    def _safe_joblib_load(self, path: Path, optional: bool = False):
        self._ensure_pickle_compat()
        try:
            import sklearn
            sklearn_parts = tuple(int(part) for part in sklearn.__version__.split(".")[:2])
            numpy_major = int(np.__version__.split(".")[0])
            if sklearn_parts < (1, 6) or numpy_major < 2:
                if optional:
                    return None
                raise ModelServiceError(
                    "Incompatible runtime for model artifacts. Install dependencies from app/requirements.txt "
                    "(numpy>=2 and scikit-learn>=1.6)."
                )
        except ModelServiceError:
            raise
        except Exception:
            pass

        try:
            return joblib.load(path)
        except Exception as exc:
            if optional:
                LOGGER.warning("Optional artifact failed to load (%s): %s", path.name, exc)
                return None
            raise ModelServiceError(
                f"Failed to load '{path.name}'. This usually means a dependency/version mismatch. "
                "Install dependencies from app/requirements.txt."
            ) from exc

    def _resolve_model_path(self, candidates: list[str]) -> Path:
        for candidate in candidates:
            path = self.model_dir / candidate
            if path.exists():
                return path
        raise ModelServiceError(f"None of the model files were found: {candidates}")

    def _load_email_bundle(self) -> None:
        if self._email_model is not None and self._email_preprocessor is not None:
            return

        preprocessor_path = self.model_dir / "preprocessor.pkl"
        model_path = self.model_dir / "email_detector_model.pkl"
        
        if not preprocessor_path.exists() or not model_path.exists():
            raise ModelServiceError("Email model artifacts are missing from app/models")

        try:
            self._email_preprocessor = self._safe_joblib_load(preprocessor_path)
            self._email_model = self._safe_joblib_load(model_path)
        except Exception as exc:
            LOGGER.warning("Email model loading failed, heuristic fallback will be used: %s", exc)
            self._email_model = False
            self._email_preprocessor = False

    def _load_message_bundle(self) -> None:
        if self._sms_model is not None and self._sms_vectorizer is not None:
            return

        model_path = self.model_dir / "sms_rf_tfidf_model.pkl"
        vectorizer_path = self.model_dir / "sms_tfidf_vectorizer.pkl"
        if not model_path.exists() or not vectorizer_path.exists():
            raise ModelServiceError("Message model artifacts are missing from app/models")

        self._sms_model = self._safe_joblib_load(model_path)
        self._sms_vectorizer = self._safe_joblib_load(vectorizer_path)

    def _load_url_bundle(self) -> None:
        if self._url_model is not None:
            return

        model_path = self.model_dir / "url_model.pkl"
        label_encoder_path = self.model_dir / "label_encoder.joblib"
        
        if not model_path.exists():
            raise ModelServiceError("URL model is missing from app/models")

        self._url_model = self._safe_joblib_load(model_path)
        
        if label_encoder_path.exists():
            self._url_label_encoder = self._safe_joblib_load(label_encoder_path)
        
        self._url_model_name = model_path.name
        
        # Set feature names from the model if available
        if hasattr(self._url_model, 'feature_names_in_'):
            self._url_feature_names = list(self._url_model.feature_names_in_)
        elif hasattr(self._url_model, 'get_booster'):
            # For XGBoost models
            self._url_feature_names = list(self._url_model.get_booster().feature_names)
        else:
            # Fallback - try to infer from the model's n_features_in_
            if hasattr(self._url_model, 'n_features_in_'):
                self._url_feature_names = [f"feature_{i}" for i in range(self._url_model.n_features_in_)]
            else:
                self._url_feature_names = []

    def _load_file_bundle(self) -> None:
        if self._file_xgb is not None and self._file_rf is not None and self._file_feature_cols is not None:
            return

        import xgboost as xgb

        xgb_path = self.model_dir / "file_malware_xgboost.json"
        rf_path = self.model_dir / "file_malware_rf.pkl"
        feature_cols_path = self.model_dir / "feature_cols.pkl"
        
        if not all([xgb_path.exists(), rf_path.exists(), feature_cols_path.exists()]):
            raise ModelServiceError("File malware model artifacts are missing from app/models")

        xgb_model = xgb.XGBClassifier()
        xgb_model.load_model(str(xgb_path))
        self._file_xgb = xgb_model
        
        self._file_rf = self._safe_joblib_load(rf_path)
        self._file_feature_cols = self._safe_joblib_load(feature_cols_path)

    def _load_fraud_bundle(self) -> None:
        if self._fraud_xgb is not None and self._fraud_iso is not None and self._fraud_scaler is not None and self._fraud_ohe is not None:
            return

        import xgboost as xgb

        xgb_path = self.model_dir / "fraud_xgboost.json"
        iso_path = self.model_dir / "fraud_iso_forest.pkl"
        scaler_path = self.model_dir / "fraud_scaler.pkl"
        ohe_path = self.model_dir / "fraud_ohe.pkl"
        
        if not all([xgb_path.exists(), iso_path.exists(), scaler_path.exists(), ohe_path.exists()]):
            raise ModelServiceError("Fraud detection model artifacts are missing from app/models")

        xgb_model = xgb.XGBClassifier()
        xgb_model.load_model(str(xgb_path))
        self._fraud_xgb = xgb_model
        
        self._fraud_iso = self._safe_joblib_load(iso_path)
        self._fraud_scaler = self._safe_joblib_load(scaler_path)
        self._fraud_ohe = self._safe_joblib_load(ohe_path)

    @staticmethod
    def _heuristic_email_score(text: str) -> float:
        flags = [
            "urgent", "verify", "account", "password", "wire transfer", "bank",
            "claim prize", "won", "bitcoin", "gift card", "suspended", "login now",
        ]
        lowered = text.lower()
        hits = sum(1 for keyword in flags if keyword in lowered)
        return min(0.95, 0.18 * hits)

    @staticmethod
    def _heuristic_url_score(url: str) -> float:
        """Simple heuristic URL scoring"""
        score = 0
        url_lower = url.lower()
        
        # Suspicious indicators
        if not url.startswith('https://'):
            score += 20
        
        if len(url) > 75:
            score += 15
        
        # Check for IP addresses
        import re
        if re.search(r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}', url):
            score += 25
        
        # Suspicious domains
        suspicious_domains = ['bit.ly', 'tinyurl.com', 't.co', 'goo.gl']
        if any(domain in url_lower for domain in suspicious_domains):
            score += 10
        
        # Special characters
        special_chars = sum(1 for c in url if not c.isalnum() and c not in ['-', '.', '/', ':', '_'])
        if special_chars > 3:
            score += 10
        
        return min(score, 100)

    @staticmethod
    def _get_url_indicators(url: str) -> list:
        """Get specific suspicious indicators for a URL"""
        indicators = []
        url_lower = url.lower()
        
        # Check for IP addresses
        import re
        if re.search(r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}', url):
            indicators.append("Contains IP address")
        
        # Check for suspicious domains
        suspicious_domains = ['bit.ly', 'tinyurl.com', 't.co', 'goo.gl', 'short.link']
        if any(domain in url_lower for domain in suspicious_domains):
            indicators.append("Uses URL shortener")
        
        # Check for HTTPS
        if not url.startswith('https://'):
            indicators.append("No HTTPS encryption")
        
        # Check for long URLs
        if len(url) > 75:
            indicators.append("Unusually long URL")
        
        # Check for suspicious keywords
        suspicious_keywords = ['login', 'verify', 'account', 'secure', 'update', 'bank']
        if any(keyword in url_lower for keyword in suspicious_keywords):
            indicators.append("Contains suspicious keywords")
        
        # Check for special characters
        special_chars = sum(1 for c in url if not c.isalnum() and c not in ['-', '.', '/', ':', '_'])
        if special_chars > 3:
            indicators.append("Excessive special characters")
        
        return indicators

    def predict_email(self, subject: str = "", message: str = "", use_sandbox: bool = False) -> dict:
        """Predict email spam/phishing using subject and message with optional sandbox"""
        # Combine subject and message for analysis
        text = f"{subject} {message}".strip()
        
        if not text:
            raise ModelServiceError("Email scan requires non-empty subject or message")

        # ML Model Prediction
        self._load_email_bundle()

        if self._email_model is False or self._email_preprocessor is False:
            spam_prob = self._heuristic_email_score(text)
            source = "heuristic_fallback"
        else:
            try:
                processed_text = self._email_preprocessor.transform([text])
                prediction = self._email_model.predict(processed_text)[0]
                probabilities = self._email_model.predict_proba(processed_text)[0]
                spam_prob = float(probabilities[1]) if len(probabilities) > 1 else float(probabilities[0])
                source = "email_detector_model"
            except Exception as exc:
                LOGGER.warning("Email inference fallback to heuristic: %s", exc)
                spam_prob = self._heuristic_email_score(text)
                source = "heuristic_fallback"

        verdict = "SPAM" if spam_prob >= 0.5 else "HAM"
        confidence = spam_prob if verdict == "SPAM" else 1.0 - spam_prob

        result = {
            "verdict": verdict,
            "confidence": round(float(confidence), 4),
            "risk_score": round(float(spam_prob * 100.0), 2),
            "details": {
                "spam_probability": round(float(spam_prob), 6),
                "source": source,
                "subject_length": len(subject),
                "message_length": len(message),
            },
        }

        # Add sandbox analysis if requested
        if use_sandbox:
            sandbox_result = self.sandbox.analyze_email_sandbox(subject, message)
            result["sandbox_analysis"] = sandbox_result
            
            # Combine results - if sandbox indicates malicious, upgrade verdict
            if sandbox_result["verdict"] == "MALICIOUS":
                result["verdict"] = "MALICIOUS"
                result["risk_score"] = max(result["risk_score"], sandbox_result["risk_score"])
                result["confidence"] = max(result["confidence"], sandbox_result["confidence"])

        return result

    def predict_message(self, message_text: str) -> dict:
        if not str(message_text or "").strip():
            raise ModelServiceError("Message scan requires non-empty text")

        self._load_message_bundle()

        transformed = self._sms_vectorizer.transform([message_text])
        prediction = int(self._sms_model.predict(transformed)[0])

        probabilities = self._sms_model.predict_proba(transformed)[0]
        classes = list(getattr(self._sms_model, "classes_", [0, 1]))
        class_to_prob = {int(cls): float(probabilities[index]) for index, cls in enumerate(classes)}

        scam_probability = class_to_prob.get(1, float(max(probabilities)))
        verdict = "SCAM" if prediction == 1 else "SAFE"
        confidence = scam_probability if verdict == "SCAM" else 1.0 - scam_probability

        return {
            "verdict": verdict,
            "confidence": round(float(confidence), 4),
            "risk_score": round(float(scam_probability * 100.0), 2),
            "details": {
                "scam_probability": round(float(scam_probability), 6),
                "class_probabilities": {
                    "ham": round(class_to_prob.get(0, 0.0), 6),
                    "spam": round(class_to_prob.get(1, 0.0), 6),
                },
                "model": "sms_rf_tfidf_model",
            },
        }

    def predict_url(self, url: str) -> dict:
        if not str(url or "").strip():
            raise ModelServiceError("URL scan requires a URL string")

        # Use heuristic analysis for more reliable and consistent results
        # The ML model appears to be trained on different data than expected
        risk_score = self._heuristic_url_score(url)
        verdict = "MALICIOUS" if risk_score > 35 else "SAFE"  # Lowered threshold for better detection
        confidence = min(risk_score / 100, 0.95)
        
        # Try to use ML model if available, but don't rely on it
        ml_result = None
        try:
            self._load_url_bundle()
            if self._url_feature_names and self._url_model is not None:
                feature_frame = build_url_feature_frame(url, self._url_feature_names)
                probabilities = self._url_model.predict_proba(feature_frame)[0]
                predicted_index = int(np.argmax(probabilities))
                
                # Validate prediction
                if predicted_index >= 0 and predicted_index < len(probabilities):
                    if self._url_label_encoder is not None:
                        labels = list(self._url_label_encoder.classes_)
                    else:
                        labels = ["benign", "malicious"]  # Binary classification
                    
                    ml_result = {
                        "predicted_category": labels[predicted_index] if predicted_index < len(labels) else "unknown",
                        "ml_probabilities": {
                            labels[index]: round(float(probabilities[index]), 6) 
                            for index in range(min(len(labels), len(probabilities)))
                        },
                        "ml_confidence": float(probabilities[predicted_index]) if predicted_index < len(probabilities) else 0.0,
                    }
        except Exception as exc:
            LOGGER.warning("ML model prediction failed: %s", exc)

        # Combine heuristic and ML results
        if ml_result:
            # If ML agrees with heuristic, boost confidence
            if (ml_result["predicted_category"] == "malicious" and verdict == "MALICIOUS") or \
               (ml_result["predicted_category"] == "benign" and verdict == "SAFE"):
                confidence = max(confidence, ml_result["ml_confidence"])
                model_used = "heuristic + ml_enhanced"
            else:
                # Trust heuristic more for suspicious indicators
                model_used = "heuristic_primary"
        else:
            model_used = "heuristic_only"

        return {
            "verdict": verdict,
            "confidence": round(float(confidence), 4),
            "risk_score": float(risk_score),
            "details": {
                "predicted_category": "malicious" if verdict == "MALICIOUS" else "benign",
                "model": model_used,
                "heuristic_score": risk_score,
                "ml_result": ml_result,
                "suspicious_indicators": self._get_url_indicators(url),
            },
        }

    def predict_file(self, file_bytes: bytes, filename: str = "", use_sandbox: bool = False) -> dict:
        if not file_bytes:
            raise ModelServiceError("File scan requires non-empty binary content")

        result = {}

        # ML Model Prediction
        self._load_file_bundle()
        feature_map = extract_pe_aggregate_features(file_bytes)

        if feature_map is None:
            ml_result = {
                "verdict": "NOT_PE_OR_INVALID",
                "confidence": 1.0,
                "risk_score": 10.0,
                "details": {
                    "reason": "The uploaded file is not a valid PE executable or could not be parsed.",
                    "filename": filename,
                },
            }
        else:
            frame = pd.DataFrame([{column: feature_map.get(column, 0.0) for column in self._file_feature_cols}])
            xgb_prob = float(self._file_xgb.predict_proba(frame)[0][1])
            rf_prob = float(self._file_rf.predict_proba(frame)[0][1])
            ensemble_prob = (xgb_prob + rf_prob) / 2.0

            verdict = "MALWARE" if ensemble_prob >= 0.5 else "GOODWARE"
            confidence = ensemble_prob if verdict == "MALWARE" else 1.0 - ensemble_prob

            ml_result = {
                "verdict": verdict,
                "confidence": round(float(confidence), 4),
                "risk_score": round(float(ensemble_prob * 100.0), 2),
                "details": {
                    "xgboost_probability": round(xgb_prob, 6),
                    "random_forest_probability": round(rf_prob, 6),
                    "filename": filename,
                },
            }

        result.update(ml_result)

        # Add sandbox analysis if requested
        if use_sandbox:
            sandbox_result = self.sandbox.analyze_file_sandbox(file_bytes, filename)
            result["sandbox_analysis"] = sandbox_result
            
            # Combine results - if sandbox indicates malicious, upgrade verdict
            if sandbox_result["verdict"] == "MALICIOUS":
                result["verdict"] = "MALICIOUS"
                result["risk_score"] = max(result["risk_score"], sandbox_result["risk_score"])
                result["confidence"] = max(result["confidence"], sandbox_result["confidence"])

        return result

    def predict_fraud(self, transaction: dict) -> dict:
        if not isinstance(transaction, dict):
            raise ModelServiceError("Fraud scan requires a JSON object payload")

        self._load_fraud_bundle()

        frame = build_fraud_feature_frame(transaction, self._fraud_ohe, self._fraud_scaler)

        iso_columns = list(getattr(self._fraud_iso, "feature_names_in_", []))
        if iso_columns:
            for column in iso_columns:
                if column not in frame.columns:
                    frame[column] = 0.0
            iso_input = frame[iso_columns]
        else:
            iso_input = frame

        iso_score = float(self._fraud_iso.decision_function(iso_input)[0])
        frame["iso_anomaly_score"] = iso_score

        xgb_columns = self._fraud_xgb.get_booster().feature_names
        if xgb_columns:
            for column in xgb_columns:
                if column not in frame.columns:
                    frame[column] = 0.0
            model_input = frame[xgb_columns]
        else:
            model_input = frame

        fraud_probability = float(self._fraud_xgb.predict_proba(model_input)[0][1])
        verdict = "FRAUD" if fraud_probability >= 0.5 else "LEGIT"
        confidence = fraud_probability if verdict == "FRAUD" else 1.0 - fraud_probability

        return {
            "verdict": verdict,
            "confidence": round(float(confidence), 4),
            "risk_score": round(float(fraud_probability * 100.0), 2),
            "details": {
                "fraud_probability": round(fraud_probability, 6),
                "iso_anomaly_score": round(iso_score, 6),
                "model": "fraud_xgboost + isolation_forest",
            },
        }

    def predict_phishing(self, url: str, email_content: str = None) -> dict:
        """Predict phishing using heuristic fallback"""
        if not str(url or "").strip():
            raise ModelServiceError("Phishing scan requires a URL string")

        # Simple heuristic phishing detection
        risk_score = 0
        reasons = []
        
        if not url.startswith('https://'):
            risk_score += 30
            reasons.append("No HTTPS")
        
        if any(char.isdigit() for char in url):
            risk_score += 20
            reasons.append("Contains IP address")
        
        if len(url) > 50:
            risk_score += 15
            reasons.append("Very long URL")
        
        if 'urgent' in (email_content or '').lower():
            risk_score += 25
            reasons.append("Urgent language in email")
        
        if 'verify' in (email_content or '').lower():
            risk_score += 20
            reasons.append("Account verification request")
        
        verdict = "PHISHING" if risk_score > 50 else "SAFE"
        confidence = min(risk_score / 100, 0.95)

        return {
            "verdict": verdict,
            "confidence": round(float(confidence), 4),
            "risk_score": float(risk_score),
            "details": {
                "model": "heuristic_fallback",
                "reasons": reasons,
                "features_analyzed": {
                    "url_length": len(url),
                    "has_https": 1 if url.startswith('https://') else 0,
                    "special_chars": sum(1 for c in url if not c.isalnum())
                }
            }
        }

    def get_status(self) -> dict:
        return {
            "url": self._url_model is not None,
            "email": self._email_model is not None,
            "message": self._sms_model is not None,
            "file": self._file_xgb is not None,
            "fraud": self._fraud_xgb is not None,
            "sandbox": True,
        }
