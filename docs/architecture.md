# MediMind AI - Architecture Documentation

## System Architecture Overview

MediMind AI follows a modern microservices architecture with clear separation of concerns between the frontend, backend, and AI/ML components.

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         Client Layer                               │
│                    (Web Browser / Mobile)                          │
└────────────────────────────┬────────────────────────────────────┘
                             │ HTTPS
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Frontend Layer                                 │
│                   (Next.js 15 + TypeScript)                        │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │   Landing    │  │  Dashboard   │  │    Chat      │          │
│  │   Page       │  │              │  │   Interface  │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │ PDF Analyzer │  │  Research    │  │   Reports    │          │
│  │              │  │  Assistant   │  │              │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└────────────────────────────┬────────────────────────────────────┘
                             │ REST API
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      API Gateway Layer                             │
│                     (FastAPI + Uvicorn)                            │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │  Auth &      │  │  Rate        │  │  Request     │          │
│  │  Validation  │  │  Limiting    │  │  Logging     │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└────────────────────────────┬────────────────────────────────────┘
                             │
        ┌────────────────────┼────────────────────┐
        │                    │                    │
        ▼                    ▼                    ▼
┌──────────────┐   ┌──────────────┐   ┌──────────────┐
│  Chat        │   │  Document    │   │  Research    │
│  Service     │   │  Service     │   │  Service     │
└──────┬───────┘   └──────┬───────┘   └──────┬───────┘
       │                  │                  │
       └──────────────────┼──────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Business Logic Layer                            │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │  RAG         │  │  Model       │  │  Document    │          │
│  │  Pipeline    │  │  Inference   │  │  Processing  │          │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘          │
└─────────┼──────────────────┼──────────────────┼──────────────────┘
          │                  │                  │
          ▼                  ▼                  ▼
┌─────────────────────────────────────────────────────────────────┐
│                    AI/ML Layer                                     │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │  LLaMA 3     │  │  QLoRA       │  │  Embedding   │          │
│  │  8B          │  │  Adapter     │  │  Model       │          │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘          │
│         │                  │                  │                  │
│  ┌──────┴───────┐  ┌──────┴───────┐  ┌──────┴───────┐          │
│  │  Prompt      │  │  PEFT        │  │  FAISS       │          │
│  │  Templates   │  │  LoRA        │  │  Vector DB   │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Data Layer                                     │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │  Vector DB   │  │  Document    │  │  Model       │          │
│  │  (FAISS)     │  │  Store       │  │  Store       │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Infrastructure Layer                            │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │  NVIDIA H200 │  │  CUDA        │  │  Local Host  │          │
│  │  GPU         │  │  Runtime     │  │  Execution   │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└─────────────────────────────────────────────────────────────────┘
```

## Component Details

### Frontend Layer

**Technology Stack:**
- Next.js 15 (React Framework)
- TypeScript (Type Safety)
- Tailwind CSS (Styling)
- shadcn/ui (UI Components)
- Framer Motion (Animations)
- Lucide React (Icons)

**Key Components:**
1. **Landing Page** - Project introduction and feature showcase
2. **Dashboard** - System overview and quick actions
3. **Chat Interface** - Conversational AI interface
4. **PDF Analyzer** - Document upload and analysis
5. **Research Assistant** - Literature search and summarization
6. **Reports** - Historical analysis and exports
7. **Settings** - Configuration management

### Backend Layer

**Technology Stack:**
- FastAPI (Web Framework)
- Uvicorn (ASGI Server)
- Pydantic (Data Validation)
- Python 3.10+

**API Endpoints:**
- `GET /` - Root endpoint
- `GET /health` - Health check
- `GET /status` - System status
- `POST /chat` - Chat completion
- `POST /chat/stream` - Streaming chat
- `POST /upload-pdf` - PDF upload
- `GET /documents` - List documents
- `DELETE /documents/{id}` - Delete document
- `POST /research` - Research search and summarization
- `POST /summarize-text` - Text summarization

### RAG Pipeline

**Components:**
1. **Embedding Generation** - Convert text to vector embeddings
2. **Vector Database** - FAISS for similarity search
3. **Retriever** - Fetch relevant context
4. **Context Assembly** - Combine retrieved chunks
5. **Prompt Formatting** - Format for LLaMA 3

**Flow:**
```
Query → Embedding → FAISS Search → Top-k Results → Context → LLaMA 3 → Response
```

### Model Inference

**Components:**
1. **Base Model** - LLaMA 3 8B Instruct
2. **QLoRA Adapter** - Fine-tuned medical adapter
3. **Quantization** - 4-bit quantization with BitsAndBytes
4. **Prompt Templates** - Medical-specific prompts
5. **Generation Pipeline** - Text generation with streaming

**Optimizations:**
- 4-bit quantization (NF4)
- Mixed precision (BF16/FP16)
- Gradient checkpointing
- Batch optimization
- CUDA acceleration

### GPU Optimization

**Features:**
- CUDA memory management
- Mixed precision training
- Gradient checkpointing
- Batch size optimization
- GPU monitoring
- Memory profiling

**Monitoring Metrics:**
- GPU utilization
- Memory usage
- Temperature
- Power consumption
- Clock speeds

## Data Flow

### Chat Flow
```
User Query → Frontend → API → RAG Pipeline → Context Retrieval → 
Model Inference → Response Generation → API → Frontend → Display
```

### PDF Analysis Flow
```
PDF Upload → Frontend → API → Text Extraction → Chunking → 
Embedding Generation → FAISS Indexing → Analysis → Response
```

### Research Flow
```
Search Query → Frontend → API → Vector Search → Document Retrieval → 
Summarization → Key Point Extraction → Response
```

## Security Considerations

1. **API Authentication** - Token-based authentication
2. **Input Validation** - Pydantic models for validation
3. **Rate Limiting** - Prevent abuse
4. **Data Encryption** - Encrypt sensitive data
5. **CORS Configuration** - Cross-origin resource sharing
6. **GPU Isolation** - Dedicated GPU access and resource management

## Scalability

**Horizontal Scaling:**
- Stateless API design
- Load balancer compatible

**Vertical Scaling:**
- GPU resource allocation
- Memory optimization
- Batch processing

## Deployment Architecture

**Development:**
- Local development with independent frontend and backend processes
- Hot reload for frontend
- Auto-reload for backend

**Production:**
- Kubernetes deployment
- GPU node pools
- Load balancing
- Auto-scaling

## Monitoring & Observability

**Metrics:**
- GPU utilization
- API response times
- Error rates
- Memory usage
- Request throughput

**Logging:**
- Structured logging
- Request tracing
- Error tracking
- Performance monitoring
