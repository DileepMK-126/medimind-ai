"""
MediMind AI - FastAPI Backend
Medical Intelligence Assistant with RAG and QLoRA Fine-Tuning
"""

from __future__ import annotations

import json
import logging
import os
import sys
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, Dict, List, Optional

import torch
from dotenv import load_dotenv
from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel

BACKEND_DIR = Path(__file__).resolve().parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

try:
    from .config import Settings
    from .gpu_monitor import GPUMonitor
    from .model_inference import ModelInference
    from .rag import RAGPipeline, extract_text_from_pdf
    from .groq import GroqAssistant
except Exception:
    from config import Settings
    from gpu_monitor import GPUMonitor
    from model_inference import ModelInference
    from rag import RAGPipeline, extract_text_from_pdf
    from groq import GroqAssistant

BASE_DIR = BACKEND_DIR.parent
load_dotenv(BASE_DIR / ".env")

settings = Settings()

app = FastAPI(
    title="MediMind AI",
    description="Medical Intelligence Assistant using LLaMA 3, QLoRA, and RAG",
    version="1.0.0"
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("medimind")

@app.exception_handler(Exception)
async def handle_exceptions(request: Request, exc: Exception):
    if isinstance(exc, HTTPException):
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})

    logger.exception("Unhandled exception for %s %s", request.method, request.url)
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@asynccontextmanager
async def lifespan(app: FastAPI):
    await startup_event()
    yield

app.router.lifespan_context = lifespan

# Global instances
rag_pipeline = None
model_inference = None
groq_assistant = None

# Data directories
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
VECTOR_DB_DIR = BASE_DIR / "vector_db"
MODELS_DIR = BASE_DIR / "models"

# Create directories
DATA_DIR.mkdir(exist_ok=True)
VECTOR_DB_DIR.mkdir(exist_ok=True)
MODELS_DIR.mkdir(exist_ok=True)

rag_pipeline: Optional[RAGPipeline] = None
model_inference: Optional[ModelInference] = None
gpu_monitor = GPUMonitor() if settings.enable_gpu_monitoring else None


class ChatRequest(BaseModel):
    query: str
    use_rag: bool = True
    conversation_history: Optional[List[Dict[str, str]]] = None


class ChatResponse(BaseModel):
    response: str
    sources: List[Dict[str, Any]]
    confidence: float
    provider: str
    gpu_usage: Dict[str, Any]


class DocumentInfo(BaseModel):
    filename: str
    pages: int
    chunks: int
    upload_time: str


class UploadResponse(BaseModel):
    message: str
    document: DocumentInfo
    analysis: Dict[str, Any]


class SystemStatus(BaseModel):
    model_loaded: bool
    rag_enabled: bool
    gpu_available: bool
    gpu_name: str
    gpu_memory_used: float
    gpu_memory_total: float
    documents_indexed: int


async def load_model_background():
    """Load model asynchronously in background to avoid blocking startup"""
    global model_inference
    import asyncio
    
    model_name = settings.model_name
    if settings.huggingface_token is None and "meta-llama" in settings.model_name.lower():
        print("WARNING: Hugging Face token not provided. Meta-LLaMA access is not available, switching to fallback model.")
        model_name = "gpt2"

    try:
        # Run in thread pool to avoid blocking event loop
        await asyncio.get_event_loop().run_in_executor(
            None,
            lambda: _load_model_sync(model_name)
        )
        print("Model Inference initialized")
    except Exception as e:
        print(f"WARNING: Model Inference initialization failed: {e}")
        if settings.model_name.lower() != "gpt2":
            try:
                print("Trying fallback model gpt2 on CPU")
                await asyncio.get_event_loop().run_in_executor(
                    None,
                    lambda: _load_model_sync("gpt2")
                )
                print("Fallback model loaded successfully")
            except Exception as fallback_error:
                print(f"WARNING: Fallback model initialization failed: {fallback_error}")
                model_inference = None
        else:
            model_inference = None

def _load_model_sync(model_name: str):
    """Synchronous model loading (runs in thread pool)"""
    global model_inference
    model_inference = ModelInference(
        model_name=model_name,
        adapter_path=str(MODELS_DIR / "qlora_adapter") if model_name != "gpt2" else None,
        device=settings.device,
        hf_token=settings.huggingface_token,
        max_length=settings.max_new_tokens,
        use_bf16=settings.use_bf16
    )

async def startup_event():
    """Initialize RAG pipeline and model on startup"""
    global rag_pipeline, model_inference, groq_assistant
    import asyncio
    
    print("Initializing MediMind AI Backend...")
    
    # Check GPU availability
    if torch.cuda.is_available():
        print(f"GPU Available: {torch.cuda.get_device_name(0)}")
        print(f"   CUDA Version: {torch.version.cuda}")
        print(f"   PyTorch Version: {torch.__version__}")
    else:
        print("GPU not available, using CPU")
    
    # Propagate HF auth token for RAG embeddings and Hugging Face Hub access
    if settings.huggingface_token:
        os.environ["HUGGINGFACEHUB_API_TOKEN"] = settings.huggingface_token
        os.environ["HF_TOKEN"] = settings.huggingface_token
        print("Hugging Face token loaded for hub access")

    # Initialize RAG Pipeline (fast, synchronous)
    try:
        rag_pipeline = RAGPipeline(
            vector_db_path=str(VECTOR_DB_DIR),
            embedding_model="sentence-transformers/all-MiniLM-L6-v2"
        )
        print("RAG Pipeline initialized")
    except Exception as e:
        print(f"WARNING: RAG Pipeline initialization failed: {e}")
        rag_pipeline = None

    # Initialize Groq hybrid assistant if credentials are available
    try:
        groq_token = settings.groq_api_key or settings.huggingface_token
        if groq_token:
            groq_assistant = GroqAssistant(
                api_key=groq_token,
                model=settings.groq_model,
                timeout=90.0
            )
            print("Groq assistant initialized")
        else:
            print("Groq assistant not initialized: no API key configured")
            groq_assistant = None
    except Exception as e:
        print(f"WARNING: Groq assistant initialization failed: {e}")
        groq_assistant = None
    
    # Load model in background (non-blocking)
    print("Starting model download in background (this may take several minutes on CPU)...")
    asyncio.create_task(load_model_background())

    print("MediMind AI Backend ready! API endpoints available.")


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "MediMind AI - Medical Intelligence Assistant",
        "version": "1.0.0",
        "status": "operational"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    gpu_available = torch.cuda.is_available()
    gpu_memory = {}
    
    if gpu_available:
        gpu_memory = {
            "used": torch.cuda.memory_allocated(0) / 1024**3,
            "total": torch.cuda.get_device_properties(0).total_memory / 1024**3,
            "name": torch.cuda.get_device_name(0)
        }
    
    return {
        "status": "healthy",
        "gpu_available": gpu_available,
        "gpu_memory": gpu_memory,
        "rag_loaded": rag_pipeline is not None,
        "model_loaded": model_inference is not None
    }


@app.get("/ready")
async def ready_check():
    """Check if backend is fully ready (API + RAG + Model)"""
    return {
        "api_ready": True,
        "rag_ready": rag_pipeline is not None,
        "model_ready": model_inference is not None,
        "status": "ready" if model_inference is not None else "initializing",
        "message": "Backend is fully ready" if model_inference is not None else "Model is still loading (this may take several minutes on CPU)..."
    }


@app.get("/status", response_model=SystemStatus)
async def get_system_status():
    """Get detailed system status"""
    gpu_available = torch.cuda.is_available()
    gpu_name = ""
    gpu_memory_used = 0.0
    gpu_memory_total = 0.0
    
    if gpu_available:
        gpu_name = torch.cuda.get_device_name(0)
        gpu_memory_used = torch.cuda.memory_allocated(0) / 1024**3
        gpu_memory_total = torch.cuda.get_device_properties(0).total_memory / 1024**3
    
    documents_indexed = 0
    if rag_pipeline is not None and rag_pipeline.vector_store is not None:
        try:
            documents_indexed = int(getattr(rag_pipeline.vector_store.index, "ntotal", 0))
        except Exception:
            documents_indexed = len(getattr(rag_pipeline.vector_store.docstore, "_dict", {}))
    
    return SystemStatus(
        model_loaded=model_inference is not None,
        rag_enabled=rag_pipeline is not None,
        gpu_available=gpu_available,
        gpu_name=gpu_name,
        gpu_memory_used=gpu_memory_used,
        gpu_memory_total=gpu_memory_total,
        documents_indexed=documents_indexed
    )


class ResearchRequest(BaseModel):
    query: str


class DocumentMetadata(BaseModel):
    id: str
    filename: str
    upload_date: str
    chunks: int


class ResearchResponse(BaseModel):
    success: bool
    answer: str
    sources: List[Dict[str, Any]]
    confidence: float


class DocumentsResponse(BaseModel):
    success: bool
    documents: List[DocumentMetadata]


MEDICAL_QUERY_KEYWORDS = [
    "medical", "health", "diagnosis", "diagnoses", "symptom", "symptoms",
    "treatment", "treatments", "disease", "diseases", "clinical", "patient",
    "medication", "drug", "therapy", "surgery", "condition", "research",
    "lab", "imaging", "scan", "report", "hospital", "doctor", "nurse"
]


def _is_medical_query(query: str) -> bool:
    lower_query = query.lower()
    return any(keyword in lower_query for keyword in MEDICAL_QUERY_KEYWORDS)


def _should_use_rag(query: str) -> tuple[bool, str, List[Dict[str, Any]]]:
    if not rag_pipeline:
        return _is_medical_query(query), "", []

    context, sources = rag_pipeline.retrieve(query, k=5, score_threshold=0.5)
    if sources:
        return True, context, sources

    return _is_medical_query(query), "", []


def compute_confidence_from_sources(sources: List[Dict[str, Any]]) -> float:
    if not sources:
        return 0.60

    numeric_scores = []
    for source in sources:
        try:
            numeric_scores.append(float(source.get("score", 0.0)))
        except Exception:
            continue

    if not numeric_scores:
        return 0.75

    avg_score = sum(numeric_scores) / len(numeric_scores)
    if all(0.0 <= score <= 1.0 for score in numeric_scores):
        return float(min(0.99, max(0.6, avg_score)))

    return float(min(0.99, max(0.55, 1.0 / (1.0 + avg_score))))


@app.post("/research", response_model=ResearchResponse)
async def research(request: ResearchRequest):
    """Research search backed by RAG and LLaMA inference"""
    if not model_inference:
        raise HTTPException(status_code=503, detail="Model not loaded")

    if not request.query.strip():
        raise HTTPException(status_code=422, detail="Query is required")

    try:
        context, sources = ("", [])
        if rag_pipeline:
            context, sources = rag_pipeline.retrieve(request.query, k=5, score_threshold=0.5)

        answer = model_inference.generate(
            query=request.query,
            context=context,
            conversation_history=[]
        )

        confidence = compute_confidence_from_sources(sources)

        return ResearchResponse(
            success=True,
            answer=answer,
            sources=sources,
            confidence=confidence
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/documents", response_model=DocumentsResponse)
async def get_documents():
    """List indexed documents and metadata"""
    if not rag_pipeline:
        raise HTTPException(status_code=503, detail="RAG Pipeline not loaded")

    documents = [DocumentMetadata(**doc) for doc in rag_pipeline.list_documents()]
    return DocumentsResponse(success=True, documents=documents)


@app.delete("/documents/{document_id}")
async def delete_document(document_id: str):
    """Delete a document from the RAG store and cleanup metadata files"""
    if not rag_pipeline:
        raise HTTPException(status_code=503, detail="RAG Pipeline not loaded")

    existing_documents = rag_pipeline.list_documents()
    if not any(doc.get("id") == document_id for doc in existing_documents):
        raise HTTPException(status_code=404, detail="Document not found")

    try:
        rag_pipeline.delete_document(document_id)
        file_path = DATA_DIR / document_id
        if file_path.exists():
            file_path.unlink()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    return {"success": True, "id": document_id}


class TextPayload(BaseModel):
    text: str
    max_length: Optional[int] = 500


@app.post("/summarize-text")
async def summarize_text(payload: TextPayload):
    """Summarize raw text or retrieved research content"""
    if not model_inference:
        raise HTTPException(status_code=503, detail="Model not loaded")
    if not payload.text.strip():
        raise HTTPException(status_code=422, detail="Text is required for summarization")

    try:
        summary = model_inference.summarize(payload.text, max_length=payload.max_length or 500)
        return {"summary": summary}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Process chat query with hybrid routing and optional RAG"""
    if not request.query.strip():
        raise HTTPException(status_code=422, detail="Query is required")

    if not model_inference and not groq_assistant:
        raise HTTPException(status_code=503, detail="No chat backend is currently available")

    try:
        provider = "groq"
        sources: List[Dict[str, Any]] = []
        confidence = 0.60
        answer = ""

        rag_route, context, sources = _should_use_rag(request.query) if request.use_rag else (False, "", [])

        if rag_route and model_inference:
            try:
                answer = model_inference.generate(
                    query=request.query,
                    context=context,
                    conversation_history=request.conversation_history or []
                )
                confidence = compute_confidence_from_sources(sources)
                provider = "llama_rag"
            except Exception as e:
                logger.warning("RAG route failed: %s. Falling back to Groq.", e)
                rag_route = False

        if not rag_route:
            if groq_assistant:
                answer = groq_assistant.chat(
                    query=request.query,
                    conversation_history=request.conversation_history or []
                )
                provider = "groq"
                confidence = 0.65
            elif model_inference:
                answer = model_inference.generate(
                    query=request.query,
                    context="",
                    conversation_history=request.conversation_history or []
                )
                provider = "llama"
                confidence = 0.55
            else:
                raise HTTPException(status_code=503, detail="No available model to handle the request")

        gpu_usage = {}
        if torch.cuda.is_available():
            gpu_usage = {
                "memory_used_gb": torch.cuda.memory_allocated(0) / 1024**3,
                "memory_total_gb": torch.cuda.get_device_properties(0).total_memory / 1024**3,
                "utilization": torch.cuda.memory_allocated(0) / torch.cuda.get_device_properties(0).total_memory * 100
            }

        return ChatResponse(
            response=answer,
            sources=sources if provider != "groq" else [],
            confidence=confidence,
            provider=provider,
            gpu_usage=gpu_usage
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/chat/stream")
async def chat_stream(request: ChatRequest):
    """Streaming chat response"""
    if not request.query.strip():
        raise HTTPException(status_code=422, detail="Query is required")

    if not model_inference and not groq_assistant:
        raise HTTPException(status_code=503, detail="No chat backend is currently available")

    async def generate():
        provider = "groq"
        confidence = 0.60
        sources: List[Dict[str, Any]] = []

        try:
            rag_route, context, sources = _should_use_rag(request.query) if request.use_rag else (False, "", [])

            if rag_route and model_inference:
                stream_source = model_inference.generate_stream(
                    query=request.query,
                    context=context,
                    conversation_history=request.conversation_history or []
                )
                provider = "llama_rag"
                confidence = compute_confidence_from_sources(sources)
            elif groq_assistant:
                stream_source = groq_assistant.stream(
                    query=request.query,
                    conversation_history=request.conversation_history or []
                )
                provider = "groq"
                confidence = 0.65
            elif model_inference:
                stream_source = model_inference.generate_stream(
                    query=request.query,
                    context="",
                    conversation_history=request.conversation_history or []
                )
                provider = "llama"
                confidence = 0.55
            else:
                raise HTTPException(status_code=503, detail="No available model to handle the request")

            for chunk in stream_source:
                yield f"data: {json.dumps({'chunk': chunk})}\n\n"

            if sources:
                yield f"data: {json.dumps({'sources': sources})}\n\n"
            yield f"data: {json.dumps({'provider': provider, 'confidence': confidence})}\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'error': str(e)})}\n\n"

    return StreamingResponse(generate(), media_type="text/event-stream")


@app.get("/gpu")
async def get_gpu_status():
    """Get GPU monitoring metrics"""
    if settings.enable_gpu_monitoring and gpu_monitor is not None:
        stats = gpu_monitor.get_metrics()
        if stats:
            return {
                "gpu_name": stats.get("name", "Unknown"),
                "utilization": stats.get("utilization", 0.0),
                "memory_used": round(stats.get("memory_used", 0.0), 2),
                "memory_total": round(stats.get("memory_total", 0.0), 2),
                "temperature": round(stats.get("temperature", 0.0), 2)
            }

    if torch.cuda.is_available():
        memory_total = torch.cuda.get_device_properties(0).total_memory / 1024**3
        return {
            "gpu_name": torch.cuda.get_device_name(0),
            "utilization": 0.0,
            "memory_used": round(torch.cuda.memory_allocated(0) / 1024**3, 2),
            "memory_total": round(memory_total, 2),
            "temperature": 0.0
        }

    raise HTTPException(status_code=503, detail="GPU monitoring unavailable")


@app.post("/upload-pdf", response_model=UploadResponse)
async def upload_pdf(file: UploadFile = File(...)):
    """Upload and process PDF document"""
    print("[UPLOAD] Received upload request")
    if not file.filename:
        raise HTTPException(status_code=400, detail="Uploaded file must have a filename")

    safe_filename = Path(file.filename).name
    print(f"[UPLOAD] Filename: {safe_filename}")
    print(f"[UPLOAD] Content type: {file.content_type}")

    if rag_pipeline is None:
        print("[UPLOAD] ERROR: RAG Pipeline not loaded")
        raise HTTPException(status_code=503, detail="RAG Pipeline not loaded")

    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    file_path = DATA_DIR / safe_filename
    if file_path.exists():
        raise HTTPException(status_code=409, detail="A document with the same filename already exists")

    try:
        content = await file.read()
        if len(content) > settings.pdf_upload_max_mb * 1024 * 1024:
            raise HTTPException(status_code=413, detail=f"PDF exceeds the upload limit of {settings.pdf_upload_max_mb} MB")

        # Save uploaded file
        print(f"[UPLOAD] Saving file to: {file_path}")
        file_path.write_bytes(content)
        print(f"[UPLOAD] File saved successfully")
        
        # Process PDF
        print(f"[UPLOAD] Starting PDF ingestion...")
        doc_info_raw = rag_pipeline.ingest_pdf(str(file_path))
        print(f"[UPLOAD] PDF ingestion completed: {doc_info_raw}")

        # Create DocumentInfo with proper types
        doc_info = DocumentInfo(
            filename=doc_info_raw.get("filename", safe_filename),
            pages=int(doc_info_raw.get("pages", 0)),
            chunks=int(doc_info_raw.get("chunks", 0)),
            upload_time=str(doc_info_raw.get("upload_time", ""))
        )

        analysis = {
            "summary": "PDF uploaded successfully. Analysis will be available once the document is processed by the RAG pipeline.",
            "keyFindings": [
                "Document uploaded to vector database",
                "Text extraction completed",
                "Ready for RAG retrieval"
            ],
            "recommendations": [
                "Use the Chat interface to query this document",
                "Upload additional documents for better context",
                "Use the Research Assistant to find related papers"
            ],
            "riskIndicators": []
        }

        if model_inference:
            try:
                text = extract_text_from_pdf(str(file_path))
                analysis["summary"] = model_inference.summarize(text)
                simplified = model_inference.simplify_medical_report(text)
                if isinstance(simplified, dict):
                    # Convert risk_indicators string to list
                    risk_str = simplified.get("risk_indicators", "").strip()
                    analysis["riskIndicators"] = [r.strip() for r in risk_str.split("\n") if r.strip()] if risk_str else []
                    if simplified.get("simple_explanation"):
                        analysis["keyFindings"].insert(0, simplified["simple_explanation"])
                else:
                    analysis["keyFindings"].insert(0, str(simplified))
            except Exception as analysis_error:
                print(f"[UPLOAD] Analysis generation failed: {analysis_error}")

        return UploadResponse(
            message="PDF processed successfully",
            document=doc_info,
            analysis=analysis
        )
    
    except Exception as e:
        import traceback
        print(f"[UPLOAD] ERROR: {str(e)}")
        print(f"[UPLOAD] Traceback:")
        print(traceback.format_exc())
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
