"""
Interactive Code Helper - FastAPI Web Application with Ollama

A web-based interface for the Interactive Code Helper using Ollama models.
"""

import argparse
import asyncio
import logging
import os
from pathlib import Path
from typing import Dict, List

import uvicorn
from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from ollama_code_analyzer import OllamaCodeAnalyzer, CodeAnalysisRequest, AnalysisType

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Interactive Code Helper - Ollama",
    description="AI-powered code learning assistant using Ollama",
    version="1.0.0"
)

# Global analyzer instance
analyzer: OllamaCodeAnalyzer = None

# Setup templates and static files
templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.on_event("startup")
async def startup_event():
    """Initialize the code analyzer on startup."""
    global analyzer

    # Get model name from environment or command line
    model_name = os.getenv("OLLAMA_MODEL", "tinyllama:latest")
    ollama_url = os.getenv("OLLAMA_URL", "http://localhost:11434")

    try:
        analyzer = OllamaCodeAnalyzer(model_name=model_name, ollama_url=ollama_url)
        logger.info(f"Ollama code analyzer initialized with model: {model_name}")
    except Exception as e:
        logger.error(f"Failed to initialize analyzer: {e}")
        raise


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Serve the main page."""
    return templates.TemplateResponse("index.html", {
        "request": request,
        "supported_languages": analyzer.get_supported_languages() if analyzer else [],
        "analysis_types": analyzer.get_analysis_types() if analyzer else [],
        "ollama_mode": True
    })


@app.post("/analyze")
async def analyze_code(
    request: Request,
    code: str = Form(...),
    language: str = Form(...),
    analysis_type: str = Form(...),
    user_level: str = Form(default="beginner"),
    specific_question: str = Form(default="")
):
    """Analyze code and return results."""
    try:
        if not analyzer:
            raise HTTPException(status_code=500, detail="Analyzer not initialized")

        # Validate inputs
        if not code.strip():
            raise HTTPException(status_code=400, detail="Code cannot be empty")

        if language not in analyzer.get_supported_languages():
            raise HTTPException(status_code=400, detail=f"Unsupported language: {language}")

        if analysis_type not in analyzer.get_analysis_types():
            raise HTTPException(status_code=400, detail=f"Invalid analysis type: {analysis_type}")

        # Create analysis request
        analysis_request = CodeAnalysisRequest(
            code=code,
            language=language,
            analysis_type=AnalysisType(analysis_type),
            user_level=user_level,
            specific_question=specific_question if specific_question.strip() else None
        )

        # Perform analysis
        logger.info(f"Analyzing {language} code with {analysis_type} analysis using Ollama")
        result = await analyzer.analyze_code(analysis_request)

        # Return JSON response for AJAX requests
        if request.headers.get("accept") == "application/json":
            return JSONResponse({
                "analysis": result.analysis,
                "suggestions": result.suggestions,
                "examples": result.examples,
                "execution_result": result.execution_result,
                "error": result.error
            })

        # Return HTML response for form submissions
        return templates.TemplateResponse("index.html", {
            "request": request,
            "result": result,
            "code": code,
            "language": language,
            "analysis_type": analysis_type,
            "user_level": user_level,
            "specific_question": specific_question,
            "supported_languages": analyzer.get_supported_languages(),
            "analysis_types": analyzer.get_analysis_types(),
            "ollama_mode": True
        })

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Analysis failed: {e}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "analyzer_ready": analyzer is not None,
        "model_name": analyzer.model_name if analyzer else None,
        "mode": "ollama"
    }


@app.get("/models")
async def list_models():
    """List available Ollama models."""
    try:
        import requests
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code == 200:
            models = response.json().get("models", [])
            return {"models": [model["name"] for model in models]}
        else:
            return {"models": [], "error": "Failed to fetch models"}
    except Exception as e:
        return {"models": [], "error": str(e)}


@app.post("/clear")
async def clear_session():
    """Clear the current session and return to clean state."""
    try:
        logger.info("Session cleared by user")
        return {"status": "success", "message": "Session cleared"}
    except Exception as e:
        logger.error(f"Failed to clear session: {e}")
        raise HTTPException(status_code=500, detail="Failed to clear session")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Interactive Code Helper with Ollama")
    parser.add_argument(
        "--model",
        type=str,
        default="tinyllama:latest",
        help="Ollama model to use (default: tinyllama:latest)"
    )
    parser.add_argument(
        "--ollama-url",
        type=str,
        default="http://localhost:11434",
        help="Ollama server URL (default: http://localhost:11434)"
    )
    parser.add_argument(
        "--host",
        type=str,
        default="127.0.0.1",
        help="Host to bind the server to"
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8001,
        help="Port to bind the server to (default: 8001)"
    )
    parser.add_argument(
        "--reload",
        action="store_true",
        help="Enable auto-reload for development"
    )

    args = parser.parse_args()

    # Set environment variables for startup event
    os.environ["OLLAMA_MODEL"] = args.model
    os.environ["OLLAMA_URL"] = args.ollama_url

    print("🚀 Starting Interactive Code Helper - Ollama Mode")
    print("=" * 50)
    print(f"🌐 Server: http://{args.host}:{args.port}")
    print(f"🤖 Model: {args.model}")
    print(f"🔗 Ollama URL: {args.ollama_url}")
    print("💡 This uses Ollama for real AI-powered code analysis")
    print("")

    # Run the server
    uvicorn.run(
        "ollama_app:app",
        host=args.host,
        port=args.port,
        reload=args.reload,
        log_level="info"
    )


if __name__ == "__main__":
    main()
