# MediMind AI - API Documentation

## Base URL

The frontend reads the backend address from the environment variable `NEXT_PUBLIC_API_URL`.
For local development, this typically points to `http://localhost:8000`.

Example:

```bash
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Authentication

Currently, the API does not require authentication. In production, token-based authentication should be implemented.

## Endpoints

### Health Check

#### GET /health

Check if the API is running.

**Response:**
```json
{
  "status": "healthy",
  "gpu_available": true,
  "gpu_memory": {
    "used": 32.4,
    "total": 80.0
  },
  "rag_loaded": true,
  "model_loaded": true
}
```

### System Status

#### GET /status

Get detailed system status.

**Response:**
```json
{
  "model_loaded": true,
  "rag_enabled": true,
  "gpu_available": true,
  "gpu_name": "NVIDIA H200",
  "gpu_memory_used": 32.4,
  "gpu_memory_total": 80.0,
  "documents_indexed": 24
}
```

### Chat

#### POST /chat

Process a chat query with optional RAG.

**Request Body:**
```json
{
  "query": "What is diabetes?",
  "use_rag": true,
  "conversation_history": [
    {
      "role": "user",
      "content": "Hello"
    },
    {
      "role": "assistant",
      "content": "Hi! How can I help you?"
    }
  ]
}
```

**Response:**
```json
{
  "response": "Diabetes is a chronic metabolic condition...",
  "sources": [
    {
      "content": "Diabetes is characterized by elevated blood sugar levels...",
      "source": "medical_knowledge_base",
      "score": 0.15,
      "metadata": {
        "chunk_index": 0,
        "total_chunks": 5
      }
    }
  ],
  "confidence": 0.85,
  "gpu_usage": {
    "memory_used_gb": 32.5,
    "memory_total_gb": 80.0,
    "utilization": 78.5
  }
}
```

#### POST /chat/stream

Stream chat response for real-time updates.

**Request Body:** Same as POST /chat

**Response:** Server-Sent Events (SSE) stream

```
data: {"chunk": "Diabetes", "sources": []}

data: {"chunk": " is a", "sources": []}

data: {"chunk": " chronic", "sources": []}
```

### PDF Upload

#### POST /upload-pdf

Upload and process a PDF document.

**Request:** multipart/form-data with file

**Response:**
```json
{
  "message": "PDF processed successfully",
  "document": {
    "filename": "report.pdf",
    "pages": 12,
    "chunks": 48,
    "upload_time": "2024-01-15T10:30:00"
  }
}
```

### Documents

#### GET /documents

List all indexed documents.

**Response:**
```json
{
  "success": true,
  "documents": [
    {
      "id": "report.pdf",
      "filename": "report.pdf",
      "upload_date": "2024-01-15T10:30:00",
      "chunks": 48
    }
  ]
}
```

#### DELETE /documents/{id}

Delete a document from the index.

**Response:**
```json
{
  "success": true,
  "id": "report.pdf"
}
```

### Research

#### POST /research

Run a research query against the RAG pipeline and LLaMA model.

**Request Body:**
```json
{
  "query": "What are recent advances in diabetes treatment?"
}
```

**Response:**
```json
{
  "success": true,
  "answer": "Recent advances in diabetes treatment include...",
  "sources": [
    {
      "content": "Evidence from clinical guidelines...",
      "source": "report.pdf",
      "score": 0.92,
      "metadata": {}
    }
  ],
  "confidence": 0.94
}
```

### Summarize Text

#### POST /summarize-text

Summarize raw text or retrieved content.

**Request Body:**
```json
{
  "text": "Long medical paragraph...",
  "max_length": 300
}
```

**Response:**
```json
{
  "summary": "This medical text indicates..."
}
```

## Error Responses

All endpoints may return error responses in the following format:

```json
{
  "detail": "Error message description"
}
```

### Common Error Codes

- `400`: Bad Request - Invalid input data
- `404`: Not Found - Resource not found
- `500`: Internal Server Error - Server error
- `503`: Service Unavailable - Model or RAG not loaded

## Rate Limiting

Currently, no rate limiting is implemented. In production, implement rate limiting to prevent abuse.

## CORS

The API supports CORS for all origins. Configure appropriately for production.

## Example Usage

### Python Example

```python
import requests

# Chat endpoint
api_base_url = "http://localhost:8000"
response = requests.post(
    f"{api_base_url}/chat",
    json={
        "query": "What is diabetes?",
        "use_rag": True
    }
)
print(response.json())

# Upload PDF
with open("report.pdf", "rb") as f:
    response = requests.post(
        f"{api_base_url}/upload-pdf",
        files={"file": f}
    )
print(response.json())
```

### JavaScript Example

```javascript
const apiBaseUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

// Chat endpoint
const response = await fetch(`${apiBaseUrl}/chat`, {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    query: 'What is diabetes?',
    use_rag: true
  })
});
const data = await response.json();
console.log(data);

// Upload PDF
const formData = new FormData();
formData.append('file', fileInput.files[0]);
const uploadResponse = await fetch(`${apiBaseUrl}/upload-pdf`, {
  method: 'POST',
  body: formData
});
const uploadData = await uploadResponse.json();
console.log(uploadData);
```

### cURL Example

```bash
# Chat endpoint
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"query": "What is diabetes?", "use_rag": true}'

# Upload PDF
curl -X POST http://localhost:8000/upload-pdf \
  -F "file=@report.pdf"
```

## WebSocket Support

Streaming chat uses Server-Sent Events (SSE) for real-time updates.

### SSE Example

```javascript
const apiBaseUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
const eventSource = new EventSource(`${apiBaseUrl}/chat/stream`);

eventSource.onmessage = function(event) {
  const data = JSON.parse(event.data);
  if (data.chunk) {
    console.log(data.chunk);
  }
  if (data.sources) {
    console.log('Sources:', data.sources);
  }
};
```

## Data Models

### ChatRequest

```typescript
{
  query: string;
  use_rag?: boolean;
  conversation_history?: Array<{
    role: 'user' | 'assistant';
    content: string;
  }>;
}
```

### ChatResponse

```typescript
{
  response: string;
  sources: Array<{
    content: string;
    source: string;
    score: number;
    metadata: Record<string, any>;
  }>;
  confidence: number;
  gpu_usage: {
    memory_used_gb: number;
    memory_total_gb: number;
    utilization: number;
  };
}
```

### DocumentInfo

```typescript
{
  filename: string;
  pages: number;
  chunks: number;
  upload_time: string;
}
```

### SystemStatus

```typescript
{
  model_loaded: boolean;
  rag_enabled: boolean;
  gpu_available: boolean;
  gpu_name: string;
  gpu_memory_used: number;
  gpu_memory_total: number;
  documents_indexed: number;
}
```

## Performance Considerations

- **Latency**: Average response time < 2 seconds
- **Throughput**: Supports concurrent requests
- **Memory**: GPU memory ~40 GB for inference
- **Batch Processing**: Can process multiple documents simultaneously

## Security Considerations

- Implement authentication in production
- Add rate limiting
- Validate all input data
- Use HTTPS in production
- Implement CORS restrictions
- Add request logging and monitoring

## Versioning

Current API version: `v1.0.0`

Include the API base URL when making requests, for example:
```
${API_BASE_URL}/chat
```

## Support

For API support, refer to the main documentation or contact the development team.
