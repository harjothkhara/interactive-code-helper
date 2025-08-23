"""
Interactive Code Helper - Remote API Version

This version connects to a remote GPT-OSS API instead of running the model locally.
Perfect for testing real AI functionality without local storage requirements.
"""

import argparse
import asyncio
import logging
import os
import aiohttp
from typing import Dict, List

import uvicorn
from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Interactive Code Helper - Remote",
    description="AI-powered code learning assistant using remote GPT-OSS API",
    version="1.0.0-remote"
)

# Global configuration
REMOTE_API_URL = None
SUPPORTED_LANGUAGES = [
    "python", "javascript", "java", "cpp", "c", "csharp",
    "go", "rust", "php", "ruby", "swift", "kotlin", "typescript"
]
ANALYSIS_TYPES = ["explanation", "improvement", "bug_detection", "learning"]

# Setup templates and static files
templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")


async def call_remote_api(code: str, language: str, analysis_type: str, user_level: str, specific_question: str = None):
    """Call the remote GPT-OSS API for code analysis."""
    if not REMOTE_API_URL:
        raise HTTPException(status_code=500, detail="Remote API URL not configured")
    
    payload = {
        "code": code,
        "language": language,
        "analysis_type": analysis_type,
        "user_level": user_level,
        "specific_question": specific_question
    }
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(f"{REMOTE_API_URL}/analyze", json=payload) as response:
                if response.status == 200:
                    return await response.json()
                else:
                    error_text = await response.text()
                    raise HTTPException(status_code=response.status, detail=f"Remote API error: {error_text}")
    except aiohttp.ClientError as e:
        raise HTTPException(status_code=500, detail=f"Failed to connect to remote API: {str(e)}")


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Serve the main page."""
    return templates.TemplateResponse("index.html", {
        "request": request,
        "supported_languages": SUPPORTED_LANGUAGES,
        "analysis_types": ANALYSIS_TYPES,
        "remote_mode": True,
        "remote_url": REMOTE_API_URL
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
    """Analyze code using remote API."""
    try:
        # Validate inputs
        if not code.strip():
            raise HTTPException(status_code=400, detail="Code cannot be empty")

        if language not in SUPPORTED_LANGUAGES:
            raise HTTPException(status_code=400, detail=f"Unsupported language: {language}")

        if analysis_type not in ANALYSIS_TYPES:
            raise HTTPException(status_code=400, detail=f"Invalid analysis type: {analysis_type}")

        # Call remote API
        logger.info(f"Analyzing {language} code with {analysis_type} analysis via remote API")
        result = await call_remote_api(
            code=code,
            language=language,
            analysis_type=analysis_type,
            user_level=user_level,
            specific_question=specific_question if specific_question.strip() else None
        )

        # Return JSON response for AJAX requests
        if request.headers.get("accept") == "application/json":
            return JSONResponse(result)

        # Return HTML response for form submissions
        return templates.TemplateResponse("index.html", {
            "request": request,
            "result": result,
            "code": code,
            "language": language,
            "analysis_type": analysis_type,
            "user_level": user_level,
            "specific_question": specific_question,
            "supported_languages": SUPPORTED_LANGUAGES,
            "analysis_types": ANALYSIS_TYPES,
            "remote_mode": True,
            "remote_url": REMOTE_API_URL
        })

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Analysis failed: {e}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    remote_healthy = False
    if REMOTE_API_URL:
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{REMOTE_API_URL}/health", timeout=5) as response:
                    remote_healthy = response.status == 200
        except:
            remote_healthy = False
    
    return {
        "status": "healthy",
        "mode": "remote",
        "remote_api_url": REMOTE_API_URL,
        "remote_api_healthy": remote_healthy,
        "note": "Connecting to remote GPT-OSS API"
    }


def main():
    """Main entry point."""
    global REMOTE_API_URL
    
    parser = argparse.ArgumentParser(description="Interactive Code Helper - Remote API")
    parser.add_argument(
        "--remote-url",
        type=str,
        required=True,
        help="URL of the remote GPT-OSS API (e.g., https://abc123.ngrok.io)"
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
        default=8002,
        help="Port to bind the server to"
    )
    parser.add_argument(
        "--reload",
        action="store_true",
        help="Enable auto-reload for development"
    )

    args = parser.parse_args()
    
    # Set remote API URL
    REMOTE_API_URL = args.remote_url.rstrip('/')
    
    print(f"🌐 Starting Interactive Code Helper - Remote Mode")
    print(f"🔗 Remote API: {REMOTE_API_URL}")
    print(f"💻 Local server: http://{args.host}:{args.port}")
    print(f"🚀 This will use real AI from the cloud!")

    # Run the server
    uvicorn.run(
        "remote_app:app",
        host=args.host,
        port=args.port,
        reload=args.reload,
        log_level="info"
    )


if __name__ == "__main__":
    main()
