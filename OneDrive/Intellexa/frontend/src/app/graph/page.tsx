"use client"

import { useState, useEffect, useRef } from "react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { 
  Brain, 
  Network, 
  Search, 
  Filter,
  ZoomIn,
  ZoomOut,
  RotateCcw,
  Download,
  Settings,
  Clock,
  Users,
  FileText,
  GitBranch
} from "lucide-react"
import { GraphData, GraphNode, GraphEdge } from "@/types"

export default function GraphPage() {
  const [graphData, setGraphData] = useState<GraphData | null>(null)
  const [selectedNode, setSelectedNode] = useState<GraphNode | null>(null)
  const [selectedEdge, setSelectedEdge] = useState<GraphEdge | null>(null)
  const [searchQuery, setSearchQuery] = useState("")
  const [isLoading, setIsLoading] = useState(true)
  const [zoom, setZoom] = useState(1)
  const [center, setCenter] = useState({ x: 0, y: 0 })
  const svgRef = useRef<SVGSVGElement>(null)

  useEffect(() => {
    // TODO: Fetch actual graph data from API
    // For now, use mock data
    const mockGraphData: GraphData = {
      nodes: [
        {
          id: "project-x",
          label: "Project X",
          type: "project",
          size: 30,
          color: "#3b82f6",
          x: 400,
          y: 300,
          properties: {
            name: "Project X",
            status: "active",
            priority: "high",
            start_date: "2024-01-15",
            team_size: 8
          }
        },
        {
          id: "john-doe",
          label: "John Doe",
          type: "person",
          size: 20,
          color: "#10b981",
          x: 200,
          y: 200,
          properties: {
            name: "John Doe",
            role: "Lead Developer",
            department: "Engineering",
            email: "john@company.com"
          }
        },
        {
          id: "sarah-chen",
          label: "Sarah Chen",
          type: "person",
          size: 20,
          color: "#10b981",
          x: 600,
          y: 200,
          properties: {
            name: "Sarah Chen",
            role: "Security Lead",
            department: "Security",
            email: "sarah@company.com"
          }
        },
        {
          id: "auth-system",
          label: "Authentication System",
          type: "system",
          size: 25,
          color: "#f59e0b",
          x: 400,
          y: 100,
          properties: {
            name: "Authentication System",
            type: "OAuth 2.0",
            status: "updated",
            last_updated: "2024-10-22"
          }
        },
        {
          id: "task-1",
          label: "Implement OAuth",
          type: "task",
          size: 15,
          color: "#8b5cf6",
          x: 300,
          y: 400,
          properties: {
            title: "Implement OAuth 2.0",
            status: "completed",
            priority: "high",
            assignee: "John Doe"
          }
        },
        {
          id: "task-2",
          label: "Security Review",
          type: "task",
          size: 15,
          color: "#8b5cf6",
          x: 500,
          y: 400,
          properties: {
            title: "Security Review",
            status: "in_progress",
            priority: "high",
            assignee: "Sarah Chen"
          }
        }
      ],
      edges: [
        {
          id: "edge-1",
          source: "john-doe",
          target: "project-x",
          type: "WORKS_ON",
          label: "works on",
          width: 2,
          color: "#6b7280",
          properties: {
            role: "Lead Developer",
            start_date: "2024-01-15",
            commitment: "full-time"
          }
        },
        {
          id: "edge-2",
          source: "sarah-chen",
          target: "project-x",
          type: "WORKS_ON",
          label: "works on",
          width: 2,
          color: "#6b7280",
          properties: {
            role: "Security Consultant",
            start_date: "2024-02-01",
            commitment: "part-time"
          }
        },
        {
          id: "edge-3",
          source: "auth-system",
          target: "project-x",
          type: "PART_OF",
          label: "part of",
          width: 2,
          color: "#6b7280",
          properties: {
            relationship_type: "system_component",
            created_date: "2024-01-20"
          }
        },
        {
          id: "edge-4",
          source: "task-1",
          target: "project-x",
          type: "PART_OF",
          label: "part of",
          width: 1,
          color: "#6b7280",
          properties: {
            relationship_type: "task",
            created_date: "2024-02-15"
          }
        },
        {
          id: "edge-5",
          source: "task-2",
          target: "project-x",
          type: "PART_OF",
          label: "part of",
          width: 1,
          color: "#6b7280",
          properties: {
            relationship_type: "task",
            created_date: "2024-02-20"
          }
        },
        {
          id: "edge-6",
          source: "john-doe",
          target: "task-1",
          type: "ASSIGNED_TO",
          label: "assigned to",
          width: 2,
          color: "#ef4444",
          properties: {
            assigned_date: "2024-02-15",
            assigner: "Mike Johnson"
          }
        },
        {
          id: "edge-7",
          source: "sarah-chen",
          target: "task-2",
          type: "ASSIGNED_TO",
          label: "assigned to",
          width: 2,
          color: "#ef4444",
          properties: {
            assigned_date: "2024-02-20",
            assigner: "Mike Johnson"
          }
        }
      ],
      total_nodes: 6,
      total_edges: 7
    }

    setTimeout(() => {
      setGraphData(mockGraphData)
      setIsLoading(false)
    }, 1000)
  }, [])

  const getNodeIcon = (type: string) => {
    switch (type) {
      case "person": return <Users className="h-4 w-4" />
      case "project": return <FileText className="h-4 w-4" />
      case "task": return <GitBranch className="h-4 w-4" />
      case "system": return <Settings className="h-4 w-4" />
      default: return <Brain className="h-4 w-4" />
    }
  }

  const handleZoomIn = () => {
    setZoom(prev => Math.min(prev * 1.2, 3))
  }

  const handleZoomOut = () => {
    setZoom(prev => Math.max(prev / 1.2, 0.3))
  }

  const handleReset = () => {
    setZoom(1)
    setCenter({ x: 0, y: 0 })
  }

  const handleNodeClick = (node: GraphNode) => {
    setSelectedNode(node)
    setSelectedEdge(null)
  }

  const handleEdgeClick = (edge: GraphEdge) => {
    setSelectedEdge(edge)
    setSelectedNode(null)
  }

  const handleSvgClick = () => {
    setSelectedNode(null)
    setSelectedEdge(null)
  }

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600">Loading knowledge graph...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-4">
            <div className="flex items-center space-x-4">
              <Network className="h-8 w-8 text-blue-600" />
              <h1 className="text-2xl font-bold text-gray-900">Knowledge Graph</h1>
            </div>
            
            <div className="flex items-center space-x-4">
              <div className="relative">
                <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
                <Input
                  placeholder="Search nodes and relationships..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  className="pl-10 w-64"
                />
              </div>
              <Button variant="outline">
                <Filter className="h-4 w-4 mr-2" />
                Filters
              </Button>
            </div>
          </div>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-4 gap-8">
          {/* Graph Visualization */}
          <div className="lg:col-span-3">
            <Card className="h-[600px]">
              <CardHeader>
                <div className="flex justify-between items-center">
                  <CardTitle>Interactive Knowledge Graph</CardTitle>
                  <div className="flex items-center space-x-2">
                    <Button variant="outline" size="sm" onClick={handleZoomIn}>
                      <ZoomIn className="h-4 w-4" />
                    </Button>
                    <Button variant="outline" size="sm" onClick={handleZoomOut}>
                      <ZoomOut className="h-4 w-4" />
                    </Button>
                    <Button variant="outline" size="sm" onClick={handleReset}>
                      <RotateCcw className="h-4 w-4" />
                    </Button>
                    <Button variant="outline" size="sm">
                      <Download className="h-4 w-4" />
                    </Button>
                  </div>
                </div>
              </CardHeader>
              <CardContent className="h-[500px] relative">
                <svg
                  ref={svgRef}
                  width="100%"
                  height="100%"
                  className="border border-gray-200 rounded cursor-move"
                  onClick={handleSvgClick}
                >
                  <g transform={`translate(${center.x}, ${center.y}) scale(${zoom})`}>
                    {/* Render edges */}
                    {graphData?.edges.map((edge) => {
                      const sourceNode = graphData.nodes.find(n => n.id === edge.source)
                      const targetNode = graphData.nodes.find(n => n.id === edge.target)
                      if (!sourceNode || !targetNode) return null

                      return (
                        <g key={edge.id}>
                          <line
                            x1={sourceNode.x}
                            y1={sourceNode.y}
                            x2={targetNode.x}
                            y2={targetNode.y}
                            stroke={edge.color || "#6b7280"}
                            strokeWidth={edge.width || 1}
                            className="cursor-pointer hover:opacity-80"
                            onClick={(e) => {
                              e.stopPropagation()
                              handleEdgeClick(edge)
                            }}
                          />
                          {edge.label && (
                            <text
                              x={(sourceNode.x! + targetNode.x!) / 2}
                              y={(sourceNode.y! + targetNode.y!) / 2}
                              textAnchor="middle"
                              fontSize="12"
                              fill="#6b7280"
                              className="pointer-events-none"
                            >
                              {edge.label}
                            </text>
                          )}
                        </g>
                      )
                    })}

                    {/* Render nodes */}
                    {graphData?.nodes.map((node) => (
                      <g key={node.id}>
                        <circle
                          cx={node.x}
                          cy={node.y}
                          r={node.size || 15}
                          fill={node.color || "#3b82f6"}
                          className="cursor-pointer hover:opacity-80"
                          onClick={(e) => {
                            e.stopPropagation()
                            handleNodeClick(node)
                          }}
                        />
                        <text
                          x={node.x}
                          y={node.y! + (node.size || 15) + 15}
                          textAnchor="middle"
                          fontSize="12"
                          fill="#374151"
                          className="pointer-events-none"
                        >
                          {node.label}
                        </text>
                      </g>
                    ))}
                  </g>
                </svg>

                {/* Graph Stats Overlay */}
                <div className="absolute top-4 left-4 bg-white/90 backdrop-blur-sm rounded-lg p-3 text-sm">
                  <div className="font-medium">Graph Statistics</div>
                  <div className="text-gray-600">
                    Nodes: {graphData?.total_nodes} | Edges: {graphData?.total_edges}
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Sidebar */}
          <div className="space-y-6">
            {/* Node/Edge Details */}
            <Card>
              <CardHeader>
                <CardTitle className="text-lg">
                  {selectedNode ? "Node Details" : selectedEdge ? "Edge Details" : "Graph Info"}
                </CardTitle>
              </CardHeader>
              <CardContent>
                {selectedNode ? (
                  <div className="space-y-4">
                    <div className="flex items-center space-x-2">
                      {getNodeIcon(selectedNode.type)}
                      <span className="font-medium">{selectedNode.label}</span>
                    </div>
                    <div className="text-sm text-gray-600">
                      Type: <span className="font-medium">{selectedNode.type}</span>
                    </div>
                    {selectedNode.properties && (
                      <div className="space-y-2">
                        <div className="text-sm font-medium">Properties:</div>
                        {Object.entries(selectedNode.properties).map(([key, value]) => (
                          <div key={key} className="text-sm">
                            <span className="font-medium">{key}:</span> {String(value)}
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                ) : selectedEdge ? (
                  <div className="space-y-4">
                    <div className="text-sm">
                      <span className="font-medium">{selectedEdge.source}</span>
                      <span className="mx-2">→</span>
                      <span className="font-medium">{selectedEdge.target}</span>
                    </div>
                    <div className="text-sm text-gray-600">
                      Relationship: <span className="font-medium">{selectedEdge.type}</span>
                    </div>
                    {selectedEdge.label && (
                      <div className="text-sm">
                        Label: <span className="font-medium">{selectedEdge.label}</span>
                      </div>
                    )}
                    {selectedEdge.properties && (
                      <div className="space-y-2">
                        <div className="text-sm font-medium">Properties:</div>
                        {Object.entries(selectedEdge.properties).map(([key, value]) => (
                          <div key={key} className="text-sm">
                            <span className="font-medium">{key}:</span> {String(value)}
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                ) : (
                  <div className="text-sm text-gray-600">
                    Click on a node or edge to view details
                  </div>
                )}
              </CardContent>
            </Card>

            {/* Legend */}
            <Card>
              <CardHeader>
                <CardTitle className="text-lg">Legend</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  <div className="flex items-center space-x-2">
                    <div className="w-4 h-4 bg-blue-500 rounded-full"></div>
                    <span className="text-sm">Project</span>
                  </div>
                  <div className="flex items-center space-x-2">
                    <div className="w-4 h-4 bg-green-500 rounded-full"></div>
                    <span className="text-sm">Person</span>
                  </div>
                  <div className="flex items-center space-x-2">
                    <div className="w-4 h-4 bg-yellow-500 rounded-full"></div>
                    <span className="text-sm">System</span>
                  </div>
                  <div className="flex items-center space-x-2">
                    <div className="w-4 h-4 bg-purple-500 rounded-full"></div>
                    <span className="text-sm">Task</span>
                  </div>
                </div>
              </CardContent>
            </Card>

            {/* Timeline Controls */}
            <Card>
              <CardHeader>
                <CardTitle className="text-lg">Timeline</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  <div className="flex items-center space-x-2">
                    <Clock className="h-4 w-4 text-gray-500" />
                    <span className="text-sm">View graph at specific time</span>
                  </div>
                  <Input
                    type="date"
                    className="w-full"
                  />
                  <Button variant="outline" className="w-full">
                    Apply Time Filter
                  </Button>
                </div>
              </CardContent>
            </Card>
          </div>
        </div>
      </div>
    </div>
  )
}
