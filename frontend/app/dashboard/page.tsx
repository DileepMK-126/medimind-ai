"use client"

import { motion } from "framer-motion"
import { Brain, FileText, Search, Cpu, Database, Activity, TrendingUp, Clock } from "lucide-react"
import Link from "next/link"
import { useState, useEffect } from "react"
import { apiBaseUrl } from "@/lib/api"

export default function DashboardPage() {
  const [status, setStatus] = useState<any>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchStatus()
  }, [])

  const fetchStatus = async () => {
    try {
      const response = await fetch(`${apiBaseUrl}/status`)
      const data = await response.json()
      setStatus(data)
    } catch (error) {
      console.error('Failed to fetch status:', error)
    } finally {
      setLoading(false)
    }
  }
  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-950 via-purple-950 to-slate-950">
      {/* Header */}
      <header className="glass border-b border-white/10">
        <div className="container mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Brain className="w-8 h-8 text-blue-400" />
            <h1 className="text-2xl font-bold gradient-text">MediMind AI</h1>
          </div>
          <nav className="flex gap-6">
            <Link href="/chat" className="text-gray-300 hover:text-white transition-colors">Chat</Link>
            <Link href="/pdf-analyzer" className="text-gray-300 hover:text-white transition-colors">PDF Analyzer</Link>
            <Link href="/research" className="text-gray-300 hover:text-white transition-colors">Research</Link>
            <Link href="/settings" className="text-gray-300 hover:text-white transition-colors">Settings</Link>
          </nav>
        </div>
      </header>

      <div className="container mx-auto px-6 py-8">
        {/* Stats Grid */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
          className="grid md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8"
        >
          <StatCard
            icon={FileText}
            title="Documents Indexed"
            value={loading ? "..." : status?.documents_indexed || "0"}
            change="Indexed"
            color="blue"
          />
          <StatCard
            icon={Activity}
            title="API Status"
            value={loading ? "..." : status?.model_loaded ? "Active" : "Inactive"}
            change={status?.gpu_available ? "GPU Available" : "CPU Only"}
            color="purple"
          />
          <StatCard
            icon={Cpu}
            title="GPU Memory"
            value={loading ? "..." : status?.gpu_memory_used ? `${status.gpu_memory_used.toFixed(1)} GB` : "N/A"}
            change={status?.gpu_memory_total ? `/ ${status.gpu_memory_total} GB` : ""}
            color="green"
          />
          <StatCard
            icon={TrendingUp}
            title="RAG Status"
            value={loading ? "..." : status?.rag_enabled ? "Enabled" : "Disabled"}
            change="FAISS Vector DB"
            color="pink"
          />
        </motion.div>

        {/* Main Content Grid */}
        <div className="grid lg:grid-cols-3 gap-6">
          {/* Recent Activity */}
          <motion.div
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.5, delay: 0.2 }}
            className="lg:col-span-2 glass rounded-xl p-6"
          >
            <h2 className="text-xl font-semibold mb-4">Recent Activity</h2>
            <div className="space-y-4">
              {loading ? (
                <p className="text-gray-400">Loading activity...</p>
              ) : (
                <p className="text-gray-400">No recent activity. Start using the application to see your activity here.</p>
              )}
            </div>
          </motion.div>

          {/* Quick Actions */}
          <motion.div
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.5, delay: 0.3 }}
            className="glass rounded-xl p-6"
          >
            <h2 className="text-xl font-semibold mb-4">Quick Actions</h2>
            <div className="space-y-3">
              <Link href="/chat">
                <button className="w-full p-4 glass rounded-lg hover:bg-white/10 transition-all flex items-center gap-3">
                  <Brain className="w-5 h-5 text-blue-400" />
                  <span>Start Medical Chat</span>
                </button>
              </Link>
              <Link href="/pdf-analyzer">
                <button className="w-full p-4 glass rounded-lg hover:bg-white/10 transition-all flex items-center gap-3">
                  <FileText className="w-5 h-5 text-purple-400" />
                  <span>Analyze PDF</span>
                </button>
              </Link>
              <Link href="/research">
                <button className="w-full p-4 glass rounded-lg hover:bg-white/10 transition-all flex items-center gap-3">
                  <Search className="w-5 h-5 text-pink-400" />
                  <span>Research Assistant</span>
                </button>
              </Link>
              <Link href="/reports">
                <button className="w-full p-4 glass rounded-lg hover:bg-white/10 transition-all flex items-center gap-3">
                  <Database className="w-5 h-5 text-green-400" />
                  <span>View Reports</span>
                </button>
              </Link>
            </div>
          </motion.div>

          {/* GPU Status */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, delay: 0.4 }}
            className="glass rounded-xl p-6"
          >
            <h2 className="text-xl font-semibold mb-4">GPU Status</h2>
            <div className="space-y-4">
              <div>
                <div className="flex justify-between mb-2">
                  <span className="text-gray-400">Memory Usage</span>
                  <span className="font-medium">
                    {loading ? "..." : status?.gpu_memory_used ? `${status.gpu_memory_used.toFixed(1)} GB / ${status.gpu_memory_total} GB` : "N/A"}
                  </span>
                </div>
                <div className="w-full bg-gray-700 rounded-full h-2">
                  <div 
                    className="bg-gradient-to-r from-blue-500 to-purple-500 h-2 rounded-full" 
                    style={{ width: loading ? '0%' : status?.gpu_memory_used && status?.gpu_memory_total ? `${(status.gpu_memory_used / status.gpu_memory_total * 100).toFixed(0)}%` : '0%' }} 
                  />
                </div>
              </div>
              <div>
                <div className="flex justify-between mb-2">
                  <span className="text-gray-400">GPU Available</span>
                  <span className="font-medium">{loading ? "..." : status?.gpu_available ? "Yes" : "No"}</span>
                </div>
                <div className="w-full bg-gray-700 rounded-full h-2">
                  <div 
                    className="bg-gradient-to-r from-green-500 to-emerald-500 h-2 rounded-full" 
                    style={{ width: loading ? '0%' : status?.gpu_available ? '100%' : '0%' }} 
                  />
                </div>
              </div>
              <div>
                <div className="flex justify-between mb-2">
                  <span className="text-gray-400">GPU Name</span>
                  <span className="font-medium text-sm">{loading ? "..." : status?.gpu_name || "N/A"}</span>
                </div>
              </div>
            </div>
          </motion.div>

          {/* Model Status */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, delay: 0.5 }}
            className="lg:col-span-2 glass rounded-xl p-6"
          >
            <h2 className="text-xl font-semibold mb-4">Model Status</h2>
            <div className="grid md:grid-cols-2 gap-4">
              <div className="p-4 glass rounded-lg">
                <div className="flex items-center gap-3 mb-2">
                  <div className={`w-3 h-3 rounded-full ${loading ? 'bg-gray-500' : status?.model_loaded ? 'bg-green-500 animate-pulse' : 'bg-red-500'}`} />
                  <span className="font-medium">LLaMA 3 8B</span>
                </div>
                <p className="text-sm text-gray-400">Status: {loading ? "Loading..." : status?.model_loaded ? "Active" : "Inactive"}</p>
                <p className="text-sm text-gray-400">Adapter: QLoRA Fine-tuned</p>
              </div>
              <div className="p-4 glass rounded-lg">
                <div className="flex items-center gap-3 mb-2">
                  <div className={`w-3 h-3 rounded-full ${loading ? 'bg-gray-500' : status?.rag_enabled ? 'bg-green-500 animate-pulse' : 'bg-red-500'}`} />
                  <span className="font-medium">RAG Pipeline</span>
                </div>
                <p className="text-sm text-gray-400">Status: {loading ? "Loading..." : status?.rag_enabled ? "Active" : "Inactive"}</p>
                <p className="text-sm text-gray-400">Vector DB: FAISS</p>
              </div>
              <div className="p-4 glass rounded-lg">
                <div className="flex items-center gap-3 mb-2">
                  <div className={`w-3 h-3 rounded-full ${loading ? 'bg-gray-500' : status?.gpu_available ? 'bg-green-500 animate-pulse' : 'bg-yellow-500'}`} />
                  <span className="font-medium">GPU Acceleration</span>
                </div>
                <p className="text-sm text-gray-400">Status: {loading ? "Loading..." : status?.gpu_available ? "Enabled" : "Disabled"}</p>
                <p className="text-sm text-gray-400">Device: {status?.gpu_name || "CPU"}</p>
              </div>
              <div className="p-4 glass rounded-lg">
                <div className="flex items-center gap-3 mb-2">
                  <div className="w-3 h-3 rounded-full bg-green-500 animate-pulse" />
                  <span className="font-medium">API Server</span>
                </div>
                <p className="text-sm text-gray-400">Status: Running</p>
                <p className="text-sm text-gray-400">Port: 8000</p>
              </div>
            </div>
          </motion.div>
        </div>
      </div>
    </div>
  )
}

function StatCard({ icon: Icon, title, value, change, color }: any) {
  const colorClasses = {
    blue: "from-blue-500 to-cyan-500",
    purple: "from-purple-500 to-pink-500",
    green: "from-green-500 to-emerald-500",
    pink: "from-pink-500 to-rose-500"
  }

  return (
    <div className="glass rounded-xl p-6 hover:bg-white/5 transition-all">
      <div className="flex items-center justify-between mb-4">
        <div className="w-12 h-12 rounded-lg bg-gradient-to-br from-blue-500 to-purple-500 flex items-center justify-center">
          <Icon className="w-6 h-6 text-white" />
        </div>
        <span className="text-sm text-green-400">{change}</span>
      </div>
      <h3 className="text-gray-400 text-sm mb-1">{title}</h3>
      <p className="text-3xl font-bold">{value}</p>
    </div>
  )
}

