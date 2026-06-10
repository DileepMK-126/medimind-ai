"use client"

import { useState, useEffect } from "react"
import { motion } from "framer-motion"
import { Brain, Cpu, Database, Shield, Bell, Palette, Save } from "lucide-react"
import Link from "next/link"

const DEFAULT_SETTINGS = {
  baseModel: "meta-llama/Meta-Llama-3-8B-Instruct",
  temperature: 0.7,
  maxTokens: 2048,
  embeddingModel: "sentence-transformers/all-MiniLM-L6-v2",
  chunkSize: 512,
  topK: 3,
  gpuAcceleration: true,
  mixedPrecision: true,
  batchProcessing: false,
  saveChatHistory: true,
  anonymousAnalytics: true,
  theme: "dark",
  accentColor: "blue"
}

export default function SettingsPage() {
  const [config, setConfig] = useState(DEFAULT_SETTINGS)
  const [saved, setSaved] = useState(false)

  useEffect(() => {
    const savedConfig = window.localStorage.getItem("medimind_settings")
    if (savedConfig) {
      try {
        setConfig(JSON.parse(savedConfig))
      } catch {
        setConfig(DEFAULT_SETTINGS)
      }
    }
  }, [])

  const handleChange = (key: string, value: string | number | boolean) => {
    setSaved(false)
    setConfig((prev) => ({ ...prev, [key]: value }))
  }

  const handleSave = () => {
    window.localStorage.setItem("medimind_settings", JSON.stringify(config))
    setSaved(true)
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
            <h1 className="text-2xl font-bold gradient-text">Settings</h1>
          </div>
          <nav className="flex gap-6">
            <Link href="/dashboard" className="text-gray-300 hover:text-white transition-colors">Dashboard</Link>
            <Link href="/chat" className="text-gray-300 hover:text-white transition-colors">Chat</Link>
            <Link href="/pdf-analyzer" className="text-gray-300 hover:text-white transition-colors">PDF Analyzer</Link>
          </nav>
        </div>
      </header>

      <div className="container mx-auto px-6 py-8">
        <div className="max-w-4xl mx-auto space-y-6">
          {/* Model Settings */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="glass rounded-xl p-6"
          >
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-xl font-semibold flex items-center gap-2">
                <Cpu className="w-5 h-5 text-blue-400" />
                Model Settings
              </h2>
              <span className="text-sm text-gray-400">Saved: {saved ? "Yes" : "No"}</span>
            </div>
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium mb-2">Base Model</label>
                <select
                  value={config.baseModel}
                  onChange={(e) => handleChange("baseModel", e.target.value)}
                  className="w-full bg-white/5 border border-white/10 rounded-lg px-4 py-3 text-white focus:outline-none focus:border-blue-500"
                >
                  <option value="meta-llama/Meta-Llama-3-8B-Instruct">LLaMA 3 8B Instruct</option>
                  <option value="meta-llama/Meta-Llama-3-70B-Instruct">LLaMA 3 70B Instruct</option>
                  <option value="mistral-7b">Mistral 7B</option>
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium mb-2">Temperature</label>
                <input
                  type="range"
                  min="0"
                  max="1"
                  step="0.1"
                  value={config.temperature}
                  onChange={(e) => handleChange("temperature", Number(e.target.value))}
                  className="w-full"
                />
                <div className="flex justify-between text-sm text-gray-400 mt-1">
                  <span>0.0 (Precise)</span>
                  <span>1.0 (Creative)</span>
                </div>
              </div>
              <div>
                <label className="block text-sm font-medium mb-2">Max Tokens</label>
                <input
                  type="number"
                  value={config.maxTokens}
                  onChange={(e) => handleChange("maxTokens", Number(e.target.value))}
                  className="w-full bg-white/5 border border-white/10 rounded-lg px-4 py-3 text-white focus:outline-none focus:border-blue-500"
                />
              </div>
            </div>
          </motion.div>

          {/* RAG Settings */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
            className="glass rounded-xl p-6"
          >
            <h2 className="text-xl font-semibold mb-6 flex items-center gap-2">
              <Database className="w-5 h-5 text-purple-400" />
              RAG Settings
            </h2>
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium mb-2">Embedding Model</label>
                <select
                  value={config.embeddingModel}
                  onChange={(e) => handleChange("embeddingModel", e.target.value)}
                  className="w-full bg-white/5 border border-white/10 rounded-lg px-4 py-3 text-white focus:outline-none focus:border-blue-500"
                >
                  <option value="sentence-transformers/all-MiniLM-L6-v2">all-MiniLM-L6-v2</option>
                  <option value="sentence-transformers/all-mpnet-base-v2">all-mpnet-base-v2</option>
                  <option value="sentence-transformers/clip-ViT-B-32-multilingual-v1">medical-embeddings</option>
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium mb-2">Chunk Size</label>
                <input
                  type="number"
                  value={config.chunkSize}
                  onChange={(e) => handleChange("chunkSize", Number(e.target.value))}
                  className="w-full bg-white/5 border border-white/10 rounded-lg px-4 py-3 text-white focus:outline-none focus:border-blue-500"
                />
              </div>
              <div>
                <label className="block text-sm font-medium mb-2">Number of Retrieved Documents</label>
                <input
                  type="number"
                  value={config.topK}
                  onChange={(e) => handleChange("topK", Number(e.target.value))}
                  min="1"
                  max="10"
                  className="w-full bg-white/5 border border-white/10 rounded-lg px-4 py-3 text-white focus:outline-none focus:border-blue-500"
                />
              </div>
            </div>
          </motion.div>

          {/* GPU Settings */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
            className="glass rounded-xl p-6"
          >
            <h2 className="text-xl font-semibold mb-6 flex items-center gap-2">
              <Cpu className="w-5 h-5 text-green-400" />
              GPU Settings
            </h2>
            <div className="space-y-4">
              <ToggleRow
                label="GPU Acceleration"
                description="Enable CUDA for faster inference"
                enabled={config.gpuAcceleration}
                onToggle={() => handleChange("gpuAcceleration", !config.gpuAcceleration)}
              />
              <ToggleRow
                label="Mixed Precision"
                description="Use BF16/FP16 for memory efficiency"
                enabled={config.mixedPrecision}
                onToggle={() => handleChange("mixedPrecision", !config.mixedPrecision)}
              />
              <ToggleRow
                label="Batch Processing"
                description="Process multiple requests at once"
                enabled={config.batchProcessing}
                onToggle={() => handleChange("batchProcessing", !config.batchProcessing)}
              />
            </div>
          </motion.div>

          {/* Privacy & Notifications */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3 }}
            className="glass rounded-xl p-6"
          >
            <div className="mb-6 flex items-center gap-2">
              <Shield className="w-5 h-5 text-pink-400" />
              <h2 className="text-xl font-semibold">Privacy & Security</h2>
            </div>
            <ToggleRow
              label="Save Chat History"
              description="Store conversation history locally"
              enabled={config.saveChatHistory}
              onToggle={() => handleChange("saveChatHistory", !config.saveChatHistory)}
            />
            <ToggleRow
              label="Anonymous Analytics"
              description="Help improve the system while preserving privacy"
              enabled={config.anonymousAnalytics}
              onToggle={() => handleChange("anonymousAnalytics", !config.anonymousAnalytics)}
            />
          </motion.div>

          {/* Appearance Settings */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.4 }}
            className="glass rounded-xl p-6"
          >
            <div className="mb-6 flex items-center gap-2">
              <Palette className="w-5 h-5 text-cyan-400" />
              <h2 className="text-xl font-semibold">Appearance</h2>
            </div>
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium mb-2">Theme</label>
                <select
                  value={config.theme}
                  onChange={(e) => handleChange("theme", e.target.value)}
                  className="w-full bg-white/5 border border-white/10 rounded-lg px-4 py-3 text-white focus:outline-none focus:border-blue-500"
                >
                  <option value="dark">Dark (Default)</option>
                  <option value="light">Light</option>
                  <option value="system">System</option>
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium mb-2">Accent Color</label>
                <div className="grid grid-cols-5 gap-3">
                  {[
                    { value: 'blue', className: 'bg-blue-500' },
                    { value: 'purple', className: 'bg-purple-500' },
                    { value: 'pink', className: 'bg-pink-500' },
                    { value: 'green', className: 'bg-green-500' },
                    { value: 'cyan', className: 'bg-cyan-500' }
                  ].map((color) => (
                    <button
                      key={color.value}
                      type="button"
                      onClick={() => handleChange("accentColor", color.value)}
                      className={`w-10 h-10 rounded-full ${color.className} ${config.accentColor === color.value ? 'ring-2 ring-white ring-offset-2 ring-offset-gray-900' : ''}`}
                    />
                  ))}
                </div>
              </div>
            </div>
          </motion.div>

          {/* Save Button */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.5 }}
            className="flex justify-end"
          >
            <button
              onClick={handleSave}
              className="px-8 py-3 bg-gradient-to-r from-blue-500 to-purple-500 rounded-lg font-semibold text-white hover:opacity-90 transition-opacity flex items-center gap-2"
            >
              <Save className="w-5 h-5" />
              Save Settings
            </button>
          </motion.div>
        </div>
      </div>
    </div>
  )
}

function ToggleRow({
  label,
  description,
  enabled,
  onToggle,
}: {
  label: string
  description: string
  enabled: boolean
  onToggle: () => void
}) {
  return (
    <div className="flex items-center justify-between p-4 glass rounded-lg">
      <div>
        <p className="font-medium">{label}</p>
        <p className="text-sm text-gray-400">{description}</p>
      </div>
      <button
        onClick={onToggle}
        className={`w-12 h-6 rounded-full transition-colors ${enabled ? 'bg-blue-500' : 'bg-gray-600'}`}
        type="button"
      >
        <span className={`block w-5 h-5 rounded-full bg-white shadow transform transition-transform ${enabled ? 'translate-x-6' : 'translate-x-1'}`} />
      </button>
    </div>
  )
}
