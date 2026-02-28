# Intellexa API Documentation

This document provides comprehensive API documentation for the Intellexa platform.

## Base URL

```
Development: http://localhost:8000
Production: https://api.intellexa.com
```

## Authentication

Intellexa uses JWT (JSON Web Token) authentication. Include the token in the Authorization header:

```
Authorization: Bearer <your-jwt-token>
```

## API Endpoints

### Authentication

#### Register User
```http
POST /api/v1/auth/register
Content-Type: application/json

{
  "email": "user@example.com",
  "name": "John Doe",
  "password": "securepassword",
  "organization_name": "Acme Corp"
}
```

**Response:**
```json
{
  "id": "uuid",
  "email": "user@example.com",
  "name": "John Doe",
  "role": "admin",
  "organization_id": "uuid",
  "is_active": true,
  "is_verified": false,
  "created_at": "2024-01-15T10:00:00Z",
  "updated_at": "2024-01-15T10:00:00Z"
}
```

#### Login
```http
POST /api/v1/auth/login
Content-Type: application/x-www-form-urlencoded

username=user@example.com&password=securepassword
```

**Response:**
```json
{
  "access_token": "jwt-token",
  "token_type": "bearer",
  "expires_in": 1800,
  "user": {
    "id": "uuid",
    "email": "user@example.com",
    "name": "John Doe",
    "role": "admin"
  }
}
```

#### Refresh Token
```http
POST /api/v1/auth/refresh
Authorization: Bearer <token>
```

#### Forgot Password
```http
POST /api/v1/auth/forgot-password
Content-Type: application/json

{
  "email": "user@example.com"
}
```

#### Reset Password
```http
POST /api/v1/auth/reset-password
Content-Type: application/json

{
  "token": "reset-token",
  "new_password": "newpassword"
}
```

### Users

#### Get Current User
```http
GET /api/v1/users/me
Authorization: Bearer <token>
```

#### Update Current User
```http
PATCH /api/v1/users/me
Authorization: Bearer <token>
Content-Type: application/json

{
  "name": "John Smith",
  "avatar_url": "https://example.com/avatar.jpg"
}
```

#### Switch Organization
```http
POST /api/v1/users/switch-organization/{org_id}
Authorization: Bearer <token>
```

### Organizations

#### Get Current Organization
```http
GET /api/v1/organizations/
Authorization: Bearer <token>
```

**Response:**
```json
{
  "id": "uuid",
  "name": "Acme Corp",
  "domain": "acme.com",
  "plan": "pro",
  "is_active": true,
  "created_at": "2024-01-15T10:00:00Z",
  "updated_at": "2024-01-15T10:00:00Z"
}
```

#### Create Organization
```http
POST /api/v1/organizations/
Authorization: Bearer <token>
Content-Type: application/json

{
  "name": "New Organization"
}
```

### Integrations

#### Get Integrations
```http
GET /api/v1/integrations/
Authorization: Bearer <token>
```

**Response:**
```json
[
  {
    "id": "uuid",
    "name": "Slack Workspace",
    "type": "slack",
    "status": "connected",
    "configuration": {
      "bot_token": "xoxb-***",
      "channels": ["C1234567890"]
    },
    "last_sync": "2024-01-15T10:00:00Z",
    "sync_frequency": "hourly",
    "organization_id": "uuid",
    "is_active": true,
    "created_at": "2024-01-15T10:00:00Z",
    "updated_at": "2024-01-15T10:00:00Z"
  }
]
```

#### Create Integration
```http
POST /api/v1/integrations/
Authorization: Bearer <token>
Content-Type: application/json

{
  "name": "Jira Instance",
  "type": "jira",
  "configuration": {
    "url": "https://company.atlassian.net",
    "username": "user@company.com",
    "api_token": "token",
    "projects": ["PROJ", "TECH"]
  }
}
```

#### Get Integration
```http
GET /api/v1/integrations/{integration_id}
Authorization: Bearer <token>
```

#### Update Integration
```http
PATCH /api/v1/integrations/{integration_id}
Authorization: Bearer <token>
Content-Type: application/json

{
  "configuration": {
    "channels": ["C1234567890", "C0987654321"]
  }
}
```

#### Delete Integration
```http
DELETE /api/v1/integrations/{integration_id}
Authorization: Bearer <token>
```

#### Trigger Sync
```http
POST /api/v1/integrations/{integration_id}/sync
Authorization: Bearer <token>
```

### Ingestion

#### Sync Integration
```http
POST /api/v1/ingestion/sync/{integration_type}
Authorization: Bearer <token>
Content-Type: application/json

{
  "since": "2024-01-15T10:00:00Z",
  "async_mode": true
}
```

#### Sync All Integrations
```http
POST /api/v1/ingestion/sync-all
Authorization: Bearer <token>
```

#### Get Ingestion Status
```http
GET /api/v1/ingestion/status
Authorization: Bearer <token>
```

#### Test Connection
```http
POST /api/v1/ingestion/test/{integration_type}
Authorization: Bearer <token>
```

#### Cleanup Old Data
```http
POST /api/v1/ingestion/cleanup
Authorization: Bearer <token>
Content-Type: application/json

{
  "days_to_keep": 90
}
```

### Chat

#### Send Message
```http
POST /api/v1/chat/
Authorization: Bearer <token>
Content-Type: application/json

{
  "message": "What changed in Project X last week?",
  "filters": {
    "time_range": {
      "start": "2024-01-08T00:00:00Z",
      "end": "2024-01-15T00:00:00Z"
    },
    "project": "Project X",
    "source": "slack"
  }
}
```

**Response:**
```json
{
  "message": {
    "id": "uuid",
    "role": "assistant",
    "content": "Based on the knowledge graph, I found several changes in Project X...",
    "timestamp": "2024-01-15T10:00:00Z",
    "sources": [
      {
        "id": "source-1",
        "type": "slack_message",
        "title": "Discussion about Project X requirements",
        "url": "https://company.slack.com/archives/C123/p1697356800",
        "snippet": "The team decided to change the authentication flow...",
        "timestamp": "2024-01-14T15:30:00Z",
        "confidence": 0.95
      }
    ],
    "confidence": 0.92,
    "filters": {
      "time_range": {
        "start": "2024-01-08T00:00:00Z",
        "end": "2024-01-15T00:00:00Z"
      }
    }
  },
  "related_entities": [
    {
      "id": "project-x",
      "type": "project",
      "name": "Project X"
    }
  ],
  "suggested_questions": [
    "What were the specific security concerns?",
    "Who approved the changes?"
  ]
}
```

#### Get Chat History
```http
GET /api/v1/chat/history?limit=50&offset=0
Authorization: Bearer <token>
```

#### Clear Chat History
```http
DELETE /api/v1/chat/history
Authorization: Bearer <token>
```

### Knowledge Graph

#### Get Nodes
```http
GET /api/v1/knowledge/nodes?node_type=project&limit=100&offset=0
Authorization: Bearer <token>
```

#### Get Node
```http
GET /api/v1/knowledge/nodes/{node_id}
Authorization: Bearer <token>
```

#### Get Edges
```http
GET /api/v1/knowledge/edges?edge_type=WORKS_ON&limit=100&offset=0
Authorization: Bearer <token>
```

#### Get Graph Data
```http
POST /api/v1/knowledge/graph
Authorization: Bearer <token>
Content-Type: application/json

{
  "node_types": ["project", "person"],
  "edge_types": ["WORKS_ON", "PART_OF"],
  "center_node_id": "project-x",
  "depth": 2,
  "limit": 100,
  "time_range": {
    "start": "2024-01-01T00:00:00Z",
    "end": "2024-01-15T00:00:00Z"
  }
}
```

#### Get Entity Timeline
```http
GET /api/v1/knowledge/timeline/{entity_id}?start_date=2024-01-01&end_date=2024-01-15
Authorization: Bearer <token>
```

#### Search Knowledge
```http
POST /api/v1/knowledge/search
Authorization: Bearer <token>
Content-Type: application/json

{
  "query": "authentication system changes",
  "filters": {
    "time_range": {
      "start": "2024-01-01T00:00:00Z"
    },
    "entity_types": ["person", "project"]
  },
  "limit": 20
}
```

### Insights

#### Get Dashboard Metrics
```http
GET /api/v1/insights/dashboard
Authorization: Bearer <token>
```

**Response:**
```json
{
  "connected_sources": 3,
  "knowledge_nodes": 1247,
  "recent_changes": 23,
  "risk_signals": 2,
  "active_projects": 8,
  "team_members": 15
}
```

#### Get Activity Feed
```http
GET /api/v1/insights/activity?limit=50&offset=0
Authorization: Bearer <token>
```

#### Get Insights
```http
GET /api/v1/insights/insights?insight_type=risk&severity=high&limit=20
Authorization: Bearer <token>
```

#### Get Risk Signals
```http
GET /api/v1/insights/risks?limit=10
Authorization: Bearer <token>
```

#### Get Weekly Summary
```http
GET /api/v1/insights/summary
Authorization: Bearer <token>
```

#### Get Bottlenecks
```http
GET /api/v1/insights/bottlenecks
Authorization: Bearer <token>
```

## Error Handling

### Error Response Format

```json
{
  "error": "Error message",
  "details": {
    "field": "validation error details"
  },
  "code": "ERROR_CODE"
}
```

### Common HTTP Status Codes

- `200 OK` - Request successful
- `201 Created` - Resource created successfully
- `400 Bad Request` - Invalid request parameters
- `401 Unauthorized` - Authentication required
- `403 Forbidden` - Insufficient permissions
- `404 Not Found` - Resource not found
- `429 Too Many Requests` - Rate limit exceeded
- `500 Internal Server Error` - Server error

### Rate Limiting

API endpoints are rate-limited to prevent abuse:

- **Authentication endpoints**: 5 requests per minute
- **Chat endpoints**: 60 requests per minute
- **Search endpoints**: 100 requests per minute
- **Other endpoints**: 1000 requests per hour

Rate limit headers are included in responses:
```
X-RateLimit-Limit: 60
X-RateLimit-Remaining: 45
X-RateLimit-Reset: 1642234567
```

## Webhooks

### Configure Webhooks

Webhooks can be configured to receive real-time notifications about events.

```http
POST /api/v1/webhooks
Authorization: Bearer <token>
Content-Type: application/json

{
  "url": "https://your-app.com/webhook",
  "events": ["sync.completed", "insight.generated"],
  "secret": "webhook-secret"
}
```

### Webhook Events

#### Sync Completed
```json
{
  "event": "sync.completed",
  "timestamp": "2024-01-15T10:00:00Z",
  "data": {
    "integration_type": "slack",
    "items_processed": 150,
    "success": true
  }
}
```

#### Insight Generated
```json
{
  "event": "insight.generated",
  "timestamp": "2024-01-15T10:00:00Z",
  "data": {
    "insight_id": "uuid",
    "type": "risk",
    "severity": "high",
    "title": "Project deadline risk detected"
  }
}
```

## SDK Examples

### Python SDK

```python
from intellexa import IntellexaClient

# Initialize client
client = IntellexaClient(
    base_url="http://localhost:8000",
    api_key="your-jwt-token"
)

# Send chat message
response = client.chat.send_message(
    message="What are the recent changes?",
    filters={"project": "Project X"}
)

# Get knowledge graph
graph_data = client.knowledge.get_graph(
    node_types=["project", "person"],
    depth=2
)
```

### JavaScript SDK

```javascript
import { IntellexaClient } from '@intellexa/sdk';

// Initialize client
const client = new IntellexaClient({
  baseURL: 'http://localhost:8000',
  apiKey: 'your-jwt-token'
});

// Send chat message
const response = await client.chat.sendMessage({
  message: 'What are the recent changes?',
  filters: { project: 'Project X' }
});

// Get knowledge graph
const graphData = await client.knowledge.getGraph({
  nodeTypes: ['project', 'person'],
  depth: 2
});
```

## Testing

### Running Tests

```bash
# Backend tests
cd backend
pytest tests/ -v

# Frontend tests
cd frontend
npm test
```

### Test Data

The API includes test endpoints for development:

```http
POST /api/v1/test/seed-data
Authorization: Bearer <token>
```

This will populate your development environment with sample data for testing.

## Support

For API support and questions:

- Documentation: https://docs.intellexa.com
- Support Email: support@intellexa.com
- Status Page: https://status.intellexa.com
- GitHub Issues: https://github.com/intellexa/intellexa/issues
