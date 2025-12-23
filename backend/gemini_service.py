from google import genai
import os
from typing import Dict, Any


class GeminiCodeReviewer:
    """
    Service class for AI-powered code review using Google Gemini 2.5 Flash.
    
    Uses the NEW official google-genai SDK.
    API key is automatically loaded from GEMINI_API_KEY environment variable.
    """
    
    def __init__(self):
        """
        Initialize Gemini API client.
        
        The Client() automatically reads GEMINI_API_KEY from environment variables.
        """
        self.client = genai.Client()
        self.model_name = 'gemini-2.5-flash'
        
    def review_code(self, code: str, filename: str, language: str = "auto") -> Dict[str, Any]:
        """
        Perform comprehensive code review using Gemini 2.5 Flash.
        
        Args:
            code: Source code content to review
            filename: Name of the file being reviewed
            language: Programming language (auto-detected if not specified)
            
        Returns:
            Dictionary containing structured review results
        """
        
        # Craft a professional prompt for code review
        prompt = self._create_review_prompt(code, filename, language)
        
        try:
            # Generate review using Gemini with the NEW SDK
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt
            )
            
            # Parse and structure the response
            review_result = self._parse_review_response(response.text, filename)
            
            return {
                "success": True,
                "filename": filename,
                "language": language,
                "review": review_result
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "filename": filename
            }
    
    def _create_review_prompt(self, code: str, filename: str, language: str) -> str:
        """
        Create a structured prompt for Gemini to perform code review.
        
        This prompt engineering is crucial for getting high-quality,
        consistent review results.
        """
        
        prompt = f"""You are an expert software engineer conducting a thorough code review.

**File**: {filename}
**Language**: {language}

**CODE TO REVIEW**:
```
{code}
```

**YOUR TASK**:
Provide a comprehensive, professional code review with the following structure:

1. **OVERALL ASSESSMENT** (1-2 sentences)
   - Brief summary of code quality

2. **READABILITY** (Score: 1-10)
   - Variable/function naming clarity
   - Code organization
   - Comments and documentation
   - Specific improvements needed

3. **MODULARITY & DESIGN** (Score: 1-10)
   - Function/class structure
   - Separation of concerns
   - Code reusability
   - Design patterns used (if any)

4. **BEST PRACTICES** (Score: 1-10)
   - Language-specific conventions
   - Error handling
   - Security considerations
   - Performance considerations

5. **POTENTIAL BUGS & ISSUES**
   - List any bugs, edge cases, or logical errors
   - Rate severity: CRITICAL, HIGH, MEDIUM, LOW

6. **POSITIVE ASPECTS**
   - What's done well
   - Good practices to acknowledge

7. **RECOMMENDATIONS**
   - Top 3-5 actionable improvements
   - Priority order

**FORMAT**: Use clear markdown with headers, bullet points, and code snippets where helpful.
**TONE**: Professional, constructive, educational.
"""
        
        return prompt
    
    def _parse_review_response(self, response_text: str, filename: str) -> Dict[str, Any]:
        """
        Parse Gemini's text response into structured data.
        
        Args:
            response_text: Raw text response from Gemini
            filename: Original filename for context
            
        Returns:
            Structured dictionary with review components
        """
        
        # Basic parsing - in production, you might use more sophisticated NLP
        return {
            "raw_review": response_text,
            "filename": filename,
            "sections": self._extract_sections(response_text)
        }
    
    def _extract_sections(self, text: str) -> Dict[str, str]:
        """
        Extract different sections from the review text.
        
        This helps the frontend display information in organized cards.
        """
        sections = {}
        
        # Simple section extraction based on markdown headers
        current_section = "introduction"
        current_content = []
        
        for line in text.split('\n'):
            if line.startswith('**') and line.endswith('**'):
                # Save previous section
                if current_content:
                    sections[current_section] = '\n'.join(current_content).strip()
                
                # Start new section
                current_section = line.strip('*').strip().lower().replace(' ', '_')
                current_content = []
            else:
                current_content.append(line)
        
        # Save last section
        if current_content:
            sections[current_section] = '\n'.join(current_content).strip()
        
        return sections