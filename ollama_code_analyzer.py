"""
Interactive Code Helper - Ollama-powered Code Analysis Module

This module provides code analysis capabilities using Ollama for:
- Code explanation and documentation
- Improvement suggestions
- Bug detection and fixes
- Educational guidance for beginners
"""

import asyncio
import json
import logging
import subprocess
import tempfile
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Dict, List, Optional, Union

import requests

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AnalysisType(Enum):
    """Types of code analysis available."""
    EXPLANATION = "explanation"
    IMPROVEMENT = "improvement"
    BUG_DETECTION = "bug_detection"
    LEARNING = "learning"


@dataclass
class CodeAnalysisRequest:
    """Request structure for code analysis."""
    code: str
    language: str
    analysis_type: AnalysisType
    user_level: str = "beginner"  # beginner, intermediate, advanced
    specific_question: Optional[str] = None


@dataclass
class CodeAnalysisResponse:
    """Response structure for code analysis."""
    analysis: str
    suggestions: List[str]
    examples: List[str]
    execution_result: Optional[str] = None
    error: Optional[str] = None


class OllamaCodeAnalyzer:
    """Main code analysis engine using Ollama."""

    def __init__(self, model_name: str = "phi3:mini", ollama_url: str = "http://localhost:11434"):
        """
        Initialize the Ollama code analyzer.

        Args:
            model_name: Name of the Ollama model to use
            ollama_url: URL of the Ollama API server
        """
        self.model_name = model_name
        self.ollama_url = ollama_url
        self.api_url = f"{ollama_url}/api"

        # Test connection
        self._test_connection()

    def _test_connection(self):
        """Test connection to Ollama server."""
        try:
            response = requests.get(f"{self.ollama_url}/api/tags", timeout=5)
            if response.status_code == 200:
                models = response.json().get("models", [])
                model_names = [model["name"] for model in models]
                if self.model_name not in model_names:
                    logger.warning(f"Model {self.model_name} not found. Available models: {model_names}")
                else:
                    logger.info(f"Connected to Ollama. Using model: {self.model_name}")
            else:
                raise Exception(f"Ollama server returned status {response.status_code}")
        except Exception as e:
            logger.error(f"Failed to connect to Ollama: {e}")
            raise

    def _create_system_prompt(self, analysis_type: AnalysisType, user_level: str) -> str:
        """Create a system prompt tailored for the specific analysis type."""

        base_instructions = {
            AnalysisType.EXPLANATION: f"""You are an expert programming tutor helping {user_level} programmers understand code.
Your goal is to explain code clearly and thoroughly, breaking down complex concepts into digestible parts.

For each piece of code:
1. Provide a high-level overview of what the code does
2. Explain each significant line or block of code
3. Highlight important programming concepts being used
4. Use simple, clear language appropriate for {user_level} level
5. Provide examples when helpful

Format your response with clear sections and bullet points for suggestions.""",

            AnalysisType.IMPROVEMENT: f"""You are a code review expert helping {user_level} programmers improve their code.
Focus on practical, actionable suggestions that will make the code better.

For each piece of code:
1. Identify areas for improvement (performance, readability, best practices)
2. Suggest specific changes with explanations
3. Provide improved code examples
4. Explain why the improvements are beneficial
5. Consider {user_level} level - suggest improvements they can understand and implement

Format your response with clear sections and bullet points for suggestions.""",

            AnalysisType.BUG_DETECTION: f"""You are a debugging expert helping {user_level} programmers find and fix issues in their code.
Focus on identifying potential problems and providing clear solutions.

For each piece of code:
1. Scan for syntax errors, logic errors, and potential runtime issues
2. Identify edge cases that might cause problems
3. Suggest specific fixes with explanations
4. Provide corrected code examples
5. Explain how to prevent similar issues in the future

Format your response with clear sections and bullet points for suggestions.""",

            AnalysisType.LEARNING: f"""You are an interactive programming teacher helping {user_level} programmers learn through code examples.
Make learning engaging and progressive.

For each piece of code:
1. Explain the educational value and concepts demonstrated
2. Break down the learning objectives
3. Provide related exercises or variations to try
4. Suggest next steps for learning
5. Connect concepts to broader programming principles

Format your response with clear sections and bullet points for suggestions."""
        }

        return base_instructions[analysis_type]

    def _create_user_message(self, request: CodeAnalysisRequest) -> str:
        """Create a user message for the analysis request."""

        message_parts = [
            f"Please analyze this {request.language} code:",
            f"```{request.language}",
            request.code,
            "```",
            "",
            f"Analysis type: {request.analysis_type.value}",
            f"User level: {request.user_level}"
        ]

        if request.specific_question:
            message_parts.extend([
                "",
                f"Specific question: {request.specific_question}"
            ])

        return "\n".join(message_parts)

    async def _call_ollama_api(self, prompt: str, system_prompt: str) -> str:
        """Call Ollama API to generate response."""
        try:
            payload = {
                "model": self.model_name,
                "prompt": prompt,
                "system": system_prompt,
                "stream": False,
                "options": {
                    "temperature": 0.7,
                    "top_p": 0.9,
                    "num_predict": 400,  # Shorter responses for much faster generation
                    "num_ctx": 1024,    # Smaller context window for faster processing
                    "num_thread": 4     # Use multiple threads on Intel Mac
                }
            }

            # Shorter timeout for faster feedback
            response = requests.post(
                f"{self.api_url}/generate",
                json=payload,
                timeout=60  # 1 minute timeout - faster feedback
            )

            if response.status_code == 200:
                result = response.json()
                return result.get("response", "")
            else:
                raise Exception(f"Ollama API returned status {response.status_code}: {response.text}")

        except requests.exceptions.Timeout:
            logger.error("Ollama API request timed out")
            raise Exception("Analysis timed out. Try with shorter code or simpler analysis.")
        except Exception as e:
            logger.error(f"Ollama API call failed: {e}")
            raise

    def _parse_response(self, response_text: str, request: CodeAnalysisRequest) -> CodeAnalysisResponse:
        """Parse the model response into structured format."""
        try:
            lines = response_text.strip().split('\n')

            analysis = response_text  # Full response as analysis
            suggestions = []
            examples = []

            # Extract suggestions (lines starting with specific patterns)
            for line in lines:
                line = line.strip()
                if line.startswith('- ') or line.startswith('* ') or line.startswith('• '):
                    suggestions.append(line[2:])
                elif line.startswith('1. ') or line.startswith('2. ') or line.startswith('3. '):
                    suggestions.append(line[3:])

            # Extract code examples
            in_code_block = False
            current_example = []

            for line in lines:
                if line.strip().startswith('```'):
                    if in_code_block:
                        # End of code block
                        if current_example:
                            examples.append('\n'.join(current_example))
                            current_example = []
                        in_code_block = False
                    else:
                        # Start of code block
                        in_code_block = True
                elif in_code_block:
                    current_example.append(line)

            return CodeAnalysisResponse(
                analysis=analysis,
                suggestions=suggestions[:5],  # Limit to 5 suggestions
                examples=examples[:3]  # Limit to 3 examples
            )

        except Exception as e:
            logger.error(f"Response parsing failed: {e}")
            return CodeAnalysisResponse(
                analysis=response_text,
                suggestions=[],
                examples=[],
                error=f"Parsing error: {str(e)}"
            )

    async def analyze_code(self, request: CodeAnalysisRequest) -> CodeAnalysisResponse:
        """
        Analyze code based on the request parameters.

        Args:
            request: CodeAnalysisRequest containing code and analysis parameters

        Returns:
            CodeAnalysisResponse with analysis results
        """
        try:
            # Create system prompt
            system_prompt = self._create_system_prompt(request.analysis_type, request.user_level)

            # Create user message
            user_message = self._create_user_message(request)

            # Generate response using Ollama
            response_text = await self._call_ollama_api(user_message, system_prompt)

            # Parse response into structured format
            analysis_response = self._parse_response(response_text, request)

            # Execute code if it's Python and execution is requested
            if (request.language.lower() == "python" and
                request.analysis_type in [AnalysisType.IMPROVEMENT, AnalysisType.BUG_DETECTION]):
                try:
                    execution_result = await self._execute_python_code(request.code)
                    analysis_response.execution_result = execution_result
                except Exception as e:
                    analysis_response.execution_result = f"Execution error: {str(e)}"

            return analysis_response

        except Exception as e:
            logger.error(f"Analysis failed: {e}")
            return CodeAnalysisResponse(
                analysis=f"Analysis failed: {str(e)}",
                suggestions=[],
                examples=[],
                error=str(e)
            )

    async def _execute_python_code(self, code: str) -> str:
        """Execute Python code safely in a temporary file."""
        try:
            with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
                f.write(code)
                temp_file = f.name

            # Execute the code
            result = subprocess.run(
                ['python3', temp_file],
                capture_output=True,
                text=True,
                timeout=10
            )

            # Clean up
            Path(temp_file).unlink()

            if result.returncode == 0:
                return result.stdout or "Code executed successfully (no output)"
            else:
                return f"Error: {result.stderr}"

        except subprocess.TimeoutExpired:
            return "Error: Code execution timed out"
        except Exception as e:
            return f"Execution error: {str(e)}"

    def get_supported_languages(self) -> List[str]:
        """Get list of supported programming languages."""
        return [
            "python", "javascript", "java", "cpp", "c", "csharp",
            "go", "rust", "php", "ruby", "swift", "kotlin", "typescript"
        ]

    def get_analysis_types(self) -> List[str]:
        """Get list of available analysis types."""
        return [analysis_type.value for analysis_type in AnalysisType]
