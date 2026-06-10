"""
MediMind AI - Document Ingestion Pipeline
Process and ingest medical documents into vector database
"""

import argparse
from pathlib import Path
from typing import List, Dict, Any
import json
from backend.rag import RAGPipeline, extract_text_from_pdf, clean_text


class DocumentIngestor:
    """Document ingestion pipeline for medical documents"""
    
    def __init__(
        self,
        vector_db_path: str = "./vector_db",
        data_dir: str = "./data",
        embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    ):
        self.vector_db_path = Path(vector_db_path)
        self.data_dir = Path(data_dir)
        self.embedding_model = embedding_model
        
        # Initialize RAG pipeline
        self.rag_pipeline = RAGPipeline(
            vector_db_path=str(self.vector_db_path),
            embedding_model=embedding_model
        )
        
        print("Document Ingestor initialized")
    
    def ingest_directory(self, directory: str) -> List[Dict[str, Any]]:
        """Ingest all documents from a directory"""
        directory = Path(directory)
        
        if not directory.exists():
            raise FileNotFoundError(f"Directory not found: {directory}")
        
        results = []
        
        # Get all PDF files
        pdf_files = list(directory.glob("*.pdf"))
        
        print(f"Found {len(pdf_files)} PDF files")
        
        for pdf_file in pdf_files:
            try:
                print(f"Processing: {pdf_file.name}")
                result = self.ingest_pdf(str(pdf_file))
                results.append(result)
                print(f"Processed: {pdf_file.name}")
            except Exception as e:
                print(f"Failed to process {pdf_file.name}: {e}")
                results.append({
                    "filename": pdf_file.name,
                    "status": "failed",
                    "error": str(e)
                })
        
        return results
    
    def ingest_pdf(self, pdf_path: str) -> Dict[str, Any]:
        """Ingest a single PDF document"""
        result = self.rag_pipeline.ingest_pdf(pdf_path)
        result["status"] = "success"
        return result
    
    def ingest_text_file(self, text_path: str) -> Dict[str, Any]:
        """Ingest a text file"""
        text_path = Path(text_path)
        
        with open(text_path, 'r', encoding='utf-8') as f:
            text = f.read()
        
        # Clean text
        text = clean_text(text)
        
        # Ingest
        result = self.rag_pipeline.ingest_text(text, source=text_path.name)
        result["status"] = "success"
        return result
    
    def ingest_json_dataset(self, json_path: str) -> Dict[str, Any]:
        """Ingest medical knowledge from JSON dataset"""
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        results = []
        
        if isinstance(data, list):
            for item in data:
                # Extract text from item
                text = self._extract_text_from_item(item)
                if text:
                    result = self.rag_pipeline.ingest_text(
                        text,
                        source=f"{Path(json_path).stem}_{item.get('id', 'unknown')}"
                    )
                    results.append(result)
        elif isinstance(data, dict):
            text = self._extract_text_from_item(data)
            if text:
                result = self.rag_pipeline.ingest_text(text, source=Path(json_path).name)
                results.append(result)
        
        return {
            "status": "success",
            "items_processed": len(results),
            "results": results
        }
    
    def _extract_text_from_item(self, item: Dict[str, Any]) -> str:
        """Extract text from dataset item"""
        text_parts = []
        
        # Common field names for medical datasets
        text_fields = [
            "text", "content", "description", "summary",
            "question", "answer", "instruction", "output"
        ]
        
        for field in text_fields:
            if field in item and item[field]:
                text_parts.append(str(item[field]))
        
        return " ".join(text_parts)
    
    def create_medical_knowledge_base(self):
        """Sample knowledge base creation is disabled. Use real documents instead."""
        raise RuntimeError(
            "Sample knowledge base creation is disabled. "
            "Ingest real documents or datasets instead of using fake/demo content."
        )
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get ingestion statistics"""
        documents = self.rag_pipeline.list_documents()
        
        total_chunks = sum(doc["chunks"] for doc in documents)
        
        return {
            "total_documents": len(documents),
            "total_chunks": total_chunks,
            "documents": documents
        }


def main():
    """Main ingestion function"""
    parser = argparse.ArgumentParser(description="Document Ingestion for MediMind AI")
    parser.add_argument("--action", type=str, required=True, choices=["pdf", "directory", "text", "json", "stats"], help="Action to perform")
    parser.add_argument("--path", type=str, help="Path to file or directory")
    parser.add_argument("--vector_db", type=str, default="./vector_db", help="Vector database path")
    parser.add_argument("--data_dir", type=str, default="./data", help="Data directory")
    
    args = parser.parse_args()
    
    # Initialize ingestor
    ingestor = DocumentIngestor(
        vector_db_path=args.vector_db,
        data_dir=args.data_dir
    )
    
    # Perform action
    if args.action == "pdf":
        if not args.path:
            print("Error: --path is required for PDF ingestion")
            return
        result = ingestor.ingest_pdf(args.path)
        print(json.dumps(result, indent=2))
    
    elif args.action == "directory":
        if not args.path:
            print("Error: --path is required for directory ingestion")
            return
        results = ingestor.ingest_directory(args.path)
        print(json.dumps(results, indent=2))
    
    elif args.action == "text":
        if not args.path:
            print("Error: --path is required for text file ingestion")
            return
        result = ingestor.ingest_text_file(args.path)
        print(json.dumps(result, indent=2))
    
    elif args.action == "json":
        if not args.path:
            print("Error: --path is required for JSON dataset ingestion")
            return
        result = ingestor.ingest_json_dataset(args.path)
        print(json.dumps(result, indent=2))
    
    elif args.action == "stats":
        stats = ingestor.get_statistics()
        print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()
