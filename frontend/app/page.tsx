"use client"

import { motion } from "framer-motion"
import { Brain, FileText, Search, BarChart3, Shield, Zap } from "lucide-react"
import Link from "next/link"

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-950 via-purple-950 to-slate-950">
      {/* Hero Section */}
      <section className="relative overflow-hidden">
        {/* Animated background elements */}
        <div className="absolute inset-0 overflow-hidden">
          <div className="absolute top-1/4 left-1/4 w-96 h-96 bg-blue-500/20 rounded-full blur-3xl animate-pulse-glow" />
          <div className="absolute bottom-1/4 right-1/4 w-96 h-96 bg-purple-500/20 rounded-full blur-3xl animate-pulse-glow" style={{ animationDelay: '1s' }} />
          <div className="absolute top-1/2 left-1/2 w-64 h-64 bg-pink-500/20 rounded-full blur-3xl animate-pulse-glow" style={{ animationDelay: '2s' }} />
        </div>

        <div className="relative z-10 container mx-auto px-6 py-20">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8 }}
            className="text-center"
          >
            <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full glass mb-8">
              <Zap className="w-4 h-4 text-yellow-400" />
              <span className="text-sm font-medium">Powered by LLaMA 3 & QLoRA</span>
            </div>

            <h1 className="text-6xl md:text-8xl font-bold mb-6">
              <span className="gradient-text">MediMind AI</span>
            </h1>

            <p className="text-xl md:text-2xl text-gray-300 mb-8 max-w-3xl mx-auto">
              Advanced Medical Intelligence Platform using Retrieval-Augmented Generation, 
              Fine-Tuned LLMs, and GPU-Accelerated Computing
            </p>

            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <Link href="/dashboard">
                <motion.button
                  whileHover={{ scale: 1.05 }}
                  whileTap={{ scale: 0.95 }}
                  className="px-8 py-4 bg-gradient-to-r from-blue-500 to-purple-500 rounded-lg font-semibold text-white shadow-lg hover:shadow-xl transition-all"
                >
                  Launch Dashboard
                </motion.button>
              </Link>
              <Link href="/chat">
                <motion.button
                  whileHover={{ scale: 1.05 }}
                  whileTap={{ scale: 0.95 }}
                  className="px-8 py-4 glass rounded-lg font-semibold text-white hover:bg-white/10 transition-all"
                >
                  Try Medical Chat
                </motion.button>
              </Link>
            </div>
          </motion.div>
        </div>
      </section>

      {/* Features Section */}
      <section className="container mx-auto px-6 py-20">
        <motion.div
          initial={{ opacity: 0 }}
          whileInView={{ opacity: 1 }}
          transition={{ duration: 0.8 }}
          viewport={{ once: true }}
        >
          <h2 className="text-4xl font-bold text-center mb-12 gradient-text">
            Powerful Features
          </h2>

          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
            {features.map((feature, index) => (
              <motion.div
                key={index}
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.5, delay: index * 0.1 }}
                viewport={{ once: true }}
                className="glass rounded-xl p-6 hover:bg-white/10 transition-all cursor-pointer"
              >
                <div className="w-12 h-12 rounded-lg bg-gradient-to-br from-blue-500 to-purple-500 flex items-center justify-center mb-4">
                  <feature.icon className="w-6 h-6 text-white" />
                </div>
                <h3 className="text-xl font-semibold mb-2">{feature.title}</h3>
                <p className="text-gray-400">{feature.description}</p>
              </motion.div>
            ))}
          </div>
        </motion.div>
      </section>

      {/* Technology Stack */}
      <section className="container mx-auto px-6 py-20">
        <motion.div
          initial={{ opacity: 0 }}
          whileInView={{ opacity: 1 }}
          transition={{ duration: 0.8 }}
          viewport={{ once: true }}
        >
          <h2 className="text-4xl font-bold text-center mb-12 gradient-text">
            Built with Cutting-Edge Technology
          </h2>

          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
            {technologies.map((tech, index) => (
              <motion.div
                key={index}
                initial={{ opacity: 0, scale: 0.9 }}
                whileInView={{ opacity: 1, scale: 1 }}
                transition={{ duration: 0.5, delay: index * 0.1 }}
                viewport={{ once: true }}
                className="glass rounded-xl p-6 text-center hover:bg-white/10 transition-all"
              >
                <div className="text-3xl font-bold gradient-text mb-2">{tech.name}</div>
                <p className="text-gray-400 text-sm">{tech.description}</p>
              </motion.div>
            ))}
          </div>
        </motion.div>
      </section>

      {/* CTA Section */}
      <section className="container mx-auto px-6 py-20">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8 }}
          viewport={{ once: true }}
          className="glass rounded-2xl p-12 text-center gradient-border"
        >
          <h2 className="text-4xl font-bold mb-4">Ready to Transform Medical Intelligence?</h2>
          <p className="text-gray-300 mb-8 max-w-2xl mx-auto">
            Experience the power of AI-driven medical analysis with our production-ready platform
          </p>
          <Link href="/dashboard">
            <motion.button
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              className="px-8 py-4 bg-gradient-to-r from-blue-500 to-purple-500 rounded-lg font-semibold text-white shadow-lg hover:shadow-xl transition-all"
            >
              Get Started
            </motion.button>
          </Link>
        </motion.div>
      </section>

      {/* Footer */}
      <footer className="border-t border-white/10 py-8">
        <div className="container mx-auto px-6 text-center text-gray-400">
          <p>&copy; 2024 MediMind AI. Built for AI & High-Performance Computing Capstone.</p>
        </div>
      </footer>
    </div>
  )
}

const features = [
  {
    icon: Brain,
    title: "Medical Chat Assistant",
    description: "AI-powered conversational assistant for medical queries with evidence-based responses"
  },
  {
    icon: FileText,
    title: "PDF Analysis",
    description: "Upload and analyze medical reports, research papers, and documents with AI"
  },
  {
    icon: Search,
    title: "RAG Pipeline",
    description: "Retrieval-Augmented Generation for accurate, context-aware medical responses"
  },
  {
    icon: BarChart3,
    title: "Research Assistant",
    description: "Summarize research papers and extract key findings automatically"
  },
  {
    icon: Shield,
    title: "Report Simplifier",
    description: "Convert complex medical reports into simple, understandable language"
  },
  {
    icon: Zap,
    title: "GPU Accelerated",
    description: "NVIDIA H200 GPU optimization for fast, efficient inference"
  }
]

const technologies = [
  { name: "LLaMA 3", description: "Meta's 8B Instruct Model" },
  { name: "QLoRA", description: "Efficient Fine-Tuning" },
  { name: "FAISS", description: "Vector Similarity Search" },
  { name: "Next.js 15", description: "Modern Frontend Framework" }
]
