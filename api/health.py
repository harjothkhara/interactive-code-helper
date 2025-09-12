"""
Vercel serverless function for health check.
"""

from http.server import BaseHTTPRequestHandler
import json

class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        response = {
            "status": "healthy",
            "message": "Demo version running on Vercel",
            "analyzer_ready": False,
            "model_loaded": False,
            "mode": "demo",
            "note": "Full functionality requires local deployment with Ollama and TinyLlama",
            "setup_instructions": {
                "install_ollama": "curl -fsSL https://ollama.ai/install.sh | sh",
                "pull_model": "ollama pull tinyllama",
                "run_locally": "python ollama_app.py",
                "local_url": "http://127.0.0.1:8001"
            }
        }

        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(response, indent=2).encode())
        return
