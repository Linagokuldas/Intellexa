-- Initialize PostgreSQL database for Intellexa
-- This script runs automatically when PostgreSQL container starts

-- Create extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- Create indexes for better performance
-- These will be created by SQLAlchemy models, but listed here for reference

-- Users table indexes
-- CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
-- CREATE INDEX IF NOT EXISTS idx_users_organization_id ON users(organization_id);

-- Organizations table indexes
-- CREATE INDEX IF NOT EXISTS idx_organizations_domain ON organizations(domain);

-- Integrations table indexes
-- CREATE INDEX IF NOT EXISTS idx_integrations_organization_id ON integrations(organization_id);
-- CREATE INDEX IF NOT EXISTS idx_integrations_type ON integrations(type);

-- Audit logs table indexes
-- CREATE INDEX IF NOT EXISTS idx_audit_logs_organization_id ON audit_logs(organization_id);
-- CREATE INDEX IF NOT EXISTS idx_audit_logs_user_id ON audit_logs(user_id);
-- CREATE INDEX IF NOT EXISTS idx_audit_logs_timestamp ON audit_logs(timestamp);

-- API keys table indexes
-- CREATE INDEX IF NOT EXISTS idx_api_keys_organization_id ON api_keys(organization_id);
-- CREATE INDEX IF NOT EXISTS idx_api_keys_key_hash ON api_keys(key_hash);

-- Enable pg_stat_statements for query performance monitoring
CREATE EXTENSION IF NOT EXISTS "pg_stat_statements";
