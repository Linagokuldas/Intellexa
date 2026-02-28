"use client"

import { useState } from "react"
import { useRouter } from "next/navigation"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { ArrowLeft, Plus } from "lucide-react"
import Link from "next/link"

export default function NewIntegrationPage() {
  const router = useRouter()
  const [integrationType, setIntegrationType] = useState("")
  const [configuration, setConfiguration] = useState<Record<string, string>>({})
  const [isLoading, setIsLoading] = useState(false)

  const integrationTypes = [
    {
      value: "slack",
      label: "Slack",
      description: "Connect your Slack workspace to ingest messages and channels",
      icon: "💬"
    },
    {
      value: "jira",
      label: "Jira", 
      description: "Connect your Jira instance to ingest issues and projects",
      icon: "🐟"
    },
    {
      value: "confluence",
      label: "Confluence",
      description: "Connect your Confluence wiki to ingest pages and documentation",
      icon: "📚"
    }
  ]

  const handleConfigurationChange = (field: string, value: string) => {
    setConfiguration(prev => ({
      ...prev,
      [field]: value
    }))
  }

  const handleSubmit = async (e: React.FormEvent) => {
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

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-4">
            <div className="flex items-center space-x-4">
              <Link href="/dashboard">
                <Button variant="ghost" size="sm">
                  ← Back to Integrations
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
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="text-xl font-semibold mb-4">Select Integration Type</h2>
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
                    <div className="text-2xl">{type.icon}</div>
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
          </div>

          {/* Configuration */}
          {integrationType && (
            <div className="bg-white rounded-lg shadow p-6">
              <h2 className="text-xl font-semibold mb-4">
                Configure {integrationTypes.find(t => t.value === integrationType)?.label}
              </h2>
              
              <div className="space-y-4">
                {integrationType === "slack" && (
                  <>
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        Bot Token
                      </label>
                      <Input
                        type="password"
                        placeholder="xoxb-..."
                        value={configuration.bot_token || ""}
                        onChange={(e) => handleConfigurationChange("bot_token", e.target.value)}
                      />
                      <p className="text-sm text-gray-500 mt-1">
                        Create a Slack app and get your bot token from the Slack API dashboard
                      </p>
                    </div>
                    
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        Channels
                      </label>
                      <Input
                        placeholder="C1234567890,C0987654321"
                        value={configuration.channels || ""}
                        onChange={(e) => handleConfigurationChange("channels", e.target.value)}
                      />
                      <p className="text-sm text-gray-500 mt-1">
                        Comma-separated list of channel IDs to monitor
                      </p>
                    </div>
                  </>
                )}
                
                {integrationType === "jira" && (
                  <>
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        Jira URL
                      </label>
                      <Input
                        placeholder="https://your-domain.atlassian.net"
                        value={configuration.url || ""}
                        onChange={(e) => handleConfigurationChange("url", e.target.value)}
                      />
                    </div>
                    
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        Username
                      </label>
                      <Input
                        type="email"
                        placeholder="user@company.com"
                        value={configuration.username || ""}
                        onChange={(e) => handleConfigurationChange("username", e.target.value)}
                      />
                    </div>
                    
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        API Token
                      </label>
                      <Input
                        type="password"
                        placeholder="Your Jira API token"
                        value={configuration.api_token || ""}
                        onChange={(e) => handleConfigurationChange("api_token", e.target.value)}
                      />
                    </div>
                  </>
                )}
              </div>

              <div className="flex items-center space-x-4">
                <Button
                  type="button"
                  variant="outline"
                  onClick={() => alert("Test connection coming soon!")}
                >
                  Test Connection
                </Button>
                
                <Button
                  type="submit"
                  disabled={!integrationType || isLoading}
                >
                  {isLoading ? "Creating..." : "Create Integration"}
                </Button>
              </div>
            </div>
          )}

          {/* Help Section */}
          {integrationType && (
            <div className="bg-white rounded-lg shadow p-6">
              <h3 className="text-lg font-semibold mb-4">Need Help?</h3>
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
            </div>
          )}
        </form>
      </main>
    </div>
  )
}
