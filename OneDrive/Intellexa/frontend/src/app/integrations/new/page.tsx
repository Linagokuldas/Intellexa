"use client"

import { useState } from "react"
import { useRouter } from "next/navigation"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Textarea } from "@/components/ui/textarea"
import { Checkbox } from "@/components/ui/checkbox"
import { ArrowLeft, Plus, TestTube } from "lucide-react"
import Link from "next/link"

type ConfigurationField = string | string[]
type Configuration = Record<string, ConfigurationField>

export default function NewIntegrationPage() {
  const router = useRouter()
  const [integrationType, setIntegrationType] = useState("")
  const [configuration, setConfiguration] = useState<Configuration>({})
  const [isLoading, setIsLoading] = useState(false)

  const integrationTypes = [
    {
      value: "slack",
      label: "Slack",
      description: "Connect your Slack workspace to ingest messages and channels",
      icon: "💬",
      color: "bg-purple-100 text-purple-700"
    },
    {
      value: "jira",
      label: "Jira",
      description: "Connect your Jira instance to ingest issues and projects",
      icon: "🐟",
      color: "bg-blue-100 text-blue-700"
    },
    {
      value: "confluence",
      label: "Confluence",
      description: "Connect your Confluence wiki to ingest pages and documentation",
      icon: "📚",
      color: "bg-blue-100 text-blue-700"
    },
    {
      value: "github",
      label: "GitHub",
      description: "Connect your GitHub repositories to ingest commits and pull requests",
      icon: "🐙",
      color: "bg-gray-100 text-gray-700"
    },
    {
      value: "google_drive",
      label: "Google Drive",
      description: "Connect your Google Drive to ingest documents and files",
      icon: "📁",
      color: "bg-green-100 text-green-700"
    },
    {
      value: "notion",
      label: "Notion",
      description: "Connect your Notion workspace to ingest pages and databases",
      icon: "📝",
      color: "bg-gray-100 text-gray-700"
    }
  ]

  const handleConfigurationChange = (field: string, value: ConfigurationField) => {
    setConfiguration(prev => ({
      ...prev,
      [field]: value
    }))
  }

  const getConfigurationFields = () => {
    switch (integrationType) {
      case "slack":
        return (
          <>
            <div className="space-y-2">
              <Label htmlFor="bot_token">Bot Token</Label>
              <Input
                id="bot_token"
                type="password"
                placeholder="xoxb-..."
                value={configuration.bot_token || ""}
                onChange={(e) => handleConfigurationChange("bot_token", e.target.value)}
              />
              <p className="text-sm text-gray-500">
                Create a Slack app and get your bot token from the Slack API dashboard
              </p>
            </div>
            
            <div className="space-y-2">
              <Label htmlFor="channels">Channels</Label>
              <Input
                id="channels"
                placeholder="C1234567890,C0987654321"
                value={configuration.channels || ""}
                onChange={(e) => handleConfigurationChange("channels", e.target.value)}
              />
              <p className="text-sm text-gray-500">
                Comma-separated list of channel IDs to monitor
              </p>
            </div>
          </>
        )
      
      case "jira":
        return (
          <>
            <div className="space-y-2">
              <Label htmlFor="url">Jira URL</Label>
              <Input
                id="url"
                placeholder="https://your-domain.atlassian.net"
                value={configuration.url || ""}
                onChange={(e) => handleConfigurationChange("url", e.target.value)}
              />
            </div>
            
            <div className="space-y-2">
              <Label htmlFor="username">Username</Label>
              <Input
                id="username"
                type="email"
                placeholder="user@company.com"
                value={configuration.username || ""}
                onChange={(e) => handleConfigurationChange("username", e.target.value)}
              />
            </div>
            
            <div className="space-y-2">
              <Label htmlFor="api_token">API Token</Label>
              <Input
                id="api_token"
                type="password"
                placeholder="Your Jira API token"
                value={configuration.api_token || ""}
                onChange={(e) => handleConfigurationChange("api_token", e.target.value)}
              />
              <p className="text-sm text-gray-500">
                Create an API token in your Jira account settings
              </p>
            </div>
            
            <div className="space-y-2">
              <Label htmlFor="projects">Projects</Label>
              <Input
                id="projects"
                placeholder="PROJ,TECH,SEC"
                value={configuration.projects || ""}
                onChange={(e) => handleConfigurationChange("projects", e.target.value)}
              />
              <p className="text-sm text-gray-500">
                Comma-separated list of project keys to monitor
              </p>
            </div>
          </>
        )
      
      case "confluence":
        return (
          <>
            <div className="space-y-2">
              <Label htmlFor="url">Confluence URL</Label>
              <Input
                id="url"
                placeholder="https://your-domain.atlassian.net/wiki"
                value={configuration.url || ""}
                onChange={(e) => handleConfigurationChange("url", e.target.value)}
              />
            </div>
            
            <div className="space-y-2">
              <Label htmlFor="username">Username</Label>
              <Input
                id="username"
                type="email"
                placeholder="user@company.com"
                value={configuration.username || ""}
                onChange={(e) => handleConfigurationChange("username", e.target.value)}
              />
            </div>
            
            <div className="space-y-2">
              <Label htmlFor="api_token">API Token</Label>
              <Input
                id="api_token"
                type="password"
                placeholder="Your Confluence API token"
                value={configuration.api_token || ""}
                onChange={(e) => handleConfigurationChange("api_token", e.target.value)}
              />
            </div>
            
            <div className="space-y-2">
              <Label htmlFor="spaces">Spaces</Label>
              <Input
                id="spaces"
                placeholder="TECH,SEC,DOC"
                value={configuration.spaces || ""}
                onChange={(e) => handleConfigurationChange("spaces", e.target.value)}
              />
              <p className="text-sm text-gray-500">
                Comma-separated list of space keys to monitor
              </p>
            </div>
          </>
        )
      
      case "github":
        return (
          <>
            <div className="space-y-2">
              <Label htmlFor="token">GitHub Token</Label>
              <Input
                id="token"
                type="password"
                placeholder="ghp_..."
                value={configuration.token || ""}
                onChange={(e) => handleConfigurationChange("token", e.target.value)}
              />
              <p className="text-sm text-gray-500">
                Create a personal access token with appropriate permissions
              </p>
            </div>
            
            <div className="space-y-2">
              <Label htmlFor="repositories">Repositories</Label>
              <Input
                id="repositories"
                placeholder="company/frontend,company/backend"
                value={configuration.repositories || ""}
                onChange={(e) => handleConfigurationChange("repositories", e.target.value)}
              />
              <p className="text-sm text-gray-500">
                Comma-separated list of repositories to monitor
              </p>
            </div>
          </>
        )
      
      case "google_drive":
        return (
          <>
            <div className="space-y-2">
              <Label htmlFor="credentials">Credentials</Label>
              <Textarea
                id="credentials"
                placeholder='{"web": {"client_id": "...", "client_secret": "..."}}'
                value={configuration.credentials || ""}
                onChange={(e) => handleConfigurationChange("credentials", e.target.value)}
                rows={4}
                className="font-mono text-sm"
              />
              <p className="text-sm text-gray-500">
                JSON format credentials from Google Cloud Console
              </p>
            </div>
            
            <div className="space-y-2">
              <Label htmlFor="folders">Folders</Label>
              <Input
                id="folders"
                placeholder="folder123,folder456"
                value={configuration.folders || ""}
                onChange={(e) => handleConfigurationChange("folders", e.target.value)}
              />
              <p className="text-sm text-gray-500">
                Comma-separated list of folder IDs to monitor
              </p>
            </div>
          </>
        )
      
      case "notion":
        return (
          <>
            <div className="space-y-2">
              <Label htmlFor="token">Notion Token</Label>
              <Input
                id="token"
                type="password"
                placeholder="secret_..."
                value={configuration.token || ""}
                onChange={(e) => handleConfigurationChange("token", e.target.value)}
              />
              <p className="text-sm text-gray-500">
                Create an integration token in your Notion settings
              </p>
            </div>
            
            <div className="space-y-2">
              <Label htmlFor="databases">Databases</Label>
              <Input
                id="databases"
                placeholder="database123,database456"
                value={configuration.databases || ""}
                onChange={(e) => handleConfigurationChange("databases", e.target.value)}
              />
              <p className="text-sm text-gray-500">
                Comma-separated list of database IDs to monitor
              </p>
            </div>
            
            <div className="space-y-2">
              <Label htmlFor="pages">Pages</Label>
              <Input
                id="pages"
                placeholder="page123,page456"
                value={configuration.pages || ""}
                onChange={(e) => handleConfigurationChange("pages", e.target.value)}
              />
              <p className="text-sm text-gray-500">
                Comma-separated list of page IDs to monitor
              </p>
            </div>
          </>
        )
      
      default:
        return null
    }
  }

  const handleSubmit = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault()
    
    if (!integrationType) {
      alert("Please select an integration type")
      return
    }

    setIsLoading(true)

    try {
      // TODO: Implement actual API call
      await new Promise(resolve => setTimeout(resolve, 2000))
      
      alert("Integration created successfully!")
      router.push("/integrations")
    } catch (error) {
      console.error("Failed to create integration:", error)
      alert("Failed to create integration. Please try again.")
    } finally {
      setIsLoading(false)
    }
  }

  const handleTestConnection = async () => {
    if (!integrationType) {
      alert("Please select an integration type first")
      return
    }

    try {
      // TODO: Implement actual connection test
      await new Promise(resolve => setTimeout(resolve, 1000))
      alert("Connection test successful!")
    } catch (error) {
      console.error("Connection test failed:", error)
      alert("Connection test failed. Please check your configuration.")
    }
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-4">
            <div className="flex items-center space-x-4">
              <Link href="/dashboard">
                <Button variant="ghost" size="sm">
                  <ArrowLeft className="h-4 w-4 mr-2" />
                  Back to Integrations
                </Button>
              </Link>
              <h1 className="text-2xl font-bold text-gray-900">Add New Integration</h1>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <form onSubmit={handleSubmit} className="space-y-8">
          {/* Integration Type Selection */}
          <Card>
            <CardHeader>
              <CardTitle>Select Integration Type</CardTitle>
              <CardDescription>
                Choose the platform you want to connect to Intellexa
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {integrationTypes.map((type) => (
                  <div
                    key={type.value}
                    className={`relative cursor-pointer rounded-lg border-2 p-4 transition-colors ${
                      integrationType === type.value
                        ? "border-blue-500 bg-blue-50"
                        : "border-gray-200 hover:border-gray-300"
                    }`}
                    onClick={() => setIntegrationType(type.value)}
                  >
                    <div className="flex items-center space-x-3">
                      <div className={`text-2xl ${type.color} rounded-lg p-2`}>
                        {type.icon}
                      </div>
                      <div>
                        <h3 className="font-semibold text-gray-900">{type.label}</h3>
                        <p className="text-sm text-gray-600 mt-1">{type.description}</p>
                      </div>
                    </div>
                    
                    {integrationType === type.value && (
                      <div className="absolute top-2 right-2">
                        <div className="w-3 h-3 bg-blue-500 rounded-full"></div>
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>

          {/* Configuration */}
          {integrationType && (
            <Card>
              <CardHeader>
                <CardTitle>Configuration</CardTitle>
                <CardDescription>
                  Enter the required credentials and settings for {integrationTypes.find(t => t.value === integrationType)?.label}
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-6">
                {getConfigurationFields()}
                
                <div className="flex items-center space-x-4">
                  <Button
                    type="button"
                    variant="outline"
                    onClick={handleTestConnection}
                    disabled={!integrationType}
                  >
                    <TestTube className="h-4 w-4 mr-2" />
                    Test Connection
                  </Button>
                  
                  <Button
                    type="submit"
                    disabled={!integrationType || isLoading}
                  >
                    {isLoading ? "Creating..." : "Create Integration"}
                  </Button>
                </div>
              </CardContent>
            </Card>
          )}

          {/* Help Section */}
          {integrationType && (
            <Card>
              <CardHeader>
                <CardTitle>Need Help?</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4 text-sm">
                  <div>
                    <h4 className="font-medium text-gray-900 mb-2">Documentation</h4>
                    <p className="text-gray-600">
                      Check our integration guides for step-by-step setup instructions
                    </p>
                    <Button variant="link" className="p-0 h-auto">
                      View Documentation →
                    </Button>
                  </div>
                  
                  <div>
                    <h4 className="font-medium text-gray-900 mb-2">Support</h4>
                    <p className="text-gray-600">
                      Need help setting up your integration? Contact our support team.
                    </p>
                    <Button variant="link" className="p-0 h-auto">
                      Contact Support →
                    </Button>
                  </div>
                </div>
              </CardContent>
            </Card>
          )}
        </form>
      </main>
    </div>
  )
}
