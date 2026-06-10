"use client"

import { useState } from "react"
import { motion } from "framer-motion"
import { Upload, FileText, Brain, CheckCircle, AlertCircle, X } from "lucide-react"
import Link from "next/link"
import { apiBaseUrl } from "@/lib/api"

export default function PDFAnalyzerPage() {
  const [uploadedFile, setUploadedFile] = useState<File | null>(null)
  const [isAnalyzing, setIsAnalyzing] = useState(false)
  const [analysisResult, setAnalysisResult] = useState<any>(null)
  const [dragActive, setDragActive] = useState(false)
  const [errorMessage, setErrorMessage] = useState<string | null>(null)

  const handleDrag = (e: any) => {
    e.preventDefault()
    e.stopPropagation()
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true)
    } else if (e.type === "dragleave") {
      setDragActive(false)
    }
  }

  const handleDrop = (e: any) => {
    e.preventDefault()
    e.stopPropagation()
    setDragActive(false)
    
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFile(e.dataTransfer.files[0])
    }
  }

  const handleFile = (file: File) => {
    if (file.type === "application/pdf") {
      setUploadedFile(file)
      setAnalysisResult(null)
    } else {
      alert("Please upload a PDF file")
    }
  }

  const analyzePDF = async () => {
    if (!uploadedFile) return

    setErrorMessage(null)
    setIsAnalyzing(true)

    try {
      const formData = new FormData()
      formData.append('file', uploadedFile)

      console.log('[UPLOAD] Starting PDF upload')
      console.log('[UPLOAD] Filename:', uploadedFile.name)
      console.log('[UPLOAD] File size:', uploadedFile.size)
      console.log('[UPLOAD] File type:', uploadedFile.type)

      const response = await fetch(`${apiBaseUrl}/upload-pdf`, {
        method: 'POST',
        body: formData
      })

      console.log('[UPLOAD] Response status:', response.status)
      console.log('[UPLOAD] Response ok:', response.ok)

      if (!response.ok) {
        const errorText = await response.text()
        console.error('[UPLOAD] Error response:', errorText)
        
        try {
          const errorJson = JSON.parse(errorText)
          throw new Error(`Upload failed (${response.status}): ${errorJson.detail || 'Unknown error'}`)
        } catch {
          throw new Error(`Upload failed (${response.status}): ${errorText}`)
        }
      }

      const data = await response.json()
      console.log('[UPLOAD] Success response:', data)

      setAnalysisResult({
        filename: uploadedFile.name,
        pages: data.document?.pages || 0,
        chunks: data.document?.chunks || 0,
        summary: data.analysis?.summary || "PDF uploaded successfully. Analysis will be available once the document is processed by the RAG pipeline.",
        keyFindings: data.analysis?.keyFindings || [
          "Document uploaded to vector database",
          "Text extraction completed",
          "Ready for RAG retrieval"
        ],
        recommendations: data.analysis?.recommendations || [
          "Use the Chat interface to query this document",
          "Upload additional documents for better context",
          "Use the Research Assistant to find related papers"
        ],
        riskIndicators: data.analysis?.riskIndicators || []
      })
    } catch (error) {
      console.error('[UPLOAD] Failed to analyze PDF:', error)
      const errorMessageText = error instanceof Error ? error.message : 'Unknown error'
      setErrorMessage(errorMessageText)
      
      setAnalysisResult({
        filename: uploadedFile.name,
        pages: 0,
        chunks: 0,
        summary: `Failed to analyze PDF: ${errorMessageText}`,
        keyFindings: [],
        recommendations: [
          "Ensure the backend is running on port 8000",
          "Check that the PDF is a valid text-based document",
          "Scanned PDFs may require OCR processing",
          "Try uploading a smaller PDF file"
        ],
        riskIndicators: []
      })
    } finally {
      setIsAnalyzing(false)
    }
  }

  const saveReport = () => {
    if (!analysisResult) return

    const report = {
      ...analysisResult,
      uploadedFile: uploadedFile?.name || "unknown",
      generatedAt: new Date().toISOString()
    }

    const blob = new Blob([JSON.stringify(report, null, 2)], { type: 'application/json' })
    const link = document.createElement('a')
    link.href = URL.createObjectURL(blob)
    link.setAttribute('download', `${uploadedFile?.name?.replace(/\.pdf$/i, '') || 'report'}-analysis.json`)
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
  }

  const resetUpload = () => {
    setUploadedFile(null)
    setAnalysisResult(null)
    setErrorMessage(null)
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
            <h1 className="text-2xl font-bold gradient-text">PDF Analyzer</h1>
          </div>
          <nav className="flex gap-6">
            <Link href="/dashboard" className="text-gray-300 hover:text-white transition-colors">Dashboard</Link>
            <Link href="/chat" className="text-gray-300 hover:text-white transition-colors">Chat</Link>
            <Link href="/research" className="text-gray-300 hover:text-white transition-colors">Research</Link>
          </nav>
        </div>
      </header>

      <div className="container mx-auto px-6 py-8">
        <div className="max-w-4xl mx-auto">
          {!uploadedFile ? (
            /* Upload Area */
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              className="glass rounded-xl p-12"
            >
              <div
                className={`border-2 border-dashed rounded-lg p-12 text-center transition-colors ${
                  dragActive ? "border-blue-500 bg-blue-500/10" : "border-gray-600 hover:border-gray-400"
                }`}
                onDragEnter={handleDrag}
                onDragLeave={handleDrag}
                onDragOver={handleDrag}
                onDrop={handleDrop}
              >
                <Upload className="w-16 h-16 mx-auto mb-4 text-gray-400" />
                <h3 className="text-xl font-semibold mb-2">Upload Medical PDF</h3>
                <p className="text-gray-400 mb-6">Drag and drop your PDF here, or click to browse</p>
                <input
                  type="file"
                  accept=".pdf"
                  onChange={(e) => e.target.files && handleFile(e.target.files[0])}
                  className="hidden"
                  id="file-upload"
                />
                <label
                  htmlFor="file-upload"
                  className="inline-block px-6 py-3 bg-gradient-to-r from-blue-500 to-purple-500 rounded-lg font-semibold text-white cursor-pointer hover:opacity-90 transition-opacity"
                >
                  Select PDF File
                </label>
              </div>

              <div className="mt-8 grid md:grid-cols-3 gap-4">
                <div className="glass rounded-lg p-4 text-center">
                  <FileText className="w-8 h-8 mx-auto mb-2 text-blue-400" />
                  <p className="text-sm text-gray-400">Blood Reports</p>
                </div>
                <div className="glass rounded-lg p-4 text-center">
                  <FileText className="w-8 h-8 mx-auto mb-2 text-purple-400" />
                  <p className="text-sm text-gray-400">Research Papers</p>
                </div>
                <div className="glass rounded-lg p-4 text-center">
                  <FileText className="w-8 h-8 mx-auto mb-2 text-pink-400" />
                  <p className="text-sm text-gray-400">Medical Documents</p>
                </div>
              </div>
            </motion.div>
          ) : (
            /* Analysis View */
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
            >
              {/* File Info */}
              <div className="glass rounded-xl p-6 mb-6">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-4">
                    <div className="w-12 h-12 rounded-lg bg-gradient-to-br from-blue-500 to-purple-500 flex items-center justify-center">
                      <FileText className="w-6 h-6 text-white" />
                    </div>
                    <div>
                      <h3 className="font-semibold">{uploadedFile.name}</h3>
                      <p className="text-sm text-gray-400">{(uploadedFile.size / 1024 / 1024).toFixed(2)} MB</p>
                    </div>
                  </div>
                  <button
                    onClick={resetUpload}
                    className="p-2 glass rounded-lg hover:bg-white/10 transition-colors"
                  >
                    <X className="w-5 h-5 text-gray-400" />
                  </button>
                </div>
              </div>

              {errorMessage ? (
                <div className="glass rounded-xl p-4 mb-6 border border-red-500/40 bg-red-500/10 text-red-100">
                  <p className="font-semibold">Analysis error</p>
                  <p className="text-sm text-red-100 mt-1">{errorMessage}</p>
                </div>
              ) : null}

              {!analysisResult ? (
                /* Analyze Button */
                <motion.div
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  className="glass rounded-xl p-12 text-center"
                >
                  <Brain className="w-16 h-16 mx-auto mb-4 text-blue-400" />
                  <h3 className="text-xl font-semibold mb-2">Ready to Analyze</h3>
                  <p className="text-gray-400 mb-6">AI will extract and analyze the medical content</p>
                  <button
                    onClick={analyzePDF}
                    disabled={isAnalyzing}
                    className="px-8 py-4 bg-gradient-to-r from-blue-500 to-purple-500 rounded-lg font-semibold text-white hover:opacity-90 transition-opacity disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    {isAnalyzing ? "Analyzing..." : "Analyze PDF"}
                  </button>
                </motion.div>
              ) : (
                /* Results */
                <motion.div
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  className="space-y-6"
                >
                  {/* Summary */}
                  <div className="glass rounded-xl p-6">
                    <h3 className="text-xl font-semibold mb-4 flex items-center gap-2">
                      <CheckCircle className="w-5 h-5 text-green-400" />
                      Summary
                    </h3>
                    <p className="text-gray-300">{analysisResult.summary}</p>
                  </div>

                  {/* Key Findings */}
                  <div className="glass rounded-xl p-6">
                    <h3 className="text-xl font-semibold mb-4">Key Findings</h3>
                    <ul className="space-y-3">
                      {analysisResult.keyFindings.map((finding: string, index: number) => (
                        <li key={index} className="flex items-start gap-3">
                          <CheckCircle className="w-5 h-5 text-green-400 flex-shrink-0 mt-0.5" />
                          <span className="text-gray-300">{finding}</span>
                        </li>
                      ))}
                    </ul>
                  </div>

                  {/* Recommendations */}
                  <div className="glass rounded-xl p-6">
                    <h3 className="text-xl font-semibold mb-4">Recommendations</h3>
                    <ul className="space-y-3">
                      {analysisResult.recommendations.map((rec: string, index: number) => (
                        <li key={index} className="flex items-start gap-3">
                          <AlertCircle className="w-5 h-5 text-yellow-400 flex-shrink-0 mt-0.5" />
                          <span className="text-gray-300">{rec}</span>
                        </li>
                      ))}
                    </ul>
                  </div>

                  {/* Risk Indicators */}
                  <div className="glass rounded-xl p-6">
                    <h3 className="text-xl font-semibold mb-4">Risk Indicators</h3>
                    <div className="grid md:grid-cols-3 gap-4">
                      {analysisResult.riskIndicators.map((risk: any, index: number) => {
                        const isStructured = typeof risk === "object" && risk !== null && "condition" in risk
                        const riskText = isStructured
                          ? `${risk.condition}: ${risk.status ?? "Potential risk"}`
                          : String(risk)
                        const level = isStructured ? risk.level : "unknown"

                        return (
                          <div
                            key={index}
                            className={`p-4 rounded-lg ${
                              level === "low" ? "bg-green-500/20 border border-green-500/30" :
                              level === "medium" ? "bg-yellow-500/20 border border-yellow-500/30" :
                              "bg-red-500/20 border border-red-500/30"
                            }`}
                          >
                            <p className="font-semibold mb-1">{riskText}</p>
                            {isStructured && (
                              <span className={`inline-block mt-2 px-2 py-1 rounded-full text-xs ${
                                level === "low" ? "bg-green-500/30 text-green-400" :
                                level === "medium" ? "bg-yellow-500/30 text-yellow-400" :
                                "bg-red-500/30 text-red-400"
                              }`}>
                                {String(level).toUpperCase()} RISK
                              </span>
                            )}
                          </div>
                        )
                      })}
                    </div>
                  </div>

                  {/* Actions */}
                  <div className="flex gap-4">
                    <button
                      onClick={resetUpload}
                      className="flex-1 px-6 py-3 glass rounded-lg font-semibold text-white hover:bg-white/10 transition-colors"
                    >
                      Analyze Another PDF
                    </button>
                    <button
                      onClick={saveReport}
                      disabled={!analysisResult}
                      className="flex-1 px-6 py-3 bg-gradient-to-r from-blue-500 to-purple-500 rounded-lg font-semibold text-white hover:opacity-90 transition-opacity disabled:opacity-50 disabled:cursor-not-allowed"
                    >
                      Save Report
                    </button>
                  </div>
                </motion.div>
              )}
            </motion.div>
          )}
        </div>
      </div>
    </div>
  )
}
