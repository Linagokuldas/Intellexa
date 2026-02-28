# Intellexa Deployment Guide

This guide covers how to deploy Intellexa in various environments.

## Prerequisites

- Docker and Docker Compose
- Node.js 18+ (for local development)
- Python 3.11+ (for local development)
- Access to required external APIs (Slack, Jira, OpenAI, etc.)

## Environment Configuration

### 1. Copy Environment Template

```bash
cp .env.example .env
```

### 2. Configure Environment Variables

Edit `.env` with your configuration:

```bash
# Database Configuration
POSTGRES_URL=postgresql://intellexa:intellexa123@localhost:5432/intellexa
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=intellexa123
REDIS_URL=redis://localhost:6379

# Vector Database
PINECONE_API_KEY=your_pinecone_api_key
PINECONE_ENVIRONMENT=your_pinecone_environment

# External APIs
OPENAI_API_KEY=sk-your-openai-api-key
ANTHROPIC_API_KEY=your-anthropic-api-key

# Integrations
SLACK_BOT_TOKEN=xoxb-your-slack-bot-token
SLACK_SIGNING_SECRET=your-slack-signing-secret
JIRA_USERNAME=your-jira-username
JIRA_API_TOKEN=your-jira-api-token
JIRA_URL=https://your-domain.atlassian.net
GITHUB_TOKEN=ghp_your_github_token

# Security
JWT_SECRET=your-super-secret-jwt-key

# Application
NEXT_PUBLIC_API_URL=http://localhost:8000
NODE_ENV=production
```

## Development Deployment

### Quick Start

```bash
# Run the setup script
./scripts/setup-dev.sh  # Linux/Mac
# or
./scripts/setup-dev.ps1  # Windows

# Start all services
docker-compose up -d

# Start backend
cd backend
source venv/bin/activate  # Linux/Mac
# or .\venv\Scripts\Activate.ps1  # Windows
uvicorn main:app --host 0.0.0.0 --port 8000

# Start frontend
cd frontend
npm run dev
```

### Access Points

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs
- Neo4j Browser: http://localhost:7474
- Redis: localhost:6379

## Production Deployment

### Option 1: Docker Compose (Single Server)

1. **Prepare Production Environment**

```bash
# Create production directory
mkdir intellexa-prod
cd intellexa-prod

# Copy docker-compose and environment files
cp ../docker-compose.yml .
cp ../.env.example .env
```

2. **Configure Production Settings**

Edit `.env` for production:
- Set `NODE_ENV=production`
- Use strong passwords for databases
- Configure external API keys
- Set proper domain names

3. **Deploy Services**

```bash
# Build and start services
docker-compose -f docker-compose.yml up -d --build

# Check service status
docker-compose ps
```

4. **Setup SSL Certificate**

```bash
# Using Let's Encrypt with certbot
sudo apt install certbot
sudo certbot certonly --standalone -d your-domain.com
```

5. **Configure Reverse Proxy**

Create `nginx.conf`:

```nginx
server {
    listen 80;
    server_name your-domain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name your-domain.com;

    ssl_certificate /etc/letsencrypt/live/your-domain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/your-domain.com/privkey.pem;

    location / {
        proxy_pass http://localhost:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /api {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### Option 2: Kubernetes

1. **Create Kubernetes Manifests**

```yaml
# namespace.yaml
apiVersion: v1
kind: Namespace
metadata:
  name: intellexa

---
# configmap.yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: intellexa-config
  namespace: intellexa
data:
  NODE_ENV: "production"
  POSTGRES_URL: "postgresql://intellexa:password@postgres:5432/intellexa"
  NEO4J_URI: "bolt://neo4j:7687"
  REDIS_URL: "redis://redis:6379"

---
# secrets.yaml
apiVersion: v1
kind: Secret
metadata:
  name: intellexa-secrets
  namespace: intellexa
type: Opaque
data:
  JWT_SECRET: <base64-encoded-secret>
  OPENAI_API_KEY: <base64-encoded-key>
```

2. **Deploy Applications**

```bash
# Apply manifests
kubectl apply -f k8s/

# Check deployment
kubectl get pods -n intellexa
```

### Option 3: Cloud Services

#### AWS Deployment

1. **Use ECS with Fargate**

```bash
# Create ECR repository
aws ecr create-repository --repository-name intellexa-frontend
aws ecr create-repository --repository-name intellexa-backend

# Build and push images
docker build -t intellexa-frontend ./frontend
docker build -t intellexa-backend ./backend

# Push to ECR
aws ecr get-login-password --region us-west-2 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-west-2.amazonaws.com
docker tag intellexa-frontend:latest <account-id>.dkr.ecr.us-west-2.amazonaws.com/intellexa-frontend:latest
docker push <account-id>.dkr.ecr.us-west-2.amazonaws.com/intellexa-frontend:latest
```

2. **Setup RDS for PostgreSQL, ElastiCache for Redis, and Neptune for Neo4j**

3. **Configure Application Load Balancer and ECS Service**

#### Google Cloud Platform

1. **Use Cloud Run**

```bash
# Build and deploy
gcloud builds submit --tag gcr.io/PROJECT_ID/intellexa-backend ./backend
gcloud builds submit --tag gcr.io/PROJECT_ID/intellexa-frontend ./frontend

# Deploy services
gcloud run deploy intellexa-backend --image gcr.io/PROJECT_ID/intellexa-backend --platform managed
gcloud run deploy intellexa-frontend --image gcr.io/PROJECT_ID/intellexa-frontend --platform managed
```

2. **Setup Cloud SQL for PostgreSQL, Memorystore for Redis**

## Monitoring and Logging

### 1. Application Monitoring

```bash
# Add monitoring to docker-compose.yml
services:
  prometheus:
    image: prom/prometheus
    ports:
      - "9090:9090"
    volumes:
      - ./monitoring/prometheus.yml:/etc/prometheus/prometheus.yml

  grafana:
    image: grafana/grafana
    ports:
      - "3001:3000"
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin
```

### 2. Log Aggregation

```yaml
# docker-compose.logging.yml
version: '3.8'
services:
  elasticsearch:
    image: docker.elastic.co/elasticsearch/elasticsearch:8.11.0
    environment:
      - discovery.type=single-node
      - xpack.security.enabled=false
    ports:
      - "9200:9200"

  logstash:
    image: docker.elastic.co/logstash/logstash:8.11.0
    volumes:
      - ./logging/logstash.conf:/usr/share/logstash/pipeline/logstash.conf

  kibana:
    image: docker.elastic.co/kibana/kibana:8.11.0
    ports:
      - "5601:5601"
    environment:
      - ELASTICSEARCH_HOSTS=http://elasticsearch:9200
```

## Backup and Recovery

### 1. Database Backups

```bash
# PostgreSQL backup
docker-compose exec postgres pg_dump -U intellexa intellexa > backup_$(date +%Y%m%d).sql

# Neo4j backup
docker-compose exec neo4j neo4j-admin dump --database=neo4j --to=/backup/neo4j_$(date +%Y%m%d).dump

# Redis backup
docker-compose exec redis redis-cli BGSAVE
```

### 2. Automated Backups

Create `backup.sh`:

```bash
#!/bin/bash
BACKUP_DIR="/backups/intellexa"
DATE=$(date +%Y%m%d_%H%M%S)

mkdir -p $BACKUP_DIR

# PostgreSQL backup
docker-compose exec -T postgres pg_dump -U intellexa intellexa > $BACKUP_DIR/postgres_$DATE.sql

# Neo4j backup
docker-compose exec -T neo4j neo4j-admin dump --database=neo4j --to=/backup/neo4j_$DATE.dump

# Compress old backups
find $BACKUP_DIR -name "*.sql" -mtime +7 -exec gzip {} \;
find $BACKUP_DIR -name "*.dump" -mtime +7 -exec gzip {} \;

# Remove very old backups
find $BACKUP_DIR -name "*.gz" -mtime +30 -delete
```

Add to crontab:

```bash
# Daily backup at 2 AM
0 2 * * * /path/to/backup.sh
```

## Security Considerations

### 1. Network Security

- Use HTTPS in production
- Configure firewall rules
- Use VPN for admin access
- Enable DDoS protection

### 2. Application Security

- Enable rate limiting
- Use strong secrets
- Regular security updates
- Input validation and sanitization

### 3. Data Security

- Encrypt sensitive data at rest
- Use TLS for data in transit
- Regular security audits
- Access control and monitoring

## Performance Optimization

### 1. Database Optimization

```sql
-- PostgreSQL optimization
ALTER SYSTEM SET shared_buffers = '256MB';
ALTER SYSTEM SET effective_cache_size = '1GB';
ALTER SYSTEM SET maintenance_work_mem = '64MB';
SELECT pg_reload_conf();
```

### 2. Application Scaling

```yaml
# docker-compose.scale.yml
version: '3.8'
services:
  backend:
    scale: 3
    deploy:
      resources:
        limits:
          cpus: '0.5'
          memory: 512M
  
  frontend:
    scale: 2
```

### 3. Caching Strategy

- Redis for session storage
- CDN for static assets
- Application-level caching
- Database query optimization

## Troubleshooting

### Common Issues

1. **Database Connection Errors**
   - Check database service status
   - Verify connection strings
   - Check network connectivity

2. **Authentication Failures**
   - Verify JWT secret configuration
   - Check token expiration
   - Review user permissions

3. **Integration Sync Issues**
   - Test API credentials
   - Check rate limits
   - Review error logs

### Health Checks

```bash
# Check service health
curl http://localhost:8000/health

# Check database connections
docker-compose exec postgres pg_isready
docker-compose exec redis redis-cli ping

# View logs
docker-compose logs -f backend
docker-compose logs -f frontend
```

## Maintenance

### Regular Tasks

1. **Weekly**
   - Review error logs
   - Check backup integrity
   - Monitor resource usage

2. **Monthly**
   - Update dependencies
   - Security patches
   - Performance tuning

3. **Quarterly**
   - Security audit
   - Capacity planning
   - Disaster recovery testing
