"use client"

import { useState } from "react"
import { motion } from "framer-motion"
import { Search, FileText, Brain, BookOpen, TrendingUp, Clock } from "lucide-react"
import Link from "next/link"
import { apiBaseUrl } from "@/lib/api"

export default function ResearchPage() {
  const [query, setQuery] = useState("")
  const [isSearching, setIsSearching] = useState(false)
  const [results, setResults] = useState<any[]>([])
  const [expandedResultIds, setExpandedResultIds] = useState<number[]>([])
  const [summaryLoading, setSummaryLoading] = useState(false)
  const [generatedSummaries, setGeneratedSummaries] = useState<Record<number, string>>({})
  const [errorMessage, setErrorMessage] = useState<string | null>(null)

  const handleSearch = async () => {
    if (!query.trim()) return

    setIsSearching(true)

    try {
      const response = await fetch(`${apiBaseUrl}/research`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          query,
          use_rag: true,
          top_k: 5
        })
      })

      const data = await response.json()
      const answer = data.answer ?? data.response

      if (answer) {
        setResults([
          {
            id: 1,
            title: `Research Results: ${query}`,
            authors: "MediMind AI",
            year: new Date().getFullYear(),
            summary: answer,
            keyPoints: data.sources?.map((s: any) => s.content?.substring(0, 100) + "...") || [],
            confidence: data.confidence || 0.85,
            citations: data.sources || []
          }
        ])
      } else {
        setResults([])
      }
    } catch (error) {
      console.error('Failed to search:', error)
      setResults([])
    } finally {
      setIsSearching(false)
    }
  }

  const toggleResultDetails = (id: number) => {
    setExpandedResultIds(prev => prev.includes(id) ? prev.filter(entry => entry !== id) : [...prev, id])
  }

  const handleGenerateSummary = async (result: any) => {
    setErrorMessage(null)
    setSummaryLoading(true)

    try {
      const response = await fetch(`${apiBaseUrl}/summarize-text`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          text: result.summary,
          max_length: 300
        })
      })

      const data = await response.json()
      setGeneratedSummaries(prev => ({
        ...prev,
        [result.id]: data.summary || result.summary
      }))
    } catch (error) {
      console.error('Failed to generate summary:', error)
      setErrorMessage('Unable to generate summary. Please try again.')
    } finally {
      setSummaryLoading(false)
    }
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
            <h1 className="text-2xl font-bold gradient-text">Research Assistant</h1>
          </div>
          <nav className="flex gap-6">
            <Link href="/dashboard" className="text-gray-300 hover:text-white transition-colors">Dashboard</Link>
            <Link href="/chat" className="text-gray-300 hover:text-white transition-colors">Chat</Link>
            <Link href="/pdf-analyzer" className="text-gray-300 hover:text-white transition-colors">PDF Analyzer</Link>
          </nav>
        </div>
      </header>

      <div className="container mx-auto px-6 py-8">
        <div className="max-w-4xl mx-auto">
          {/* Search Section */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="glass rounded-xl p-6 mb-8"
          >
            <h2 className="text-xl font-semibold mb-4">Medical Research Search</h2>
            <div className="flex gap-4">
              <input
                type="text"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                onKeyPress={(e) => e.key === "Enter" && handleSearch()}
                placeholder="Search research papers, medical studies..."
                className="flex-1 bg-white/5 border border-white/10 rounded-lg px-4 py-3 text-white placeholder-gray-400 focus:outline-none focus:border-blue-500 transition-colors"
                disabled={isSearching}
              />
              <button
                onClick={handleSearch}
                disabled={isSearching || !query.trim()}
                className="px-6 py-3 bg-gradient-to-r from-blue-500 to-purple-500 rounded-lg font-semibold text-white hover:opacity-90 transition-opacity disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
              >
                <Search className="w-5 h-5" />
                Search
              </button>
            </div>

          </motion.div>

          {errorMessage && (
            <div className="mb-6 rounded-xl border border-red-500 bg-red-500/10 p-4 text-sm text-red-200">
              {errorMessage}
            </div>
          )}

          {/* Results Section */}
          {results.length > 0 && (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              className="space-y-6"
            >
              <h3 className="text-xl font-semibold">Research Results</h3>
              {results.map((result) => (
                <motion.div
                  key={result.id}
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  className="glass rounded-xl p-6"
                >
                  <div className="flex items-start justify-between mb-4">
                    <div className="flex-1">
                      <h4 className="text-lg font-semibold mb-2">{result.title}</h4>
                      <div className="flex items-center gap-4 text-sm text-gray-400">
                        <span className="flex items-center gap-1">
                          <BookOpen className="w-4 h-4" />
                          {result.authors}
                        </span>
                        <span className="flex items-center gap-1">
                          <Clock className="w-4 h-4" />
                          {result.year}
                        </span>
                      </div>
                    </div>
                    <div className="px-3 py-1 rounded-full bg-green-500/20 text-green-400 text-sm">
                      {Math.round(result.confidence * 100)}% Match
                    </div>
                  </div>

                  <p className="text-gray-300 mb-4">{result.summary}</p>

                  <div className="mb-4">
                    <h5 className="font-semibold mb-2 flex items-center gap-2">
                      <TrendingUp className="w-4 h-4 text-blue-400" />
                      Key Points
                    </h5>
                    <ul className="space-y-2">
                      {result.keyPoints.map((point: string, index: number) => (
                        <li key={index} className="flex items-start gap-2 text-sm text-gray-300">
                          <div className="w-1.5 h-1.5 rounded-full bg-blue-400 mt-2 flex-shrink-0" />
                          {point}
                        </li>
                      ))}
                    </ul>
                  </div>

                  {result.citations?.length > 0 && (
                    <div className="mb-4">
                      <h5 className="font-semibold mb-2">Citations</h5>
                      <ul className="space-y-2 text-sm text-gray-400">
                        {result.citations.map((citation: any, index: number) => (
                          <li key={index} className="border border-white/10 rounded-lg p-3">
                            <div className="font-medium">{citation.source}</div>
                            <div className="text-xs text-gray-500">Score: {citation.score?.toFixed?.(3) ?? citation.score}</div>
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}

                  <div className="flex flex-col gap-3">
                    <div className="flex flex-wrap gap-3">
                      <button
                        onClick={() => toggleResultDetails(result.id)}
                        className="px-4 py-2 glass rounded-lg text-sm hover:bg-white/10 transition-colors flex items-center gap-2"
                      >
                        <FileText className="w-4 h-4" />
                        {expandedResultIds.includes(result.id) ? 'Hide Details' : 'View Full Paper'}
                      </button>
                      <button
                        onClick={() => handleGenerateSummary(result)}
                        disabled={summaryLoading}
                        className="px-4 py-2 glass rounded-lg text-sm hover:bg-white/10 transition-colors flex items-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed"
                      >
                        <Brain className="w-4 h-4" />
                        {generatedSummaries[result.id] ? 'Refresh Summary' : 'Generate Summary'}
                      </button>
                    </div>
                    {expandedResultIds.includes(result.id) && (
                      <div className="glass rounded-xl border border-white/10 p-4 text-sm text-gray-300">
                        <h5 className="font-semibold mb-3">Source Details</h5>
                        {result.citations?.length ? (
                          <ul className="space-y-3">
                            {result.citations.map((citation: any, index: number) => (
                              <li key={index} className="rounded-lg border border-white/10 p-3">
                                <div className="font-semibold text-gray-100">{citation.source}</div>
                                <div className="text-xs text-gray-400">Score: {citation.score?.toFixed?.(3) ?? citation.score}</div>
                              </li>
                            ))}
                          </ul>
                        ) : (
                          <p className="text-gray-400">No detailed source metadata is available for this result.</p>
                        )}
                      </div>
                    )}
                    {generatedSummaries[result.id] && (
                      <div className="glass rounded-xl border border-white/10 p-4 text-sm text-gray-300">
                        <h5 className="font-semibold mb-3">Summary</h5>
                        <p>{generatedSummaries[result.id]}</p>
                      </div>
                    )}
                  </div>
                </motion.div>
              ))}
            </motion.div>
          )}

          {/* Empty State */}
          {results.length === 0 && !isSearching && (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              className="glass rounded-xl p-12 text-center"
            >
              <Search className="w-16 h-16 mx-auto mb-4 text-gray-400" />
              <h3 className="text-xl font-semibold mb-2">Search Medical Research</h3>
              <p className="text-gray-400">Enter a query to search through medical literature and research papers</p>
            </motion.div>
          )}
        </div>
      </div>
    </div>
  )
}
