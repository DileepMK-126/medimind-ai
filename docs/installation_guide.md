# MediMind AI - Installation Guide

## System Requirements

### Hardware Requirements

**Minimum:**
- CPU: 4 cores
- RAM: 16 GB
- GPU: NVIDIA GPU with 8 GB VRAM (CUDA 11.8+)
- Storage: 50 GB SSD

**Recommended:**
- CPU: 8+ cores
- RAM: 32 GB
- GPU: NVIDIA H200 with 80 GB VRAM
- Storage: 100 GB NVMe SSD

### Software Requirements

- **Operating System**: Ubuntu 20.04+ / Windows 10+ / macOS 12+
- **Python**: 3.10 or higher
- **Node.js**: 18 or higher
- **CUDA**: 11.8 or higher (for GPU support)
- **Git**: Latest version

## Installation Methods

### Method 1: Local Installation

#### Step 1: Clone the Repository

```bash
git clone https://github.com/yourusername/medimind-ai.git
cd medimind-ai
```

#### Step 2: Backend Setup

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Linux/Mac:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

#### Step 3: Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Build the application
npm run build

# Or run in development mode
npm run dev
```

#### Step 4: Create Directories

```bash
cd ..
mkdir -p data vector_db models
```

#### Step 5: Configure Environment

Create a `.env` file in the project root:

```bash
# Backend
API_HOST=0.0.0.0
API_PORT=8000

# GPU
CUDA_VISIBLE_DEVICES=0

# Paths
DATA_DIR=./data
VECTOR_DB_DIR=./vector_db
MODELS_DIR=./models

# Hugging Face
# You can use HF_TOKEN, HUGGINGFACEHUB_API_TOKEN, or HUGGINGFACE_API_TOKEN
# HUGGINGFACE_API_TOKEN=your_hugging_face_token_here
```

#### Step 6: Start the Backend

```bash
cd backend
python app.py
```

The backend will start on `http://localhost:8000`

#### Step 7: Start the Frontend

```bash
cd frontend
npm start
```

The frontend will start on `http://localhost:3000`

> Note: The frontend uses `NEXT_PUBLIC_API_URL` to locate the backend. For local development, this should be `http://localhost:8000`.

### GPU-Specific Setup

#### Step 1: Install CUDA Toolkit

Download and install CUDA from NVIDIA:
- [CUDA Toolkit Downloads](https://developer.nvidia.com/cuda-downloads)

#### Step 2: Install cuDNN

Download and install cuDNN from NVIDIA:
- [cuDNN Downloads](https://developer.nvidia.com/cudnn)

#### Step 3: Verify GPU Installation

```bash
nvidia-smi
```

You should see GPU information displayed.

#### Step 4: Install PyTorch with CUDA Support

```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

#### Step 5: Verify PyTorch GPU Support

```python
import torch
print(f"CUDA Available: {torch.cuda.is_available()}")
print(f"CUDA Version: {torch.version.cuda}")
print(f"GPU Name: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'N/A'}")
```

## Post-Installation Steps

### Step 1: Download Base Model

```bash
cd backend

# The model will be downloaded automatically on first use
# Or download manually using Hugging Face CLI
huggingface-cli download meta-llama/Meta-Llama-3-8B-Instruct
```

### Step 2: Create Medical Knowledge Base

```bash
cd backend

# Create sample medical knowledge base
python ingest.py --action knowledge-base
```

### Step 3: (Optional) Fine-Tune Model

```bash
cd backend

# Fine-tune with QLoRA
python train.py --model meta-llama/Meta-Llama-3-8B-Instruct --data ./data/medical_dataset.jsonl --epochs 3
```

### Step 4: Verify Installation

```bash
# Test backend
curl http://localhost:8000/health

# Test frontend
# Open browser and navigate to http://localhost:3000
```

## Troubleshooting

### Common Issues

#### Issue: "CUDA out of memory"

**Solution:**
- Reduce batch size in settings
- Enable gradient checkpointing
- Use 4-bit quantization
- Clear GPU cache: `torch.cuda.empty_cache()`

#### Issue: "Module not found" errors

**Solution:**
- Ensure virtual environment is activated
- Reinstall dependencies: `pip install -r requirements.txt`
- Check Python version compatibility

#### Issue: Frontend not connecting to backend

**Solution:**
- Check if backend is running on port 8000
- Verify CORS configuration
- Check firewall settings
- Ensure API URL is correct in frontend

#### Issue: Slow inference

**Solution:**
- Enable mixed precision (BF16/FP16)
- Use quantized model
- Increase batch size
- Optimize chunk size in RAG

### Getting Help

If you encounter issues:

1. Check the [User Guide](user_guide.md)
2. Review the [Technical Report](technical_report.md)
3. Check the [API Documentation](api_documentation.md)
4. Verify system requirements
5. Check GPU drivers and CUDA version
6. Review logs for error messages

## Verification

### Verify Backend

```bash
# Health check
curl http://localhost:8000/health

# System status
curl http://localhost:8000/status
```

Expected response:
```json
{
  "status": "healthy",
  "gpu_available": true,
  "rag_loaded": true,
  "model_loaded": true
}
```

### Verify Frontend

Open browser and navigate to `http://localhost:3000`

You should see the MediMind AI landing page.

### Verify GPU

```bash
nvidia-smi
```

You should see GPU utilization when the system is processing requests.

## Uninstallation

### Local Installation

```bash
# Deactivate virtual environment
deactivate

# Remove virtual environment
rm -rf venv

# Remove node_modules
cd frontend
rm -rf node_modules

# Remove data directories
cd ..
rm -rf data vector_db models
```

## Updates

### Updating the Backend

```bash
cd backend
git pull origin main
pip install -r requirements.txt --upgrade
```

### Updating the Frontend

```bash
cd frontend
git pull origin main
npm install
npm run build
```

## Security Considerations

1. **API Keys**: Never commit API keys to version control
2. **Environment Variables**: Use `.env` files for sensitive data
3. **Firewall**: Configure firewall rules appropriately
4. **HTTPS**: Use HTTPS in production
5. **Authentication**: Implement authentication in production
6. **Rate Limiting**: Configure rate limiting to prevent abuse

## Performance Optimization

### Backend Optimization

- Use 4-bit quantization
- Enable mixed precision
- Optimize batch size
- Use gradient checkpointing
- Enable CUDA graphs (if supported)

### Frontend Optimization

- Enable production build
- Use CDN for static assets
- Implement caching
- Optimize images
- Use code splitting

## Next Steps

After installation:

1. Read the [User Guide](user_guide.md)
2. Explore the [Dashboard](http://localhost:3000/dashboard)
3. Try the [Medical Chat](http://localhost:3000/chat)
4. Upload a [PDF](http://localhost:3000/pdf-analyzer)
5. Check the [Settings](http://localhost:3000/settings)

## Support

For additional support:

- Check the [README](../README.md)
- Review the [Architecture Documentation](architecture.md)
- Contact the development team

---

**Last Updated**: June 2024
**Version**: 1.0.0
