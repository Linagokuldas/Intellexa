"use client"

import { ReactNode } from "react"
import Link from "next/link"
import { Button } from "@/components/ui/button"
import { Brain, Settings, LogOut } from "lucide-react"

export default function IntegrationsLayout({
  children,
}: {
  children: ReactNode
}) {
  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-4">
            <div className="flex items-center space-x-4">
              <Link href="/dashboard">
                <Brain className="h-8 w-8 text-blue-600" />
              </Link>
              <Link href="/dashboard">
                <h1 className="text-2xl font-bold text-gray-900">Intellexa</h1>
              </Link>
            </div>
            
            <div className="flex items-center space-x-4">
              <Link href="/dashboard">
                <Button variant="ghost">Dashboard</Button>
              </Link>
              <Link href="/chat">
                <Button variant="ghost">AI Chat</Button>
              </Link>
              <Link href="/graph">
                <Button variant="ghost">Knowledge Graph</Button>
              </Link>
              <Link href="/integrations">
                <Button variant="outline">Integrations</Button>
              </Link>
              
              <div className="h-8 w-px bg-gray-300"></div>
              
              <Button variant="ghost" size="sm">
                <Settings className="h-4 w-4" />
              </Button>
              
              <Button variant="ghost" size="sm">
                <LogOut className="h-4 w-4" />
              </Button>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {children}
      </main>
    </div>
  )
}
