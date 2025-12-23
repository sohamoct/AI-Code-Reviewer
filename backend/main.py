from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional
import os
from dotenv import load_dotenv
from gemini_service import GeminiCodeReviewer
import mimetypes
import io

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="AI Code Review Assistant",
    description="Intelligent code review powered by Google Gemini 2.5 Flash",
    version="1.0.0"
)

# Configure CORS - CRITICAL for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        os.getenv("FRONTEND_URL", "http://localhost:3000"),
        "http://localhost:3000",  # Fallback for development
    ],
    allow_credentials=True,
    allow_methods=["*"],  # Allow all HTTP methods
    allow_headers=["*"],  # Allow all headers
)

# Initialize Gemini service
# The new SDK automatically reads GEMINI_API_KEY from environment
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY not found in environment variables!")

gemini_reviewer = GeminiCodeReviewer()
print(f"✅ Using Gemini Model: gemini-2.5-flash (NEW SDK: google-genai)")


# Pydantic models for request/response validation
class HealthResponse(BaseModel):
    status: str
    message: str
    gemini_configured: bool


class ReviewResponse(BaseModel):
    success: bool
    filename: str
    language: str
    review: dict
    error: Optional[str] = None


class CodeTextRequest(BaseModel):
    code: str
    language: str
    filename: Optional[str] = "pasted_code"


class CodeTextResponse(BaseModel):
    success: bool
    filename: str
    language: str
    review: dict
    error: Optional[str] = None


# Supported file extensions and their languages
SUPPORTED_EXTENSIONS = {
    '.py': 'Python',
    '.js': 'JavaScript',
    '.jsx': 'JavaScript React',
    '.ts': 'TypeScript',
    '.tsx': 'TypeScript React',
    '.java': 'Java',
    '.cpp': 'C++',
    '.c': 'C',
    '.cs': 'C#',
    '.go': 'Go',
    '.rs': 'Rust',
    '.php': 'PHP',
    '.rb': 'Ruby',
    '.swift': 'Swift',
    '.kt': 'Kotlin',
    '.html': 'HTML',
    '.css': 'CSS',
    '.sql': 'SQL',
    '.sh': 'Shell',
}


@app.get("/", response_model=HealthResponse)
async def root():
    """
    Health check endpoint.
    
    Returns API status and confirms Gemini configuration.
    """
    return {
        "status": "online",
        "message": "AI Code Review Assistant API is running",
        "gemini_configured": GEMINI_API_KEY is not None
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Detailed health check endpoint.
    
    Useful for monitoring and deployment verification.
    """
    return {
        "status": "healthy",
        "message": "All systems operational",
        "gemini_configured": GEMINI_API_KEY is not None
    }


@app.post("/api/review", response_model=ReviewResponse)
async def review_code(file: UploadFile = File(...)):
    """
    Main endpoint for code review.
    
    Accepts a source code file and returns AI-generated review.
    
    Args:
        file: Uploaded source code file
        
    Returns:
        JSON response with structured code review
        
    Raises:
        HTTPException: If file is invalid or review fails
    """
    
    # Validate file upload
    if not file:
        raise HTTPException(status_code=400, detail="No file uploaded")
    
    # Extract file extension
    filename = file.filename
    file_ext = os.path.splitext(filename)[1].lower()
    
    # Check if file type is supported
    if file_ext not in SUPPORTED_EXTENSIONS:
        supported_list = ", ".join(SUPPORTED_EXTENSIONS.keys())
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type: {file_ext}. Supported: {supported_list}"
        )
    
    # Determine programming language
    language = SUPPORTED_EXTENSIONS[file_ext]
    
    try:
        # Read file content
        content = await file.read()
        code_text = content.decode('utf-8')
        
        # Validate file is not empty
        if not code_text.strip():
            raise HTTPException(status_code=400, detail="File is empty")
        
        # Validate file size (max 100KB for reasonable processing)
        if len(code_text) > 100000:
            raise HTTPException(
                status_code=400,
                detail="File too large. Maximum size: 100KB"
            )
        
        # Perform AI code review
        review_result = gemini_reviewer.review_code(
            code=code_text,
            filename=filename,
            language=language
        )
        
        # Return structured response
        if review_result["success"]:
            return JSONResponse(
                status_code=200,
                content=review_result
            )
        else:
            raise HTTPException(
                status_code=500,
                detail=f"Review failed: {review_result.get('error', 'Unknown error')}"
            )
    
    except UnicodeDecodeError:
        raise HTTPException(
            status_code=400,
            detail="File encoding error. Please ensure file is UTF-8 encoded text."
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


@app.get("/api/supported-languages")
async def get_supported_languages():
    """
    Returns list of supported programming languages.
    
    Useful for frontend validation and user information.
    """
    return {
        "supported_extensions": list(SUPPORTED_EXTENSIONS.keys()),
        "languages": list(set(SUPPORTED_EXTENSIONS.values())),
        "total_count": len(SUPPORTED_EXTENSIONS)
    }


@app.post("/api/review-text", response_model=CodeTextResponse)
async def review_code_text(request: CodeTextRequest):
    """
    Review code from direct text input (NEW ENDPOINT).
    
    This endpoint accepts code as a text string instead of a file upload.
    Perfect for paste functionality and quick code snippets.
    
    Args:
        request: CodeTextRequest containing code, language, and optional filename
        
    Returns:
        JSON response with structured code review
        
    Raises:
        HTTPException: If code is invalid or review fails
    """
    
    # Validate code input
    if not request.code or not request.code.strip():
        raise HTTPException(status_code=400, detail="Code cannot be empty. Please paste some code to review.")
    
    # Validate code length (max 100KB)
    if len(request.code) > 100000:
        raise HTTPException(
            status_code=400,
            detail="Code too large. Maximum size: 100KB (approximately 100,000 characters)"
        )
    
    # Get language extension - ensure it starts with a dot
    language_ext = request.language
    if not language_ext.startswith('.'):
        language_ext = f'.{language_ext}'
    
    # Check if language is supported
    if language_ext not in SUPPORTED_EXTENSIONS:
        supported_list = ", ".join(SUPPORTED_EXTENSIONS.keys())
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported language: {language_ext}. Supported: {supported_list}"
        )
    
    # Determine programming language
    language = SUPPORTED_EXTENSIONS[language_ext]
    
    # Create filename
    filename = f"{request.filename}{language_ext}"
    
    try:
        # Perform AI code review
        review_result = gemini_reviewer.review_code(
            code=request.code.strip(),
            filename=filename,
            language=language
        )
        
        # Return structured response
        if review_result["success"]:
            return JSONResponse(
                status_code=200,
                content=review_result
            )
        else:
            error_detail = review_result.get('error', 'Unknown error occurred during code review')
            raise HTTPException(
                status_code=500,
                detail=f"Review failed: {error_detail}"
            )
    
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        # Catch any other unexpected errors
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


# Run server when executed directly
if __name__ == "__main__":
    import uvicorn
    
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", 8000))
    
    print(f"🚀 Starting AI Code Review Assistant API")
    print(f"📍 Server: http://{host}:{port}")
    print(f"📚 Docs: http://{host}:{port}/docs")
    print(f"🔑 Gemini API Configured: {GEMINI_API_KEY is not None}")
    
    uvicorn.run(app, host=host, port=port)