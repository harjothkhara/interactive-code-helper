# Interactive Code Helper

An AI-powered code learning assistant that helps beginners learn programming through code explanation, improvement suggestions, and interactive guidance. Now powered by **TinyLlama** via **Ollama** for fast, local AI inference.

![Interactive Code Helper](images/interactive_code_helper.png)

## 🌐 Try the Demo

**[🚀 Live Demo on Vercel](https://interactive-code-helper-demo-l50r8g1z3-harjoth-kharas-projects.vercel.app/)**

Experience the Interactive Code Helper interface with demo responses. For full AI-powered analysis with TinyLlama, follow the setup instructions below to run locally.

## ✨ Features

- **🔍 Code Explanation**: Get detailed, line-by-line explanations of your code
- **💡 Improvement Suggestions**: Receive specific recommendations for better coding practices
- **🐛 Bug Detection**: Identify potential issues and get suggested fixes
- **🌐 Multi-language Support**: Works with Python, JavaScript, Java, C++, and more
- **📚 Interactive Learning**: Beginner-friendly explanations with examples
- **⚡ Fast Local AI**: Powered by TinyLlama running locally via Ollama
- **🔒 Privacy First**: All processing happens on your machine

## 🤖 What is Ollama?

[Ollama](https://ollama.ai) is a lightweight, easy-to-use tool that lets you run AI models locally on your computer. Think of it as "Docker for AI models" - it handles all the complex setup and lets you download, run, and manage different AI models with simple commands.

**Benefits:**

- ✅ **Local & Private**: No data sent to external servers
- ✅ **Easy Model Management**: Download, switch, and remove models easily
- ✅ **Cross-Platform**: Works on Mac, Linux, and Windows
- ✅ **Memory Efficient**: Optimized for consumer hardware

## 💻 Hardware Requirements

- **macOS, Linux, or Windows**
- **Memory**: 8GB RAM minimum (16GB recommended)
- **Storage**: ~1-4GB per AI model
- **CPU**: Any modern processor (Intel or Apple Silicon)

## 🚀 Quick Start

### 1. Install Ollama

**macOS (Homebrew):**

```bash
brew install ollama
brew services start ollama
```

**macOS/Linux (Direct):**

```bash
curl -fsSL https://ollama.ai/install.sh | sh
```

**Windows:**
Download from [ollama.ai](https://ollama.ai/download)

### 2. Download an AI Model

Start with TinyLlama (lightweight, fast):

```bash
ollama pull tinyllama
```

**Other Popular Models:**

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

### 3. Install Python Dependencies

```bash
# Clone the repository
git clone <repository-url>
cd interactive-code-helper

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
pip install requests  # needed by ollama_app.py, not listed in requirements.txt
```

### 4. Run the Application

```bash
# Start the server (uses tinyllama by default)
python ollama_app.py

# Or specify a different model
python ollama_app.py --model codellama:7b
```

### 5. Open in Browser

Navigate to `http://127.0.0.1:8001` to start using the Interactive Code Helper.

## 📊 Health Check

Visit `http://127.0.0.1:8001/health` to verify everything is working. You should see:

```json
{
  "status": "healthy",
  "analyzer_ready": true,
  "model_name": "tinyllama:latest",
  "mode": "ollama"
}
```

## 🎯 How to Use

1. **Select Programming Language**: Choose from Python, JavaScript, Java, C++, and more
2. **Choose Analysis Type**:
   - **Explanation**: Get detailed code explanations
   - **Improvement**: Receive optimization suggestions
   - **Bug Detection**: Find and fix potential issues
3. **Set Your Level**: Beginner, Intermediate, or Advanced
4. **Paste Your Code**: Add your code in the text area
5. **Get AI Analysis**: Click analyze for instant feedback

## 🔧 Troubleshooting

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

**Port already in use:**

```bash
# Use a different port
python ollama_app.py --port 8002
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [Ollama](https://ollama.ai) for making local AI accessible
- [TinyLlama](https://github.com/jzhang38/TinyLlama) for the efficient language model
- [FastAPI](https://fastapi.tiangolo.com/) for the web framework
