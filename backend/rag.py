"""
MediMind AI - RAG Pipeline
Retrieval-Augmented Generation with FAISS and LangChain
"""

from typing import List, Tuple, Dict, Any, Optional
from pathlib import Path
import torch
import numpy as np
from datetime import datetime

# LangChain imports
try:
    from langchain_text_splitters import RecursiveCharacterTextSplitter
except ImportError:
    from langchain.text_splitter import RecursiveCharacterTextSplitter

from langchain_community.vectorstores.faiss import FAISS
from langchain_community.embeddings.huggingface import HuggingFaceEmbeddings

try:
    from langchain_core.documents import Document
except ImportError:
    from langchain.schema import Document

# PDF processing
from pypdf import PdfReader
import pytesseract
from PIL import Image
import io


class RAGPipeline:
    """RAG Pipeline for medical document retrieval and context generation"""
    
    def __init__(
        self,
        vector_db_path: str,
        embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2",
        chunk_size: int = 512,
        chunk_overlap: int = 50
    ):
        self.vector_db_path = Path(vector_db_path)
        self.embedding_model_name = embedding_model
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        
        # Initialize embedding model
        self.embeddings = HuggingFaceEmbeddings(
            model_name=embedding_model,
            model_kwargs={'device': 'cuda' if torch.cuda.is_available() else 'cpu'},
            encode_kwargs={'normalize_embeddings': True}
        )
        
        # Initialize text splitter
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", ". ", " ", ""]
        )
        
        # Load or create vector store
        self.vector_store = self._load_or_create_vector_store()
        
        print(f"RAG Pipeline initialized with {len(self.vector_store.docstore._dict) if self.vector_store else 0} documents")
    
    def _load_or_create_vector_store(self) -> Optional[FAISS]:
        """Load existing vector store or create new one"""
        index_path = self.vector_db_path / "index"
        
        if index_path.exists():
            try:
                print(f"Loading existing vector store from {index_path}")
                return FAISS.load_local(
                    str(index_path),
                    self.embeddings,
                    allow_dangerous_deserialization=True
                )
            except Exception as e:
                print(f"Failed to load vector store: {e}")
                return None
        else:
            print("Creating new vector store")
            return None
    
    def _save_vector_store(self):
        """Save vector store to disk"""
        if self.vector_store:
            index_path = self.vector_db_path / "index"
            index_path.mkdir(parents=True, exist_ok=True)
            self.vector_store.save_local(str(index_path))
            print(f"Vector store saved to {index_path}")
    
    def ingest_pdf(self, pdf_path: str) -> Dict[str, Any]:
        """Ingest PDF document into vector store"""
        print(f"[RAG] Starting PDF ingestion for: {pdf_path}")
        try:
            # Extract and clean text from PDF
            print(f"[RAG] Extracting text from PDF...")
            text = clean_text(extract_text_from_pdf(pdf_path))
            print(f"[RAG] Extracted text length: {len(text)} characters")
            
            if not text or len(text.strip()) < 10:
                raise ValueError("PDF contains insufficient text. The PDF may be image-based or corrupted. Please try a text-based PDF.")
            
            # Split text into chunks
            print(f"[RAG] Splitting text into chunks...")
            chunks = self.text_splitter.split_text(text)
            print(f"[RAG] Created {len(chunks)} chunks")
            
            # Create documents with metadata
            documents = []
            filename = Path(pdf_path).name
            print(f"[RAG] Creating documents with metadata...")
            
            for i, chunk in enumerate(chunks):
                doc = Document(
                    page_content=chunk,
                    metadata={
                        "source": filename,
                        "chunk_index": i,
                        "total_chunks": len(chunks),
                        "upload_time": datetime.now().isoformat()
                    }
                )
                documents.append(doc)
            
            # Add to vector store
            print(f"[RAG] Adding documents to vector store...")
            if self.vector_store is None:
                print(f"[RAG] Creating new vector store...")
                self.vector_store = FAISS.from_documents(documents, self.embeddings)
            else:
                print(f"[RAG] Adding to existing vector store...")
                self.vector_store.add_documents(documents)
            
            # Save vector store
            print(f"[RAG] Saving vector store...")
            self._save_vector_store()
            
            # Get page count
            print(f"[RAG] Getting page count...")
            page_count = len(PdfReader(pdf_path).pages)
            print(f"[RAG] PDF has {page_count} pages")
            
            result = {
                "filename": filename,
                "pages": page_count,
                "chunks": len(chunks),
                "upload_time": datetime.now().isoformat()
            }
            print(f"[RAG] Ingestion completed successfully: {result}")
            return result
        
        except Exception as e:
            import traceback
            print(f"[RAG] ERROR during ingestion: {str(e)}")
            print(f"[RAG] Traceback:")
            print(traceback.format_exc())
            raise Exception(f"Failed to ingest PDF: {str(e)}")
    
    def ingest_text(self, text: str, source: str = "manual_input") -> Dict[str, Any]:
        """Ingest raw text into vector store"""
        try:
            text = clean_text(text)
            if not text or len(text.strip()) < 10:
                raise ValueError("Text contains insufficient content for ingestion.")

            chunks = self.text_splitter.split_text(text)
            
            documents = []
            
            for i, chunk in enumerate(chunks):
                if not chunk.strip():
                    continue
                doc = Document(
                    page_content=chunk,
                    metadata={
                        "source": source,
                        "chunk_index": i,
                        "total_chunks": len(chunks),
                        "upload_time": datetime.now().isoformat()
                    }
                )
                documents.append(doc)
            
            if not documents:
                raise ValueError("No valid text chunks were created for ingestion.")

            if self.vector_store is None:
                self.vector_store = FAISS.from_documents(documents, self.embeddings)
            else:
                self.vector_store.add_documents(documents)
            
            self._save_vector_store()
            
            return {
                "source": source,
                "chunks": len(documents),
                "upload_time": datetime.now().isoformat()
            }
        
        except Exception as e:
            raise Exception(f"Failed to ingest text: {str(e)}")
    
    def retrieve(
        self,
        query: str,
        k: int = 3,
        score_threshold: float = 0.5
    ) -> Tuple[str, List[Dict[str, Any]]]:
        """Retrieve relevant context for query"""
        if not self.vector_store:
            return "", []
        
        try:
            results = self.vector_store.similarity_search_with_score(
                query,
                k=k
            )
            
            if not results:
                return "", []

            # Determine whether higher or lower scores are better based on result ordering
            higher_is_better = results[0][1] >= results[-1][1]
            filtered_results = []
            for doc, score in results:
                if score is None:
                    continue
                if higher_is_better and score >= score_threshold:
                    filtered_results.append((doc, score))
                elif not higher_is_better and score <= score_threshold:
                    filtered_results.append((doc, score))

            if not filtered_results:
                return "", []

            context_chunks = []
            sources = []

            for doc, score in filtered_results:
                content = doc.page_content
                sources.append({
                    "source": doc.metadata.get("source", "unknown"),
                    "score": float(score),
                    "metadata": doc.metadata
                })
                context_chunks.append(content)
            
            context = "\n\n".join(context_chunks)
            return context, sources
        
        except Exception as e:
            print(f"Retrieval error: {e}")
            return "", []
    
    def list_documents(self) -> List[Dict[str, Any]]:
        """List all indexed documents with stable metadata"""
        if not self.vector_store:
            return []

        documents: Dict[str, Dict[str, Any]] = {}
        for _, doc in self.vector_store.docstore._dict.items():
            source = doc.metadata.get("source", "unknown")
            upload_time = doc.metadata.get("upload_time", "")

            if source not in documents:
                documents[source] = {
                    "id": source,
                    "filename": source,
                    "upload_date": upload_time,
                    "chunks": 0
                }

            documents[source]["chunks"] += 1

        return list(documents.values())
    
    def delete_document(self, filename: str):
        """Delete a document from the vector store"""
        if not self.vector_store:
            return
        
        try:
            # Filter out documents from the specified file
            docs_to_keep = []
            for doc_id, doc in self.vector_store.docstore._dict.items():
                if doc.metadata.get("source") != filename:
                    docs_to_keep.append(doc)
            
            # Recreate vector store with remaining documents
            if docs_to_keep:
                self.vector_store = FAISS.from_documents(docs_to_keep, self.embeddings)
            else:
                self.vector_store = None
            
            # Save updated vector store
            self._save_vector_store()
            
            print(f"Document {filename} deleted successfully")
        
        except Exception as e:
            raise Exception(f"Failed to delete document: {str(e)}")
    
    def search(self, query: str, k: int = 5) -> List[Dict[str, Any]]:
        """Search for relevant documents"""
        if not self.vector_store:
            return []
        
        try:
            results = self.vector_store.similarity_search_with_score(query, k=k)
            
            return [
                {
                    "content": doc.page_content,
                    "source": doc.metadata.get("source", "unknown"),
                    "score": float(score),
                    "metadata": doc.metadata
                }
                for doc, score in results
            ]
        
        except Exception as e:
            print(f"Search error: {e}")
            return []


def extract_text_from_pdf(pdf_path: str) -> str:
    """Extract text from PDF file with optional OCR fallback for image-based PDFs"""
    try:
        reader = PdfReader(pdf_path)
        text = ""
        
        for page in reader.pages:
            extracted = page.extract_text()
            if extracted:
                text += extracted + "\n"
        
        # If no text extracted, try OCR (optional)
        if not text or len(text.strip()) < 10:
            print("[PDF] No text found, attempting OCR...")
            try:
                text = extract_text_with_ocr(pdf_path)
            except Exception as ocr_error:
                print(f"[PDF] OCR failed: {ocr_error}")
                print("[PDF] OCR is optional. For image-based PDFs, install Tesseract OCR.")
                raise ValueError("PDF contains insufficient text. The PDF appears to be image-based (scanned). For scanned PDFs, install Tesseract OCR on your system. See: https://github.com/tesseract-ocr/tesseract")
        
        return text.strip()
    
    except ValueError:
        raise
    except Exception as e:
        raise Exception(f"Failed to extract text from PDF: {str(e)}")


def extract_text_with_ocr(pdf_path: str) -> str:
    """Extract text from PDF using OCR for image-based PDFs"""
    try:
        import fitz  # PyMuPDF
        doc = fitz.open(pdf_path)
        text = ""
        
        for page_num in range(len(doc)):
            page = doc.load_page(page_num)
            # Convert page to image
            pix = page.get_pixmap()
            img_data = pix.tobytes("png")
            
            # Use OCR on the image
            image = Image.open(io.BytesIO(img_data))
            page_text = pytesseract.image_to_string(image)
            text += page_text + "\n"
        
        doc.close()
        return text
    
    except ImportError:
        print("[PDF] PyMuPDF not available, trying basic OCR...")
        # Fallback to basic approach
        try:
            from pdf2image import convert_from_path
            images = convert_from_path(pdf_path)
            text = ""
            for image in images:
                text += pytesseract.image_to_string(image) + "\n"
            return text
        except ImportError:
            raise Exception("OCR requires PyMuPDF (pip install pymupdf) or pdf2image (pip install pdf2image) and pytesseract (pip install pytesseract). Also install Tesseract OCR on your system.")
    except Exception as e:
        raise Exception(f"OCR extraction failed: {str(e)}")


def clean_text(text: str) -> str:
    """Clean and normalize text"""
    # Remove excessive whitespace
    text = " ".join(text.split())
    
    # Remove special characters but keep medical terms
    # This is a simple implementation - can be enhanced
    
    return text.strip()
