"use client"

import { useEffect, useRef, useState } from "react"
import { motion } from "framer-motion"
import { Brain, Send, FileText, User, Bot, Trash2 } from "lucide-react"
import Link from "next/link"
import ReactMarkdown from "react-markdown"
import { apiBaseUrl } from "@/lib/api"

export default function ChatPage() {
  const [messages, setMessages] = useState<Array<{
    id: number
    role: "user" | "assistant"
    content: string
    provider?: string
    confidence?: number
    sources?: Array<{ source: string; score: number }>
  }>>([
    {
      id: 1,
      role: "assistant",
      content: "Hello! I'm MediMind, your medical intelligence assistant. I can help you with medical questions, analyze reports, and provide evidence-based information. How can I assist you today?"
    }
  ])
  const [input, setInput] = useState("")
  const [isLoading, setIsLoading] = useState(false)
  const [abortController, setAbortController] = useState<AbortController | null>(null)
  const [errorMessage, setErrorMessage] = useState<string | null>(null)

  const providerRef = useRef<string>("unknown")
  const confidenceRef = useRef<number | null>(null)

  useEffect(() => {
    const saved = window.localStorage.getItem("medimind_chat_history")
    if (saved) {
      try {
        setMessages(JSON.parse(saved))
      } catch {
        // Ignore invalid saved history
      }
    }
  }, [])

  useEffect(() => {
    window.localStorage.setItem("medimind_chat_history", JSON.stringify(messages))
  }, [messages])

  const handleSend = async () => {
    if (!input.trim()) return

    const userMessage = {
      id: messages.length + 1,
      role: "user" as const,
      content: input
    }

    const assistantId = messages.length + 2
    const assistantMessage = {
      id: assistantId,
      role: "assistant" as const,
      content: "",
      provider: "processing",
      confidence: 0,
      sources: [] as Array<{ source: string; score: number }>
    }

    providerRef.current = "unknown"
    confidenceRef.current = null

    const controller = new AbortController()
    setAbortController(controller)
    setErrorMessage(null)
    setMessages([...messages, userMessage, assistantMessage])
    setInput("")
    setIsLoading(true)

    try {
      const response = await fetch(`${apiBaseUrl}/chat/stream`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          query: input,
          use_rag: true,
          conversation_history: messages.map(m => ({ role: m.role, content: m.content }))
        }),
        signal: controller.signal
      })

      if (!response.ok || !response.body) {
        const errorText = await response.text()
        throw new Error(errorText || 'Streaming request failed')
      }

      const reader = response.body.getReader()
      const decoder = new TextDecoder()
      let buffer = ''

      while (true) {
        const { done, value } = await reader.read()
        if (done) break
        buffer += decoder.decode(value, { stream: true })

        let boundary = buffer.indexOf('\n\n')
        while (boundary !== -1) {
          const eventText = buffer.slice(0, boundary).trim()
          buffer = buffer.slice(boundary + 2)
          boundary = buffer.indexOf('\n\n')

          if (eventText.startsWith('data:')) {
            const payloadText = eventText.replace(/^data:\s*/, '')
            try {
              const payload = JSON.parse(payloadText)

              if (payload.chunk) {
                setMessages(prev => prev.map(message => {
                  if (message.id === assistantId) {
                    return { ...message, content: message.content + payload.chunk }
                  }
                  return message
                }))
              }

              if (payload.sources) {
                setMessages(prev => prev.map(message => {
                  if (message.id === assistantId) {
                    return { ...message, sources: payload.sources }
                  }
                  return message
                }))
              }

              if (payload.provider) {
                providerRef.current = payload.provider
                setMessages(prev => prev.map(message => {
                  if (message.id === assistantId) {
                    return { ...message, provider: payload.provider }
                  }
                  return message
                }))
              }

              if (payload.confidence) {
                confidenceRef.current = payload.confidence
                setMessages(prev => prev.map(message => {
                  if (message.id === assistantId) {
                    return { ...message, confidence: payload.confidence }
                  }
                  return message
                }))
              }

              if (payload.error) {
                throw new Error(payload.error)
              }
            } catch (parseError) {
              console.error('Failed to parse stream message:', parseError)
            }
          }
        }
      }
    } catch (error: any) {
      console.error('Failed to send message:', error)
      const cancelled = error?.name === 'AbortError'
      const userMessage = cancelled
        ? 'Chat generation was cancelled.'
        : 'Sorry, there was an error connecting to the server. Please make sure the backend is running.'

      setMessages(prev => prev.map(message => {
        if (message.id === assistantId) {
          return {
            ...message,
            content: userMessage,
            sources: []
          }
        }
        return message
      }))
      setErrorMessage(cancelled ? 'Chat was cancelled.' : error?.message || 'Unexpected error')
    } finally {
      setIsLoading(false)
      setAbortController(null)
    }
  }

  const clearChat = () => {
    const initialMessages: Array<{
      id: number
      role: "assistant"
      content: string
      provider: string
      confidence: number
    }> = [
      {
        id: 1,
        role: "assistant",
        content: "Hello! I'm MediMind, your medical intelligence assistant. How can I assist you today?",
        provider: "system",
        confidence: 1
      }
    ]
    window.localStorage.removeItem("medimind_chat_history")
    setMessages(initialMessages)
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
            <h1 className="text-2xl font-bold gradient-text">Medical Chat</h1>
          </div>
          <div className="flex items-center gap-4">
            <button
              onClick={clearChat}
              className="p-2 glass rounded-lg hover:bg-white/10 transition-colors"
              title="Clear chat"
            >
              <Trash2 className="w-5 h-5 text-gray-400" />
            </button>
            <nav className="flex gap-6">
              <Link href="/dashboard" className="text-gray-300 hover:text-white transition-colors">Dashboard</Link>
              <Link href="/pdf-analyzer" className="text-gray-300 hover:text-white transition-colors">PDF Analyzer</Link>
              <Link href="/research" className="text-gray-300 hover:text-white transition-colors">Research</Link>
            </nav>
          </div>
        </div>
      </header>

      <div className="container mx-auto px-6 py-8">
        <div className="max-w-4xl mx-auto">
          {/* Chat Container */}
          <div className="glass rounded-xl p-6 mb-4 h-[600px] overflow-y-auto">
            {messages.map((message) => (
              <motion.div
                key={message.id}
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                className={`flex gap-4 mb-6 ${message.role === "user" ? "flex-row-reverse" : ""}`}
              >
                <div className={`w-10 h-10 rounded-lg flex items-center justify-center flex-shrink-0 ${
                  message.role === "user" 
                    ? "bg-gradient-to-br from-blue-500 to-purple-500" 
                    : "bg-gradient-to-br from-green-500 to-emerald-500"
                }`}>
                  {message.role === "user" ? (
                    <User className="w-5 h-5 text-white" />
                  ) : (
                    <Bot className="w-5 h-5 text-white" />
                  )}
                </div>
                <div className={`flex-1 ${message.role === "user" ? "text-right" : ""}`}>
                  <div className={`relative inline-block p-4 rounded-lg ${
                    message.role === "user"
                      ? "bg-blue-500/20 border border-blue-500/30"
                      : "bg-white/5 border border-white/10"
                  }`}>
                    {message.role === "assistant" && (
                      <button
                        type="button"
                        onClick={() => navigator.clipboard.writeText(message.content)}
                        className="absolute top-3 right-3 rounded-md bg-white/10 px-2 py-1 text-xs text-gray-300 hover:bg-white/20"
                      >
                        Copy
                      </button>
                    )}
                    {message.role === "assistant" ? (
                      <ReactMarkdown
                        className="prose prose-invert text-gray-200 max-w-none"
                        components={{
                          code({ inline, className, children, ...props }: any) {
                            return inline ? (
                              <code className="rounded bg-slate-900 px-1 py-0.5 text-xs text-slate-100" {...props}>
                                {children}
                              </code>
                            ) : (
                              <pre className="rounded bg-slate-900 p-3 text-sm text-slate-100 overflow-x-auto" {...props}>
                                <code>{children}</code>
                              </pre>
                            )
                          }
                        }}
                      >
                        {message.content || "..."}
                      </ReactMarkdown>
                    ) : (
                      <p className="text-gray-200">{message.content}</p>
                    )}
                  </div>
                  {(message.provider || message.confidence) && (
                    <div className="mt-2 flex flex-wrap gap-2 justify-end text-xs text-gray-400">
                      {message.provider && <span className="bg-white/5 px-2 py-1 rounded-full">Provider: {message.provider}</span>}
                      {message.confidence !== undefined && (
                        <span className="bg-white/5 px-2 py-1 rounded-full">Confidence: {Math.round((message.confidence ?? 0) * 100)}%</span>
                      )}
                    </div>
                  )}
                  {message.sources && message.sources.length > 0 && (
                    <div className="mt-2 flex gap-2 flex-wrap justify-end">
                      {message.sources.map((source: any, index: number) => (
                        <div key={index} className="glass px-3 py-1 rounded-full text-xs">
                          <FileText className="w-3 h-3 inline mr-1" />
                          {source.source || 'Unknown source'} ({source.score ? `${Math.round(source.score * 100)}%` : 'N/A'})
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </motion.div>
            ))}
            {isLoading && (
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                className="flex gap-4"
              >
                <div className="w-10 h-10 rounded-lg bg-gradient-to-br from-green-500 to-emerald-500 flex items-center justify-center flex-shrink-0">
                  <Bot className="w-5 h-5 text-white" />
                </div>
                <div className="flex-1">
                  <div className="inline-block p-4 rounded-lg bg-white/5 border border-white/10">
                    <div className="flex gap-2">
                      <div className="w-2 h-2 rounded-full bg-gray-400 animate-bounce" />
                      <div className="w-2 h-2 rounded-full bg-gray-400 animate-bounce" style={{ animationDelay: '0.1s' }} />
                      <div className="w-2 h-2 rounded-full bg-gray-400 animate-bounce" style={{ animationDelay: '0.2s' }} />
                    </div>
                  </div>
                </div>
              </motion.div>
            )}

            {errorMessage && (
              <div className="mb-4 rounded-xl border border-red-500 bg-red-500/10 p-4 text-sm text-red-200">
                {errorMessage}
              </div>
            )}
          </div>

          {/* Input Area */}
          <div className="glass rounded-xl p-4">
            <div className="flex gap-4">
              <input
                type="text"
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyPress={(e) => e.key === "Enter" && handleSend()}
                placeholder="Ask a medical question..."
                className="flex-1 bg-white/5 border border-white/10 rounded-lg px-4 py-3 text-white placeholder-gray-400 focus:outline-none focus:border-blue-500 transition-colors"
                disabled={isLoading}
              />
              <button
                onClick={handleSend}
                disabled={isLoading || !input.trim()}
                className="px-6 py-3 bg-gradient-to-r from-blue-500 to-purple-500 rounded-lg font-semibold text-white hover:opacity-90 transition-opacity disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
              >
                <Send className="w-5 h-5" />
                Send
              </button>
              {isLoading && (
                <button
                  onClick={() => abortController?.abort()}
                  className="px-6 py-3 bg-white/10 rounded-lg font-semibold text-white hover:bg-white/20 transition-opacity"
                >
                  Cancel
                </button>
              )}
            </div>

          </div>

          {/* Disclaimer */}
          <div className="mt-4 text-center text-sm text-gray-400">
            <p>⚠️ This AI assistant provides information for educational purposes only. Always consult a healthcare professional for medical advice.</p>
          </div>
        </div>
      </div>
    </div>
  )
}
