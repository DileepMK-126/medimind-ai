"use client"

import { motion } from "framer-motion"
import { Brain, FileText, Download, Calendar, TrendingUp, Filter } from "lucide-react"
import Link from "next/link"
import { useState, useEffect } from "react"
import { apiBaseUrl } from "@/lib/api"

export default function ReportsPage() {
  const [documents, setDocuments] = useState<any[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchDocuments()
  }, [])

  const fetchDocuments = async () => {
    try {
      const response = await fetch(`${apiBaseUrl}/documents`)
      const data = await response.json()
      setDocuments(data.documents || [])
    } catch (error) {
      console.error('Failed to fetch documents:', error)
    } finally {
      setLoading(false)
    }
  }

  const exportDocuments = () => {
    if (!documents.length) return

    const rows = documents.map((doc) => ({
      source: doc.source,
      chunks: doc.chunks,
      upload_time: doc.upload_time || "",
    }))

    const csvContent = [Object.keys(rows[0]).join(','), ...rows.map(row => Object.values(row).map(value => `"${String(value).replace(/"/g, '""')}"`).join(','))].join('\n')
    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' })
    const link = document.createElement('a')
    link.href = URL.createObjectURL(blob)
    link.setAttribute('download', 'medimind_reports.csv')
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-950 via-purple-950 to-slate-950">
      {/* Header */}
      <header className="glass border-b border-white/10">
        <div className="container mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Link href="/dashboard">
              <Brain className="w-8 h-8 text-blue-400 cursor-pointer" />
            </Link>
            <h1 className="text-2xl font-bold gradient-text">Reports</h1>
          </div>
          <nav className="flex gap-6">
            <Link href="/dashboard" className="text-gray-300 hover:text-white transition-colors">Dashboard</Link>
            <Link href="/chat" className="text-gray-300 hover:text-white transition-colors">Chat</Link>
            <Link href="/pdf-analyzer" className="text-gray-300 hover:text-white transition-colors">PDF Analyzer</Link>
          </nav>
        </div>
      </header>

      <div className="container mx-auto px-6 py-8">
        <div className="max-w-6xl mx-auto">
          {/* Stats Overview */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="grid md:grid-cols-4 gap-6 mb-8"
          >
            <StatCard title="Total Documents" value={loading ? "..." : documents.length.toString()} icon={FileText} color="blue" />
            <StatCard title="Indexed" value={loading ? "..." : documents.length.toString()} icon={Calendar} color="purple" />
            <StatCard title="Available" value={loading ? "..." : documents.length.toString()} icon={TrendingUp} color="green" />
            <StatCard title="Status" value={loading ? "..." : "Active"} icon={FileText} color="pink" />
          </motion.div>

          {/* Filter Bar */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
            className="glass rounded-xl p-4 mb-6 flex items-center justify-between"
          >
            <div className="flex items-center gap-4">
              <Filter className="w-5 h-5 text-gray-400" />
              <select className="bg-white/5 border border-white/10 rounded-lg px-4 py-2 text-white focus:outline-none focus:border-blue-500">
                <option value="all">All Types</option>
                <option value="medical">Medical Reports</option>
                <option value="research">Research</option>
                <option value="chat">Chat History</option>
              </select>
              <select className="bg-white/5 border border-white/10 rounded-lg px-4 py-2 text-white focus:outline-none focus:border-blue-500">
                <option value="all">All Time</option>
                <option value="week">This Week</option>
                <option value="month">This Month</option>
                <option value="year">This Year</option>
              </select>
            </div>
            <button className="px-4 py-2 bg-gradient-to-r from-blue-500 to-purple-500 rounded-lg font-semibold text-white hover:opacity-90 transition-opacity flex items-center gap-2">
              <Download className="w-4 h-4" />
              Export All
            </button>
          </motion.div>

          {/* Reports List */}
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 0.2 }}
            className="space-y-4"
          >
            {loading ? (
              <p className="text-gray-400">Loading documents...</p>
            ) : documents.length === 0 ? (
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                className="glass rounded-xl p-12 text-center"
              >
                <FileText className="w-16 h-16 mx-auto mb-4 text-gray-400" />
                <h3 className="text-xl font-semibold mb-2">No Documents Yet</h3>
                <p className="text-gray-400">Upload PDFs using the PDF Analyzer to see them here</p>
              </motion.div>
            ) : (
              documents.map((doc: any, index: number) => (
                <motion.div
                  key={index}
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.3 + index * 0.1 }}
                  className="glass rounded-xl p-6 hover:bg-white/5 transition-colors cursor-pointer"
                >
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <div className="flex items-center gap-3 mb-2">
                        <h3 className="text-lg font-semibold">{doc.source}</h3>
                        <span className="px-2 py-1 rounded-full text-xs bg-blue-500/20 text-blue-400">
                          Document
                        </span>
                      </div>
                      <p className="text-gray-400 text-sm mb-3">Chunks: {doc.chunks}</p>
                      <div className="flex items-center gap-4 text-sm text-gray-400">
                        <span className="flex items-center gap-1">
                          <Calendar className="w-4 h-4" />
                          {doc.upload_time || "Unknown"}
                        </span>
                        <span className="flex items-center gap-1">
                          <FileText className="w-4 h-4" />
                          Indexed
                        </span>
                      </div>
                    </div>
                    <button className="p-2 glass rounded-lg hover:bg-white/10 transition-colors">
                      <Download className="w-5 h-5 text-gray-400" />
                    </button>
                  </div>
                </motion.div>
              ))
            )}
          </motion.div>
        </div>
      </div>
    </div>
  )
}

function StatCard({ title, value, icon: Icon, color }: any) {
  const colorClasses = {
    blue: "from-blue-500 to-cyan-500",
    purple: "from-purple-500 to-pink-500",
    green: "from-green-500 to-emerald-500",
    pink: "from-pink-500 to-rose-500"
  }

  return (
    <div className="glass rounded-xl p-6">
      <div className="flex items-center justify-between mb-4">
        <div className="w-12 h-12 rounded-lg bg-gradient-to-br from-blue-500 to-purple-500 flex items-center justify-center">
          <Icon className="w-6 h-6 text-white" />
        </div>
      </div>
      <h3 className="text-gray-400 text-sm mb-1">{title}</h3>
      <p className="text-3xl font-bold">{value}</p>
    </div>
  )
}
