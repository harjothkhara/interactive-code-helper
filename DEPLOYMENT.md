# Deployment Guide

This guide covers both local deployment and Vercel deployment options for the Interactive Code Helper.

## Local Deployment (Recommended)

The Interactive Code Helper is now powered by **TinyLlama** via **Ollama** for fast, local AI inference.

### Prerequisites

- **Hardware**: Any modern computer (Intel or Apple Silicon)
- **Memory**: 8GB+ RAM (16GB recommended for larger models)
- **Storage**: ~2-4GB for models
- **OS**: macOS, Linux, or Windows
- **Software**: Python 3.8+, Ollama

### Quick Setup

1. **Install Ollama**:

   ```bash
   # macOS (Homebrew)
   brew install ollama
   brew services start ollama

   # macOS/Linux (Direct)
   curl -fsSL https://ollama.ai/install.sh | sh

   # Windows: Download from https://ollama.ai/download
   ```

2. **Download TinyLlama**:

   ```bash
   ollama pull tinyllama
   ```

3. **Clone and setup the project**:

   ```bash
   git clone https://github.com/harjothkhara/interactive-code-helper.git
   cd interactive-code-helper
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   pip install requests  # needed by ollama_app.py, not listed in requirements.txt
   ```

4. **Start the application**:

   ```bash
   python ollama_app.py
   ```

5. **Open your browser** to `http://127.0.0.1:8001`

### Alternative Models

You can use different models based on your hardware:

```bash
# Lightweight options (good for 8GB RAM)
ollama pull tinyllama          # 637MB - Very fast
ollama pull phi3:mini          # 2.2GB - More capable
ollama pull deepseek-coder:1b  # 1GB - Code-focused

# More powerful options (16GB+ RAM recommended)
ollama pull codellama:7b       # 4GB - Excellent for code
ollama pull llama3:8b          # 4.7GB - General purpose
ollama pull deepseek-coder:6.7b # 3.8GB - Advanced coding
```

To use a different model:

```bash
python ollama_app.py --model codellama:7b
```

2. **Download the model**:

   ```bash
   hf download openai/gpt-oss-20b --include "metal/*" --local-dir ../gpt-oss-20b/metal/
   ```

3. **Run the application**:
   ```bash
   python app.py --model-path ../gpt-oss-20b/metal/model.bin
   ```

### Configuration Options

The application supports several command-line options:

```bash
python ollama_app.py --help
```

Common options:

- `--model`: Ollama model to use (default: `tinyllama`)
- `--host`: Host to bind to (default: `127.0.0.1`)
- `--port`: Port to bind to (default: `8001`)
- `--ollama-url`: Ollama server URL (default: `http://localhost:11434`)

### Health Check

Visit `http://127.0.0.1:8001/health` to verify everything is working:

```json
{
  "status": "healthy",
  "analyzer_ready": true,
  "model_name": "tinyllama:latest",
  "mode": "ollama"
}
```

### Troubleshooting

**Ollama not found:**

```bash
# Check if Ollama is running
ollama list

# Start Ollama service (macOS)
brew services start ollama

# Or run manually
ollama serve
```

**Model not available:**

```bash
# List downloaded models
ollama list

# Pull the default model
ollama pull tinyllama
```

## Vercel Deployment (Demo Only)

⚠️ **Important**: Vercel deployment provides only a demo version since Ollama cannot run in serverless environments.

### What the Vercel deployment includes:

- **Interactive demo interface** with sample responses
- **Setup instructions** for local deployment
- **Health check endpoint** with Ollama setup info
- **GitHub repository links**

### Deploy to Vercel

1. **Install Vercel CLI**:

   ```bash
   npm install -g vercel
   ```

2. **Deploy from the repository root**:

   ```bash
   vercel
   ```

3. **Follow the prompts** to configure your deployment

### Vercel Configuration

The `vercel.json` file configures:

- **Serverless functions** for demo API endpoints
- **Static file serving** for assets
- **Routing** for different paths
- **Python runtime** for demo responses

### Limitations of Vercel Deployment

- **No real AI analysis**: Cannot run Ollama/TinyLlama
- **Demo responses only**: Shows simulated analysis results
- **No model inference**: All responses are pre-generated
- **Setup instructions**: Guides users to local deployment

### Demo Features

The Vercel demo includes:

- **Interactive interface** matching the local version
- **Sample code analysis** with realistic responses
- **Multiple analysis types** (explanation, improvement, bug detection, learning)
- **Setup guide** with Ollama installation instructions
