"use client"

import { useState, useEffect, useRef } from "react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { 
  Send, 
  Brain, 
  User, 
  Clock, 
  FileText, 
  Filter,
  Calendar,
  Users,
  Database
} from "lucide-react"
import { ChatMessage, ChatFilters } from "@/types"

export default function ChatPage() {
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [inputMessage, setInputMessage] = useState("")
  const [isLoading, setIsLoading] = useState(false)
  const [showFilters, setShowFilters] = useState(false)
  const [filters, setFilters] = useState<ChatFilters>({})
  const messagesEndRef = useRef<HTMLDivElement>(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const handleSendMessage = async () => {
    if (!inputMessage.trim()) return

    const userMessage: ChatMessage = {
      id: Date.now().toString(),
      role: "user",
      content: inputMessage,
      timestamp: new Date().toISOString(),
      filters: filters
    }

    setMessages(prev => [...prev, userMessage])
    setInputMessage("")
    setIsLoading(true)

    try {
      // TODO: Implement actual API call
      // For now, simulate AI response
      await new Promise(resolve => setTimeout(resolve, 2000))

      const aiResponse: ChatMessage = {
        id: (Date.now() + 1).toString(),
        role: "assistant",
        content: `Based on your question "${inputMessage}", I found several relevant pieces of information in your organization's knowledge graph:

The authentication system for Project X was updated last week based on security team feedback. The change involved moving from JWT tokens to OAuth 2.0 with refresh tokens to improve security and user experience.

Key stakeholders involved:
- Security Team (led by Sarah Chen)
- Development Team (John Doe as lead developer)
- Product Management (Mike Johnson)

The decision was made during the sprint planning meeting on October 15th, with implementation completed on October 22nd. This change impacts all user-facing applications and requires updates to the mobile apps as well.

Would you like me to provide more specific details about any aspect of this change?`,
        timestamp: new Date().toISOString(),
        confidence: 0.92,
        sources: [
          {
            id: "source-1",
            type: "slack_message",
            title: "Discussion about Project X requirements",
            url: "https://company.slack.com/archives/C123/p1697356800",
            snippet: "The team decided to change the authentication flow based on security audit recommendations...",
            timestamp: new Date(Date.now() - 2 * 24 * 60 * 60 * 1000).toISOString(),
            confidence: 0.95
          },
          {
            id: "source-2",
            type: "jira_ticket",
            title: "PROJ-123: Update authentication requirements",
            url: "https://company.atlassian.net/browse/PROJ-123",
            snippet: "Requirements for the new authentication system were updated to include OAuth 2.0 implementation...",
            timestamp: new Date(Date.now() - 5 * 24 * 60 * 60 * 1000).toISOString(),
            confidence: 0.88
          }
        ]
      }

      setMessages(prev => [...prev, aiResponse])
    } catch (error) {
      console.error("Error sending message:", error)
    } finally {
      setIsLoading(false)
    }
  }

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault()
      handleSendMessage()
    }
  }

  const formatTime = (timestamp: string) => {
    return new Date(timestamp).toLocaleTimeString([], { 
      hour: '2-digit', 
      minute: '2-digit' 
    })
  }

  const getSourceIcon = (type: string) => {
    switch (type) {
      case "slack_message": return <Users className="h-4 w-4" />
      case "jira_ticket": return <FileText className="h-4 w-4" />
      case "document": return <FileText className="h-4 w-4" />
      default: return <Database className="h-4 w-4" />
    }
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-4">
            <div className="flex items-center space-x-4">
              <Brain className="h-8 w-8 text-blue-600" />
              <h1 className="text-2xl font-bold text-gray-900">AI Knowledge Assistant</h1>
            </div>
            
            <div className="flex items-center space-x-4">
              <Button
                variant="outline"
                onClick={() => setShowFilters(!showFilters)}
              >
                <Filter className="h-4 w-4 mr-2" />
                Filters
              </Button>
            </div>
          </div>
        </div>
      </header>

      {/* Filters Panel */}
      {showFilters && (
        <div className="bg-white border-b border-gray-200">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
            <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  <Calendar className="h-4 w-4 inline mr-1" />
                  Time Range
                </label>
                <select 
                  className="w-full p-2 border border-gray-300 rounded-md"
                  value={filters.timeRange?.start || ""}
                  onChange={(e) => setFilters(prev => ({
                    ...prev,
                    timeRange: e.target.value ? {
                      start: e.target.value,
                      end: new Date().toISOString()
                    } : undefined
                  }))}
                >
                  <option value="">All time</option>
                  <option value="7">Last 7 days</option>
                  <option value="30">Last 30 days</option>
                  <option value="90">Last 90 days</option>
                </select>
              </div>
              
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  <FileText className="h-4 w-4 inline mr-1" />
                  Project
                </label>
                <Input
                  placeholder="Filter by project..."
                  value={filters.project || ""}
                  onChange={(e) => setFilters(prev => ({
                    ...prev,
                    project: e.target.value || undefined
                  }))}
                />
              </div>
              
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  <Users className="h-4 w-4 inline mr-1" />
                  Team
                </label>
                <Input
                  placeholder="Filter by team..."
                  value={filters.team || ""}
                  onChange={(e) => setFilters(prev => ({
                    ...prev,
                    team: e.target.value || undefined
                  }))}
                />
              </div>
              
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  <Database className="h-4 w-4 inline mr-1" />
                  Source
                </label>
                <select 
                  className="w-full p-2 border border-gray-300 rounded-md"
                  value={filters.source || ""}
                  onChange={(e) => setFilters(prev => ({
                    ...prev,
                    source: e.target.value ? e.target.value as any : undefined
                  }))}
                >
                  <option value="">All sources</option>
                  <option value="slack">Slack</option>
                  <option value="jira">Jira</option>
                  <option value="confluence">Confluence</option>
                  <option value="github">GitHub</option>
                </select>
              </div>
            </div>
          </div>
        </div>
      )}

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-4 gap-8">
          {/* Chat Messages */}
          <div className="lg:col-span-3">
            <Card className="h-[600px] flex flex-col">
              <CardHeader>
                <CardTitle>Conversation</CardTitle>
              </CardHeader>
              <CardContent className="flex-1 flex flex-col">
                <div className="flex-1 overflow-y-auto space-y-4 mb-4">
                  {messages.length === 0 ? (
                    <div className="text-center text-gray-500 py-8">
                      <Brain className="h-12 w-12 mx-auto mb-4 text-gray-300" />
                      <p>Ask me anything about your organization's knowledge</p>
                      <p className="text-sm mt-2">Try questions like:</p>
                      <div className="mt-4 space-y-2 text-sm">
                        <div className="bg-gray-100 p-2 rounded">"What changed in Project X last week?"</div>
                        <div className="bg-gray-100 p-2 rounded">"Who is working on the authentication system?"</div>
                        <div className="bg-gray-100 p-2 rounded">"What are the upcoming deadlines?"</div>
                      </div>
                    </div>
                  ) : (
                    messages.map((message) => (
                      <div
                        key={message.id}
                        className={`flex ${message.role === "user" ? "justify-end" : "justify-start"}`}
                      >
                        <div className={`max-w-3xl ${
                          message.role === "user" 
                            ? "bg-blue-600 text-white" 
                            : "bg-gray-100 text-gray-900"
                        } rounded-lg p-4`}>
                          <div className="flex items-start space-x-2">
                            <div className="flex-shrink-0 mt-1">
                              {message.role === "user" ? (
                                <User className="h-4 w-4" />
                              ) : (
                                <Brain className="h-4 w-4" />
                              )}
                            </div>
                            <div className="flex-1">
                              <div className="whitespace-pre-wrap">{message.content}</div>
                              
                              {message.sources && (
                                <div className="mt-3 space-y-2">
                                  <div className="text-xs font-medium opacity-75">Sources:</div>
                                  {message.sources.map((source) => (
                                    <div key={source.id} className="bg-white/10 rounded p-2 text-xs">
                                      <div className="flex items-center space-x-2 mb-1">
                                        {getSourceIcon(source.type)}
                                        <span className="font-medium">{source.title}</span>
                                        <span className="opacity-75">
                                          Confidence: {Math.round(source.confidence * 100)}%
                                        </span>
                                      </div>
                                      <div className="opacity-75">{source.snippet}</div>
                                    </div>
                                  ))}
                                </div>
                              )}
                              
                              <div className="flex items-center space-x-2 mt-2 text-xs opacity-75">
                                <Clock className="h-3 w-3" />
                                <span>{formatTime(message.timestamp)}</span>
                                {message.confidence && (
                                  <span>• Confidence: {Math.round(message.confidence * 100)}%</span>
                                )}
                              </div>
                            </div>
                          </div>
                        </div>
                      </div>
                    ))
                  )}
                  
                  {isLoading && (
                    <div className="flex justify-start">
                      <div className="bg-gray-100 text-gray-900 rounded-lg p-4">
                        <div className="flex items-center space-x-2">
                          <Brain className="h-4 w-4 animate-pulse" />
                          <div className="flex space-x-1">
                            <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
                            <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }}></div>
                            <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
                          </div>
                        </div>
                      </div>
                    </div>
                  )}
                  
                  <div ref={messagesEndRef} />
                </div>
                
                <div className="flex space-x-2">
                  <Input
                    placeholder="Ask about your organization's knowledge..."
                    value={inputMessage}
                    onChange={(e) => setInputMessage(e.target.value)}
                    onKeyPress={handleKeyPress}
                    disabled={isLoading}
                    className="flex-1"
                  />
                  <Button
                    onClick={handleSendMessage}
                    disabled={isLoading || !inputMessage.trim()}
                  >
                    <Send className="h-4 w-4" />
                  </Button>
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Sidebar */}
          <div className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle className="text-lg">Quick Questions</CardTitle>
              </CardHeader>
              <CardContent className="space-y-2">
                <Button
                  variant="outline"
                  className="w-full justify-start text-sm h-auto p-3"
                  onClick={() => setInputMessage("What are the recent changes in Project X?")}
                >
                  What are the recent changes in Project X?
                </Button>
                <Button
                  variant="outline"
                  className="w-full justify-start text-sm h-auto p-3"
                  onClick={() => setInputMessage("Who is responsible for the authentication system?")}
                >
                  Who is responsible for the authentication system?
                </Button>
                <Button
                  variant="outline"
                  className="w-full justify-start text-sm h-auto p-3"
                  onClick={() => setInputMessage("What deadlines are coming up this week?")}
                >
                  What deadlines are coming up this week?
                </Button>
                <Button
                  variant="outline"
                  className="w-full justify-start text-sm h-auto p-3"
                  onClick={() => setInputMessage("Show me decisions made by the security team")}
                >
                  Show me decisions made by the security team
                </Button>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle className="text-lg">Capabilities</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-3 text-sm text-gray-600">
                  <div>🔍 Search across all connected sources</div>
                  <div>📊 Understand temporal relationships</div>
                  <div>🧠 Provide context-aware answers</div>
                  <div>📎 Cite sources for all information</div>
                  <div>⏰ Track changes over time</div>
                </div>
              </CardContent>
            </Card>
          </div>
        </div>
      </div>
    </div>
  )
}
