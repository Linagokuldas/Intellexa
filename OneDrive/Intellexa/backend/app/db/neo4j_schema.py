"""
Neo4j Schema and Constraints for Intellexa Knowledge Graph
This file defines the schema, constraints, and indexes for the Neo4j database
"""

# Node Types and their properties
NODE_TYPES = {
    "Person": {
        "properties": ["name", "email", "role", "department", "avatar_url"],
        "constraints": ["UNIQUE person_email"]
    },
    "Project": {
        "properties": ["name", "description", "status", "priority", "start_date", "end_date"],
        "constraints": ["UNIQUE project_name_org"]
    },
    "Task": {
        "properties": ["title", "description", "status", "priority", "due_date", "created_date"],
        "constraints": []
    },
    "Document": {
        "properties": ["title", "content", "url", "type", "created_date", "modified_date"],
        "constraints": []
    },
    "Message": {
        "properties": ["content", "timestamp", "channel", "message_type"],
        "constraints": []
    },
    "Decision": {
        "properties": ["title", "description", "decision_date", "decision_maker", "impact"],
        "constraints": []
    },
    "Deadline": {
        "properties": ["title", "due_date", "severity", "description"],
        "constraints": []
    },
    "Requirement": {
        "properties": ["title", "description", "priority", "status", "created_date"],
        "constraints": []
    },
    "Commit": {
        "properties": ["hash", "message", "author", "timestamp", "branch"],
        "constraints": ["UNIQUE commit_hash"]
    },
    "Issue": {
        "properties": ["title", "description", "status", "priority", "created_date", "updated_date"],
        "constraints": []
    }
}

# Relationship Types and their properties
RELATIONSHIP_TYPES = {
    "WORKS_ON": {
        "properties": ["role", "start_date", "end_date", "commitment_level"],
        "direction": "Person -> Project"
    },
    "UPDATED": {
        "properties": ["timestamp", "change_type", "description"],
        "direction": "Person -> Entity"
    },
    "MENTIONS": {
        "properties": ["timestamp", "context"],
        "direction": "Message -> Person"
    },
    "DEPENDS_ON": {
        "properties": ["dependency_type", "created_date"],
        "direction": "Task -> Task OR Project -> Project"
    },
    "CHANGED": {
        "properties": ["timestamp", "change_description", "old_value", "new_value"],
        "direction": "Person -> Entity"
    },
    "CREATED": {
        "properties": ["timestamp", "creation_context"],
        "direction": "Person -> Entity"
    },
    "ASSIGNED_TO": {
        "properties": ["assigned_date", "assigner"],
        "direction": "Task -> Person"
    },
    "BLOCKED_BY": {
        "properties": ["block_reason", "blocked_date"],
        "direction": "Task -> Task OR Project -> Project"
    },
    "RELATED_TO": {
        "properties": ["relationship_type", "strength", "created_date"],
        "direction": "Entity -> Entity"
    },
    "COPIED_FROM": {
        "properties": ["copied_date", "copier"],
        "direction": "Document -> Document"
    },
    "PART_OF": {
        "properties": ["participation_type", "start_date"],
        "direction": "Task -> Project OR Person -> Team"
    },
    "REPORTS_TO": {
        "properties": ["reporting_type", "start_date"],
        "direction": "Person -> Person"
    }
}

# Temporal properties that all entities should have
TEMPORAL_PROPERTIES = [
    "created_at",
    "updated_at", 
    "valid_from",
    "valid_to",
    "source_system",
    "source_id",
    "confidence_score"
]

# Cypher queries to create constraints and indexes
CONSTRAINT_QUERIES = [
    # Person constraints
    "CREATE CONSTRAINT person_email_unique IF NOT EXISTS FOR (p:Person) REQUIRE p.email IS UNIQUE",
    
    # Project constraints  
    "CREATE CONSTRAINT project_name_org_unique IF NOT EXISTS FOR (p:Project) REQUIRE (p.name, p.organization_id) IS UNIQUE",
    
    # Commit constraints
    "CREATE CONSTRAINT commit_hash_unique IF NOT EXISTS FOR (c:Commit) REQUIRE c.hash IS UNIQUE",
    
    # Document constraints
    "CREATE CONSTRAINT document_url_unique IF NOT EXISTS FOR (d:Document) REQUIRE d.url IS UNIQUE"
]

INDEX_QUERIES = [
    # Person indexes
    "CREATE INDEX person_name_index IF NOT EXISTS FOR (p:Person) ON (p.name)",
    "CREATE INDEX person_department_index IF NOT EXISTS FOR (p:Person) ON (p.department)",
    
    # Project indexes
    "CREATE INDEX project_status_index IF NOT EXISTS FOR (p:Project) ON (p.status)",
    "CREATE INDEX project_priority_index IF NOT EXISTS FOR (p:Project) ON (p.priority)",
    "CREATE INDEX project_org_index IF NOT EXISTS FOR (p:Project) ON (p.organization_id)",
    
    # Task indexes
    "CREATE INDEX task_status_index IF NOT EXISTS FOR (t:Task) ON (t.status)",
    "CREATE INDEX task_priority_index IF NOT EXISTS FOR (t:Task) ON (t.priority)",
    "CREATE INDEX task_due_date_index IF NOT EXISTS FOR (t:Task) ON (t.due_date)",
    
    # Message indexes
    "CREATE INDEX message_timestamp_index IF NOT EXISTS FOR (m:Message) ON (m.timestamp)",
    "CREATE INDEX message_channel_index IF NOT EXISTS FOR (m:Message) ON (m.channel)",
    
    # Decision indexes
    "CREATE INDEX decision_date_index IF NOT EXISTS FOR (d:Decision) ON (d.decision_date)",
    
    # Commit indexes
    "CREATE INDEX commit_timestamp_index IF NOT EXISTS FOR (c:Commit) ON (c.timestamp)",
    "CREATE INDEX commit_author_index IF NOT EXISTS FOR (c:Commit) ON (c.author)",
    
    # Issue indexes
    "CREATE INDEX issue_status_index IF NOT EXISTS FOR (i:Issue) ON (i.status)",
    "CREATE INDEX issue_priority_index IF NOT EXISTS FOR (i:Issue) ON (i.priority)",
    
    # Temporal indexes
    "CREATE INDEX created_at_index IF NOT EXISTS FOR (n) ON (n.created_at)",
    "CREATE INDEX updated_at_index IF NOT EXISTS FOR (n) ON (n.updated_at)",
    "CREATE INDEX valid_from_index IF NOT EXISTS FOR (n) ON (n.valid_from)",
    "CREATE INDEX source_system_index IF NOT EXISTS FOR (n) ON (n.source_system)"
]

# Full-text search indexes
FULLTEXT_INDEXES = [
    "CREATE FULLTEXT INDEX person_search_index IF NOT EXISTS FOR (p:Person) ON EACH [p.name, p.email]",
    "CREATE FULLTEXT INDEX project_search_index IF NOT EXISTS FOR (p:Project) ON EACH [p.name, p.description]",
    "CREATE FULLTEXT INDEX task_search_index IF NOT EXISTS FOR (t:Task) ON EACH [t.title, t.description]",
    "CREATE FULLTEXT INDEX document_search_index IF NOT EXISTS FOR (d:Document) ON EACH [d.title, d.content]",
    "CREATE FULLTEXT INDEX message_search_index IF NOT EXISTS FOR (m:Message) ON EACH [m.content]",
    "CREATE FULLTEXT INDEX decision_search_index IF NOT EXISTS FOR (d:Decision) ON EACH [d.title, d.description]",
    "CREATE FULLTEXT INDEX issue_search_index IF NOT EXISTS FOR (i:Issue) ON EACH [i.title, i.description]"
]

async def setup_neo4j_schema(session):
    """Setup Neo4j schema with constraints and indexes"""
    
    # Create constraints
    for query in CONSTRAINT_QUERIES:
        await session.run(query)
    
    # Create indexes
    for query in INDEX_QUERIES:
        await session.run(query)
    
    # Create full-text search indexes
    for query in FULLTEXT_INDEXES:
        await session.run(query)
    
    print("Neo4j schema setup completed")
