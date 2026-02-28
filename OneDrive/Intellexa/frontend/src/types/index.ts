// User and Organization Types
export interface User {
  id: string
  email: string
  name: string
  avatar?: string
  role: UserRole
  organizationId: string
  createdAt: string
  updatedAt: string
}

export interface Organization {
  id: string
  name: string
  domain?: string
  logo?: string
  plan: 'free' | 'pro' | 'enterprise'
  createdAt: string
  updatedAt: string
}

export type UserRole = 'admin' | 'manager' | 'member' | 'viewer'

// Knowledge Graph Types
export interface KnowledgeNode {
  id: string
  type: NodeType
  properties: Record<string, any>
  createdAt: string
  updatedAt: string
  source: string
  confidence: number
}

export type NodeType = 
  | 'person'
  | 'project' 
  | 'task'
  | 'document'
  | 'message'
  | 'decision'
  | 'deadline'
  | 'requirement'
  | 'commit'
  | 'issue'
  | 'system'

export interface KnowledgeEdge {
  id: string
  sourceId: string
  targetId: string
  type: EdgeType
  properties: Record<string, any>
  createdAt: string
  validFrom: string
  validTo?: string
  source: string
  confidence: number
}

export type EdgeType =
  | 'WORKS_ON'
  | 'UPDATED'
  | 'MENTIONS'
  | 'DEPENDS_ON'
  | 'CHANGED'
  | 'CREATED'
  | 'ASSIGNED_TO'
  | 'BLOCKED_BY'
  | 'RELATED_TO'
  | 'COPIED_FROM'
  | 'PART_OF'

// Integration Types
export interface Integration {
  id: string
  type: IntegrationType
  name: string
  status: 'connected' | 'disconnected' | 'error'
  lastSync?: string
  configuration: Record<string, any>
  organizationId: string
}

export type IntegrationType = 
  | 'slack'
  | 'jira'
  | 'confluence'
  | 'github'
  | 'google_drive'
  | 'notion'

// AI Chat Types
export interface ChatMessage {
  id: string
  role: 'user' | 'assistant'
  content: string
  timestamp: string
  sources?: SourceReference[]
  confidence?: number
  filters?: ChatFilters
}

export interface SourceReference {
  id: string
  type: string
  title: string
  url?: string
  snippet: string
  timestamp: string
  confidence: number
}

export interface ChatFilters {
  timeRange?: {
    start: string
    end: string
  }
  project?: string
  team?: string
  source?: IntegrationType
}

// Dashboard Types
export interface DashboardMetrics {
  connectedSources: number
  knowledgeNodes: number
  recentChanges: number
  riskSignals: number
  activeProjects: number
  teamMembers: number
}

export interface ActivityItem {
  id: string
  type: 'requirement_changed' | 'deadline_updated' | 'task_created' | 'decision_made'
  description: string
  projectName: string
  timestamp: string
  severity: 'low' | 'medium' | 'high'
  userId?: string
}

// Timeline Types
export interface TimelineEvent {
  id: string
  timestamp: string
  type: string
  description: string
  entities: string[]
  impact: 'low' | 'medium' | 'high'
  sources: SourceReference[]
}

// Insights Types
export interface Insight {
  id: string
  type: 'bottleneck' | 'risk' | 'opportunity' | 'trend'
  title: string
  description: string
  severity: 'low' | 'medium' | 'high'
  entities: string[]
  recommendations: string[]
  generatedAt: string
}

// API Response Types
export interface ApiResponse<T> {
  success: boolean
  data?: T
  error?: string
  message?: string
}

export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  pageSize: number
  hasNext: boolean
  hasPrev: boolean
}

// Graph Visualization Types
export interface GraphData {
  nodes: GraphNode[]
  edges: GraphEdge[]
  total_nodes?: number
  total_edges?: number
}

export interface GraphNode {
  id: string
  label: string
  type: NodeType
  size?: number
  color?: string
  x?: number
  y?: number
  properties?: Record<string, any>
}

export interface GraphEdge {
  id: string
  source: string
  target: string
  type: EdgeType
  label?: string
  width?: number
  color?: string
  properties?: Record<string, any>
}
