"use client"

import { useState, useEffect } from "react"
import Link from "next/link"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { 
  Database, 
  Plus, 
  Settings, 
  RefreshCw, 
  CheckCircle, 
  XCircle, 
  AlertTriangle,
  Clock,
  ExternalLink
} from "lucide-react"
import { Integration } from "@/types"

export default function IntegrationsPage() {
  const [integrations, setIntegrations] = useState<Integration[]>([])
  const [isLoading, setIsLoading] = useState(true)
  const [syncing, setSyncing] = useState<string | null>(null)

  useEffect(() => {
    // TODO: Fetch actual integrations from API
    // For now, use mock data
    const mockIntegrations: Integration[] = [
      {
        id: "1",
        type: "slack",
        name: "Slack Workspace",
        status: "connected",
        lastSync: "2024-02-20T15:30:00Z",
        configuration: {
          bot_token: "xoxb-***",
          channels: ["C1234567890", "C0987654321"]
        },
        organizationId: "org-123"
      },
      {
        id: "2",
        type: "jira",
        name: "Jira Instance",
        status: "connected",
        lastSync: "2024-02-20T14:45:00Z",
        configuration: {
          url: "https://company.atlassian.net",
          username: "user@company.com",
          projects: ["PROJ", "TECH", "SEC"]
        },
        organizationId: "org-123"
      },
      {
        id: "3",
        type: "confluence",
        name: "Confluence Wiki",
        status: "disconnected",
        configuration: {},
        organizationId: "org-123"
      },
      {
        id: "4",
        type: "github",
        name: "GitHub Organization",
        status: "connected",
        lastSync: "2024-02-20T16:00:00Z",
        configuration: {
          repositories: ["company/frontend", "company/backend", "company/docs"]
        },
        organizationId: "org-123"
      },
      {
        id: "5",
        type: "google_drive",
        name: "Google Drive",
        status: "error",
        lastSync: "2024-02-18T10:00:00Z",
        configuration: {
          folders: ["folder123", "folder456"]
        },
        organizationId: "org-123"
      }
    ]

    setTimeout(() => {
      setIntegrations(mockIntegrations)
      setIsLoading(false)
    }, 1000)
  }, [])

  const handleSync = async (integrationId: string) => {
    setSyncing(integrationId)
    
    try {
      // TODO: Implement actual sync API call
      await new Promise(resolve => setTimeout(resolve, 2000))
      
      // Update last sync time
      setIntegrations(prev => prev.map(integration => 
        integration.id === integrationId 
          ? { ...integration, lastSync: new Date().toISOString(), status: "connected" }
          : integration
      ))
    } catch (error) {
      console.error("Sync failed:", error)
    } finally {
      setSyncing(null)
    }
  }

  const handleTestConnection = async (integrationId: string) => {
    try {
      // TODO: Implement actual connection test API call
      await new Promise(resolve => setTimeout(resolve, 1000))
      alert("Connection test successful!")
    } catch (error) {
      console.error("Connection test failed:", error)
      alert("Connection test failed!")
    }
  }

  const getStatusIcon = (status: string) => {
    switch (status) {
      case "connected":
        return <CheckCircle className="h-5 w-5 text-green-500" />
      case "disconnected":
        return <XCircle className="h-5 w-5 text-gray-400" />
      case "error":
        return <AlertTriangle className="h-5 w-5 text-red-500" />
      default:
        return <Clock className="h-5 w-5 text-yellow-500" />
    }
  }

  const getStatusText = (status: string) => {
    switch (status) {
      case "connected":
        return "Connected"
      case "disconnected":
        return "Disconnected"
      case "error":
        return "Error"
      default:
        return "Unknown"
    }
  }

  const getIntegrationIcon = (type: string) => {
    const iconClass = "h-8 w-8"
    switch (type) {
      case "slack":
        return (
          <div className={`${iconClass} bg-purple-100 rounded-lg p-2 flex items-center justify-center`}>
            <span className="text-purple-600 font-bold">S</span>
          </div>
        )
      case "jira":
        return (
          <div className={`${iconClass} bg-blue-100 rounded-lg p-2 flex items-center justify-center`}>
            <span className="text-blue-600 font-bold">J</span>
          </div>
        )
      case "confluence":
        return (
          <div className={`${iconClass} bg-blue-100 rounded-lg p-2 flex items-center justify-center`}>
            <span className="text-blue-600 font-bold">C</span>
          </div>
        )
      case "github":
        return (
          <div className={`${iconClass} bg-gray-100 rounded-lg p-2 flex items-center justify-center`}>
            <span className="text-gray-600 font-bold">G</span>
          </div>
        )
      case "google_drive":
        return (
          <div className={`${iconClass} bg-green-100 rounded-lg p-2 flex items-center justify-center`}>
            <span className="text-green-600 font-bold">G</span>
          </div>
        )
      case "notion":
        return (
          <div className={`${iconClass} bg-gray-100 rounded-lg p-2 flex items-center justify-center`}>
            <span className="text-gray-600 font-bold">N</span>
          </div>
        )
      default:
        return <Database className={iconClass} />
    }
  }

  const formatLastSync = (dateString: string) => {
    if (!dateString) return "Never"
    
    const date = new Date(dateString)
    const now = new Date()
    const diffInHours = Math.floor((now.getTime() - date.getTime()) / (1000 * 60 * 60))
    
    if (diffInHours < 1) return "Just now"
    if (diffInHours < 24) return `${diffInHours}h ago`
    return `${Math.floor(diffInHours / 24)}d ago`
  }

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600">Loading integrations...</p>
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
              <Database className="h-8 w-8 text-blue-600" />
              <h1 className="text-2xl font-bold text-gray-900">Integrations</h1>
            </div>
            
            <Link href="/integrations/new">
              <Button>
                <Plus className="h-4 w-4 mr-2" />
                Add Integration
              </Button>
            </Link>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Overview Cards */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Connected</CardTitle>
              <CheckCircle className="h-4 w-4 text-green-500" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {integrations.filter(i => i.status === "connected").length}
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Disconnected</CardTitle>
              <XCircle className="h-4 w-4 text-gray-400" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {integrations.filter(i => i.status === "disconnected").length}
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Errors</CardTitle>
              <AlertTriangle className="h-4 w-4 text-red-500" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold text-red-600">
                {integrations.filter(i => i.status === "error").length}
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Total</CardTitle>
              <Database className="h-4 w-4 text-blue-500" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{integrations.length}</div>
            </CardContent>
          </Card>
        </div>

        {/* Integration List */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {integrations.map((integration) => (
            <Card key={integration.id} className="relative">
              <CardHeader>
                <div className="flex items-start justify-between">
                  <div className="flex items-center space-x-3">
                    {getIntegrationIcon(integration.type)}
                    <div>
                      <CardTitle className="text-lg">{integration.name}</CardTitle>
                      <CardDescription className="capitalize">
                        {integration.type.replace("_", " ")}
                      </CardDescription>
                    </div>
                  </div>
                  
                  <div className="flex items-center space-x-2">
                    {getStatusIcon(integration.status)}
                    <span className="text-sm font-medium">
                      {getStatusText(integration.status)}
                    </span>
                  </div>
                </div>
              </CardHeader>
              
              <CardContent className="space-y-4">
                <div className="flex items-center justify-between text-sm">
                  <span className="text-gray-600">Last sync:</span>
                  <span className="font-medium">
                    {formatLastSync(integration.lastSync || "")}
                  </span>
                </div>

                {integration.status === "error" && (
                  <div className="bg-red-50 border border-red-200 rounded-lg p-3">
                    <div className="flex items-center space-x-2 text-red-700">
                      <AlertTriangle className="h-4 w-4" />
                      <span className="text-sm font-medium">Connection Error</span>
                    </div>
                    <p className="text-red-600 text-sm mt-1">
                      Failed to authenticate. Please check your credentials.
                    </p>
                  </div>
                )}

                <div className="flex space-x-2">
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => handleTestConnection(integration.id)}
                    disabled={integration.status === "disconnected"}
                  >
                    <ExternalLink className="h-4 w-4 mr-2" />
                    Test
                  </Button>
                  
                  <Button
                    size="sm"
                    onClick={() => handleSync(integration.id)}
                    disabled={integration.status === "disconnected" || syncing === integration.id}
                  >
                    {syncing === integration.id ? (
                      <>
                        <RefreshCw className="h-4 w-4 mr-2 animate-spin" />
                        Syncing...
                      </>
                    ) : (
                      <>
                        <RefreshCw className="h-4 w-4 mr-2" />
                        Sync Now
                      </>
                    )}
                  </Button>
                  
                  <Button
                    variant="outline"
                    size="sm"
                  >
                    <Settings className="h-4 w-4" />
                  </Button>
                </div>

                {/* Configuration Summary */}
                {Object.keys(integration.configuration).length > 0 && (
                  <div className="border-t pt-4">
                    <h4 className="text-sm font-medium mb-2">Configuration:</h4>
                    <div className="text-xs text-gray-600 space-y-1">
                      {Object.entries(integration.configuration).map(([key, value]) => (
                        <div key={key} className="flex justify-between">
                          <span className="capitalize">{key.replace("_", " ")}:</span>
                          <span>
                            {Array.isArray(value) 
                              ? `${value.length} items` 
                              : typeof value === "string" && value.includes("***")
                                ? "***"
                                : String(value)
                            }
                          </span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </CardContent>
            </Card>
          ))}
        </div>

        {/* Empty State */}
        {integrations.length === 0 && (
          <div className="text-center py-12">
            <Database className="h-16 w-16 text-gray-300 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">No integrations yet</h3>
            <p className="text-gray-600 mb-6">
              Connect your tools to start building your knowledge graph
            </p>
            <Link href="/integrations/new">
              <Button>
                <Plus className="h-4 w-4 mr-2" />
                Add Your First Integration
              </Button>
            </Link>
          </div>
        )}
      </main>
    </div>
  )
}
