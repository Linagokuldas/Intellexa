import datetime as dt
import json
from datetime import datetime, timedelta
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy import func, desc
from werkzeug.security import generate_password_hash

from app.models_db import (
    User, ThreatReport, UserFeedback, ScanRecord, 
    ThreatAlert, db
)
# from app.realtime_simple import (
#     socketio, broadcast_new_threat_report,
#     broadcast_incident_update, broadcast_intelligence_update
# )

extended_api_bp = Blueprint('extended_api', __name__)

def _current_user():
    identity = get_jwt_identity()
    if identity is None:
        return None
    return User.query.get(int(identity))

# Team Collaboration Endpoints

@extended_api_bp.route("/team/members", methods=["GET"])
@jwt_required()
def get_team_members():
    """Get all active team members"""
    try:
        # Mock team data - in production, this would query a team_members table
        team_members = [
            {
                "id": 1,
                "name": "Sarah Chen",
                "role": "Security Analyst",
                "status": "online",
                "avatar": "SC",
                "last_seen": datetime.utcnow().isoformat()
            },
            {
                "id": 2,
                "name": "Mike Johnson",
                "role": "Threat Hunter",
                "status": "online",
                "avatar": "MJ",
                "last_seen": datetime.utcnow().isoformat()
            },
            {
                "id": 3,
                "name": "Alex Rivera",
                "role": "Malware Researcher",
                "status": "away",
                "avatar": "AR",
                "last_seen": (datetime.utcnow() - timedelta(minutes=15)).isoformat()
            }
        ]
        
        return jsonify({"members": team_members})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@extended_api_bp.route("/team/messages", methods=["GET"])
@jwt_required()
def get_team_messages():
    """Get team chat history"""
    try:
        # Mock messages - in production, this would query a team_messages table
        messages = [
            {
                "id": 1,
                "user": "Sarah Chen",
                "message": "Just found a sophisticated phishing campaign targeting banking customers",
                "timestamp": (datetime.utcnow() - timedelta(minutes=5)).isoformat(),
                "type": "threat"
            },
            {
                "id": 2,
                "user": "Mike Johnson",
                "message": "I'm analyzing malware samples. Looks like a new variant of Zeus",
                "timestamp": (datetime.utcnow() - timedelta(minutes=3)).isoformat(),
                "type": "analysis"
            },
            {
                "id": 3,
                "user": "Alex Rivera",
                "message": "Shared IOCs in threat intelligence board",
                "timestamp": (datetime.utcnow() - timedelta(minutes=1)).isoformat(),
                "type": "intel"
            }
        ]
        
        return jsonify({"messages": messages})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@extended_api_bp.route("/team/messages", methods=["POST"])
@jwt_required()
def post_team_message():
    """Post a team chat message."""
    try:
        user = _current_user()
        payload = request.get_json(silent=True) or {}
        message = str(payload.get("message", "")).strip()

        if not message:
            return jsonify({"error": "message is required"}), 400

        entry = {
            "id": int(datetime.utcnow().timestamp() * 1000),
            "user": user.full_name if user else "Anonymous",
            "message": message,
            "timestamp": datetime.utcnow().isoformat(),
            "type": str(payload.get("type", "general")),
        }

        return jsonify({"message": entry})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@extended_api_bp.route("/team/shared-threats", methods=["GET"])
@jwt_required()
def get_shared_threats():
    """Get shared team threats."""
    try:
        threats = [
            {
                "id": 1,
                "title": "Banking Phishing Campaign",
                "type": "phishing",
                "severity": "high",
                "sharedBy": "Sarah Chen",
                "sharedAt": (datetime.utcnow() - timedelta(minutes=5)).isoformat(),
                "description": "Multiple phishing sites targeting major banks",
                "iocs": ["malicious-bank.com", "secure-login.xyz"],
                "status": "investigating",
            },
            {
                "id": 2,
                "title": "New Zeus Variant",
                "type": "malware",
                "severity": "critical",
                "sharedBy": "Mike Johnson",
                "sharedAt": (datetime.utcnow() - timedelta(minutes=3)).isoformat(),
                "description": "Banking trojan with new evasion techniques",
                "iocs": ["trojan.exe", "malicious.dll"],
                "status": "analyzing",
            },
        ]

        return jsonify({"threats": threats})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@extended_api_bp.route("/team/share-threat", methods=["POST"])
@jwt_required()
def share_threat_with_team():
    """Share threat intelligence with team"""
    try:
        user = _current_user()
        data = request.get_json()
        
        threat_data = {
            "title": data.get("title"),
            "type": data.get("type"),
            "severity": data.get("severity"),
            "description": data.get("description"),
            "iocs": data.get("iocs", []),
            "shared_by": user.full_name if user else "Anonymous",
            "shared_at": datetime.utcnow().isoformat()
        }
        
        # Broadcast to team via WebSocket
        # rt_manager.broadcast_to_team("default", "threat_shared", threat_data)
        print(f"Would broadcast threat: {threat_data['title']}")
        
        return jsonify({
            "success": True,
            "message": "Threat shared with team successfully"
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# Threat Intelligence Endpoints

@extended_api_bp.route("/intelligence/external-feeds", methods=["GET"])
@jwt_required()
def get_external_feeds():
    """Get external threat intelligence feeds"""
    try:
        feeds = [
            {
                "id": 1,
                "name": "VirusTotal",
                "type": "malware",
                "status": "active",
                "last_update": (datetime.utcnow() - timedelta(hours=1)).isoformat(),
                "ioc_count": 15420,
                "reliability": 95,
                "description": "Comprehensive malware analysis and URL scanning"
            },
            {
                "id": 2,
                "name": "AlienVault OTX",
                "type": "threat",
                "status": "active",
                "last_update": (datetime.utcnow() - timedelta(minutes=30)).isoformat(),
                "ioc_count": 8934,
                "reliability": 88,
                "description": "Open threat intelligence platform"
            },
            {
                "id": 3,
                "name": "MISP",
                "type": "ioc",
                "status": "active",
                "last_update": (datetime.utcnow() - timedelta(minutes=15)).isoformat(),
                "ioc_count": 5671,
                "reliability": 92,
                "description": "Threat intelligence sharing platform"
            }
        ]
        
        return jsonify({"feeds": feeds})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@extended_api_bp.route("/intelligence/feeds", methods=["GET"])
@jwt_required()
def get_external_feeds_compat():
    """Get external threat intelligence feeds (frontend-friendly keys)."""
    try:
        feeds = [
            {
                "id": 1,
                "name": "VirusTotal",
                "type": "malware",
                "status": "active",
                "last_update": (datetime.utcnow() - timedelta(hours=1)).isoformat(),
                "ioc_count": 15420,
                "reliability": 95,
                "description": "Comprehensive malware analysis and URL scanning",
            },
            {
                "id": 2,
                "name": "AlienVault OTX",
                "type": "threat",
                "status": "active",
                "last_update": (datetime.utcnow() - timedelta(minutes=30)).isoformat(),
                "ioc_count": 8934,
                "reliability": 88,
                "description": "Open threat intelligence platform",
            },
            {
                "id": 3,
                "name": "MISP",
                "type": "ioc",
                "status": "active",
                "last_update": (datetime.utcnow() - timedelta(minutes=15)).isoformat(),
                "ioc_count": 5671,
                "reliability": 92,
                "description": "Threat intelligence sharing platform",
            },
        ]

        mapped = []
        for feed in feeds:
            mapped.append(
                {
                    **feed,
                    "lastUpdate": feed["last_update"],
                    "iocCount": feed["ioc_count"],
                }
            )

        return jsonify({"feeds": mapped})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@extended_api_bp.route("/intelligence/iocs", methods=["GET"])
@jwt_required()
def get_iocs():
    """Get indicators of compromise"""
    try:
        # Mock IOCs - in production, this would query an iocs table
        iocs = [
            {
                "id": 1,
                "type": "domain",
                "value": "malicious-phishing-site.com",
                "confidence": 95,
                "source": "user_report",
                "first_seen": (datetime.utcnow() - timedelta(days=1)).isoformat(),
                "last_seen": datetime.utcnow().isoformat(),
                "firstSeen": (datetime.utcnow() - timedelta(days=1)).isoformat(),
                "lastSeen": datetime.utcnow().isoformat(),
                "tags": ["phishing", "banking", "credential_theft"],
                "status": "active"
            },
            {
                "id": 2,
                "type": "ip",
                "value": "192.168.1.100",
                "confidence": 87,
                "source": "scan_result",
                "first_seen": (datetime.utcnow() - timedelta(days=2)).isoformat(),
                "last_seen": (datetime.utcnow() - timedelta(hours=1)).isoformat(),
                "firstSeen": (datetime.utcnow() - timedelta(days=2)).isoformat(),
                "lastSeen": (datetime.utcnow() - timedelta(hours=1)).isoformat(),
                "tags": ["malware", "c2", "trojan"],
                "status": "active"
            },
            {
                "id": 3,
                "type": "hash",
                "value": "a1b2c3d4e5f6...",
                "confidence": 98,
                "source": "file_analysis",
                "first_seen": (datetime.utcnow() - timedelta(days=3)).isoformat(),
                "last_seen": (datetime.utcnow() - timedelta(hours=2)).isoformat(),
                "firstSeen": (datetime.utcnow() - timedelta(days=3)).isoformat(),
                "lastSeen": (datetime.utcnow() - timedelta(hours=2)).isoformat(),
                "tags": ["malware", "backdoor", "windows"],
                "status": "active"
            }
        ]
        
        return jsonify({"iocs": iocs})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@extended_api_bp.route("/intelligence/trends", methods=["GET"])
@jwt_required()
def get_intelligence_trends():
    """Get summarized threat trend insights."""
    try:
        trends = [
            {
                "threat_type": "phishing",
                "count": 342,
                "change": "+12%",
                "severity": "high",
                "top_targets": ["banking", "email", "social_media"],
            },
            {
                "threat_type": "malware",
                "count": 189,
                "change": "+8%",
                "severity": "critical",
                "top_targets": ["windows", "android", "ios"],
            },
            {
                "threat_type": "social_engineering",
                "count": 276,
                "change": "+15%",
                "severity": "medium",
                "top_targets": ["corporate", "healthcare", "education"],
            },
        ]

        return jsonify({"trends": trends})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@extended_api_bp.route("/intelligence/sharing", methods=["GET"])
@jwt_required()
def get_sharing_status():
    """Get threat intelligence sharing status."""
    try:
        status = {
            "shared_today": 47,
            "received_today": 123,
            "partners_active": 8,
            "last_sync": (datetime.utcnow() - timedelta(minutes=5)).isoformat(),
        }

        return jsonify({"status": status})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@extended_api_bp.route("/intelligence/sync", methods=["POST"])
@jwt_required()
def sync_intelligence_feeds():
    """Sync external intelligence feeds"""
    try:
        # Simulate sync process
        sync_data = {
            "sync_started": datetime.utcnow().isoformat(),
            "feeds_synced": ["VirusTotal", "AlienVault OTX", "MISP"],
            "new_iocs": 1247,
            "updated_iocs": 89,
            "duration_seconds": 45
        }
        
        # Broadcast sync update
        # broadcast_intelligence_update({
        #     "type": "sync_completed",
        #     "data": sync_data
        # })
        print(f"Would broadcast sync update")
        
        return jsonify({
            "success": True,
            "message": "Intelligence feeds synced successfully",
            "data": sync_data
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# Advanced Analytics Endpoints

@extended_api_bp.route("/analytics/trends", methods=["GET"])
@jwt_required()
def get_analytics_trends():
    """Get analytics trends and time-series data."""
    try:
        range_value = str(request.args.get("range", "7d")).lower()
        if range_value.endswith("h"):
            days = 1
        elif range_value.endswith("d"):
            try:
                days = int(range_value[:-1])
            except ValueError:
                days = 7
        else:
            try:
                days = int(range_value)
            except ValueError:
                days = 7

        days = max(1, min(days, 90))
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=days)

        trends = []
        for i in range(days):
            date = start_date + timedelta(days=i)
            trends.append({
                "date": date.strftime("%Y-%m-%d"),
                "phishing": 45 + (i % 10),
                "malware": 23 + (i % 8),
                "social_engineering": 67 + (i % 12),
                "fraud": 12 + (i % 5),
            })

        hourly_scans = []
        for hour in range(24):
            scans = 200 + (hour * 37) % 300
            threats = max(5, int(scans * 0.1))
            hourly_scans.append({"hour": hour, "scans": scans, "threats": threats})

        daily_active_users = []
        for day in range(1, min(days, 30) + 1):
            users = 500 + (day * 37) % 800
            daily_active_users.append({"day": day, "users": users})

        return jsonify({
            "trends": trends,
            "timeSeries": {
                "hourly_scans": hourly_scans,
                "daily_active_users": daily_active_users,
            },
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@extended_api_bp.route("/analytics/metrics", methods=["GET"])
@jwt_required()
def get_scan_metrics():
    """Get scan volume and detection metrics."""
    try:
        total_scans = ScanRecord.query.count()
        threat_scans = ScanRecord.query.filter(ScanRecord.severity.in_(["high", "critical"])).count()

        by_type_rows = (
            db.session.query(ScanRecord.scan_type, func.count(ScanRecord.id))
            .group_by(ScanRecord.scan_type)
            .all()
        )
        scans_by_type = {scan_type: count for scan_type, count in by_type_rows} if by_type_rows else {}

        threat_detection_rate = round((threat_scans / total_scans) * 100, 1) if total_scans else 0.0

        metrics = {
            "total_scans": total_scans,
            "threat_detection_rate": threat_detection_rate,
            "false_positive_rate": 2.3,
            "average_scan_time": 1.2,
            "scans_by_type": scans_by_type,
        }

        return jsonify({"metrics": metrics})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@extended_api_bp.route("/analytics/threat-trends", methods=["GET"])
@jwt_required()
def get_threat_trends():
    """Get threat trend analytics"""
    try:
        # Calculate date range
        days = int(request.args.get('days', 7))
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=days)
        
        # Mock trend data - in production, this would query scan_records
        trends = []
        for i in range(days):
            date = start_date + timedelta(days=i)
            trends.append({
                "date": date.strftime('%Y-%m-%d'),
                "phishing": 45 + (i % 10),
                "malware": 23 + (i % 8),
                "social_engineering": 67 + (i % 12),
                "fraud": 12 + (i % 5)
            })
        
        return jsonify({"trends": trends})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@extended_api_bp.route("/analytics/performance", methods=["GET"])
@jwt_required()
def get_performance_metrics():
    """Get system performance metrics"""
    try:
        # Mock performance data
        metrics = {
            "model_accuracy": 94.7,
            "precision": 92.3,
            "recall": 96.1,
            "f1_score": 94.2,
            "response_time_p95": 2.3,
            "uptime": 99.9,
            "total_scans": 15420,
            "threat_detection_rate": 94.7,
            "false_positive_rate": 2.3,
            "average_scan_time": 1.2
        }
        
        return jsonify({"metrics": metrics, "performance": metrics})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@extended_api_bp.route("/analytics/geographic", methods=["GET"])
@jwt_required()
def get_geographic_data():
    """Get geographic threat distribution"""
    try:
        # Mock geographic data
        geographic_data = [
            {"country": "United States", "threats": 3421, "percentage": 35.2},
            {"country": "United Kingdom", "threats": 1876, "percentage": 19.3},
            {"country": "Germany", "threats": 1234, "percentage": 12.7},
            {"country": "France", "threats": 987, "percentage": 10.2},
            {"country": "Canada", "threats": 876, "percentage": 9.0},
            {"country": "Australia", "threats": 654, "percentage": 6.7},
            {"country": "Others", "threats": 672, "percentage": 6.9}
        ]
        
        return jsonify({"geographic_data": geographic_data, "geographic": geographic_data})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# Incident Response Endpoints

@extended_api_bp.route("/incidents/active", methods=["GET"])
@jwt_required()
def get_active_incidents():
    """Get active security incidents"""
    try:
        # Mock incident data
        incidents = [
            {
                "id": 1,
                "title": "Phishing Campaign Detected",
                "severity": "high",
                "status": "responding",
                "detected_at": (datetime.utcnow() - timedelta(minutes=30)).isoformat(),
                "workflow_triggered": "High-Risk Phishing Response",
                "actions_completed": ["block_domain", "notify_users"],
                "actions_pending": ["update_firewall", "create_ticket"],
                "affected_assets": 23,
                "risk_score": 87
            },
            {
                "id": 2,
                "title": "Malware File Upload Attempt",
                "severity": "critical",
                "status": "contained",
                "detected_at": (datetime.utcnow() - timedelta(hours=1)).isoformat(),
                "workflow_triggered": "Malware Detection Response",
                "actions_completed": ["quarantine_file", "scan_network", "notify_admin"],
                "actions_pending": ["update_signatures"],
                "affected_assets": 5,
                "risk_score": 94
            }
        ]
        
        return jsonify({"incidents": incidents})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@extended_api_bp.route("/incidents/workflows", methods=["GET"])
@jwt_required()
def get_response_workflows():
    """Get automated response workflows"""
    try:
        workflows = [
            {
                "id": 1,
                "name": "High-Risk Phishing Response",
                "description": "Automated response for confirmed phishing threats",
                "triggers": ["phishing", "confidence > 90%"],
                "actions": ["block_domain", "notify_users", "update_firewall", "create_ticket"],
                "status": "active",
                "last_run": (datetime.utcnow() - timedelta(hours=1)).isoformat(),
                "success_rate": 98.5
            },
            {
                "id": 2,
                "name": "Malware Detection Response",
                "description": "Response workflow for detected malware files",
                "triggers": ["malware", "file_scan"],
                "actions": ["quarantine_file", "scan_network", "notify_admin", "update_signatures"],
                "status": "active",
                "last_run": (datetime.utcnow() - timedelta(hours=2)).isoformat(),
                "success_rate": 96.2
            }
        ]
        
        return jsonify({"workflows": workflows})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@extended_api_bp.route("/incidents/trigger-workflow/<int:workflow_id>", methods=["POST"])
@jwt_required()
def trigger_workflow(workflow_id):
    """Manually trigger a response workflow"""
    try:
        user = _current_user()
        
        # Mock workflow execution
        execution_data = {
            "workflow_id": workflow_id,
            "triggered_by": user.full_name if user else "Unknown",
            "triggered_at": datetime.utcnow().isoformat(),
            "status": "executing",
            "estimated_duration": 120
        }
        
        # Broadcast workflow execution
        # broadcast_incident_update({
        #     "type": "workflow_triggered",
        #     "data": execution_data
        # })
        print(f"Would broadcast workflow execution")
        
        return jsonify({
            "success": True,
            "message": "Workflow triggered successfully",
            "execution": execution_data
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@extended_api_bp.route("/incidents/automation-rules", methods=["GET"])
@jwt_required()
def get_automation_rules():
    """Get automation rules"""
    try:
        rules = [
            {
                "id": 1,
                "name": "Auto-Block Malicious Domains",
                "description": "Automatically block domains with >95% confidence threat score",
                "condition": "threat_score > 95 AND threat_type = phishing",
                "action": "block_domain",
                "enabled": True,
                "triggers_today": 47,
                "last_triggered": (datetime.utcnow() - timedelta(minutes=10)).isoformat()
            },
            {
                "id": 2,
                "name": "Critical Threat Notification",
                "description": "Send immediate alerts for critical threats",
                "condition": "severity = critical",
                "action": "notify_admin_team",
                "enabled": True,
                "triggers_today": 8,
                "last_triggered": (datetime.utcnow() - timedelta(minutes=30)).isoformat()
            }
        ]
        
        return jsonify({"rules": rules})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@extended_api_bp.route("/response/workflows", methods=["GET"])
@jwt_required()
def response_workflows():
    """Frontend alias for response workflows."""
    return get_response_workflows()

@extended_api_bp.route("/response/incidents", methods=["GET"])
@jwt_required()
def response_incidents():
    """Frontend alias for active incidents."""
    return get_active_incidents()

@extended_api_bp.route("/response/automation-rules", methods=["GET"])
@jwt_required()
def response_automation_rules():
    """Frontend alias for automation rules."""
    return get_automation_rules()

@extended_api_bp.route("/incidents/toggle-rule/<int:rule_id>", methods=["POST"])
@jwt_required()
def toggle_automation_rule(rule_id):
    """Toggle automation rule on/off"""
    try:
        data = request.get_json()
        enabled = data.get('enabled', False)
        
        # Broadcast rule update
        # broadcast_incident_update({
        #     "type": "rule_updated",
        #     "data": {
        #         "rule_id": rule_id,
        #         "enabled": enabled,
        #         "updated_at": datetime.utcnow().isoformat()
        #     }
        # })
        print(f"Would broadcast rule update")
        
        return jsonify({
            "success": True,
            "message": f"Automation rule {'enabled' if enabled else 'disabled'} successfully"
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ML Training Queue Endpoints

@extended_api_bp.route("/ml/training-stats", methods=["GET"])
@jwt_required()
def get_training_stats():
    """Get ML training queue statistics"""
    try:
        stats = {
            "pending_items": 47,
            "processed_today": 23,
            "accuracy_improvement": 4.2,
            "last_training": (datetime.utcnow() - timedelta(days=1)).isoformat(),
            "data_sources": {
                "user_feedback": 15,
                "confirmed_threats": 20,
                "false_positives": 8,
                "community_reports": 4
            },
            "performance_metrics": {
                "overall_accuracy": 94.7,
                "precision": 92.3,
                "recall": 96.1,
                "f1_score": 94.2
            }
        }
        
        return jsonify(
            {
                "stats": stats,
                "pendingItems": stats["pending_items"],
                "processedToday": stats["processed_today"],
                "accuracyImprovement": stats["accuracy_improvement"],
                "lastTraining": stats["last_training"],
            }
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@extended_api_bp.route("/ml/start-training", methods=["POST"])
@jwt_required()
def start_ml_training():
    """Start ML model training"""
    try:
        user = _current_user()
        
        training_data = {
            "training_started": datetime.utcnow().isoformat(),
            "initiated_by": user.full_name if user else "Unknown",
            "pending_items": 47,
            "estimated_duration": 300,
            "status": "initializing"
        }
        
        # Broadcast training start
        # broadcast_intelligence_update({
        #     "type": "training_started",
        #     "data": training_data
        # })
        print(f"Would broadcast training start")
        
        return jsonify({
            "success": True,
            "message": "ML training started successfully",
            "training": training_data
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# Export Endpoints

@extended_api_bp.route("/export/iocs", methods=["GET"])
@jwt_required()
def export_iocs():
    """Export indicators of compromise"""
    try:
        # Mock IOC export
        iocs = [
            {
                "type": "domain",
                "value": "malicious-phishing-site.com",
                "confidence": 95,
                "source": "user_report",
                "tags": ["phishing", "banking", "credential_theft"]
            }
        ]
        
        csv_content = "type,value,confidence,source,tags\n"
        for ioc in iocs:
            csv_content += f"{ioc['type']},{ioc['value']},{ioc['confidence']},{ioc['source']},\"{','.join(ioc['tags'])}\"\n"
        
        return jsonify({
            "success": True,
            "csv_content": csv_content,
            "filename": f"threat_intelligence_{datetime.utcnow().strftime('%Y%m%d')}.csv"
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@extended_api_bp.route("/export/analytics", methods=["GET"])
@jwt_required()
def export_analytics():
    """Export analytics report"""
    try:
        # Mock analytics export
        analytics_data = {
            "generated_at": datetime.utcnow().isoformat(),
            "date_range": "7d",
            "metrics": {
                "total_scans": 15420,
                "threat_detection_rate": 94.7,
                "false_positive_rate": 2.3,
                "model_accuracy": 94.7
            }
        }
        
        return jsonify({
            "success": True,
            "data": analytics_data,
            "filename": f"analytics_report_{datetime.utcnow().strftime('%Y%m%d')}.json"
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500
