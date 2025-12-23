from google import genai
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

print("=" * 60)
print("Testing NEW Google GenAI SDK (google-genai)")
print("=" * 60)
print(f"\nAPI Key: {api_key[:10]}..." if api_key else "\nAPI Key: NOT FOUND")
print(f"Length: {len(api_key) if api_key else 0}")

try:
    # Initialize client (automatically uses GEMINI_API_KEY env var)
    client = genai.Client()
    
    # Test with a simple request
    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents="Say hello in one word"
    )
    
    print(f"\n✅ SUCCESS!")
    print(f"Response: {response.text}")
    print("\n🎉 Your API key is working correctly with the NEW SDK!")
    
except Exception as e:
    print(f"\n❌ ERROR: {str(e)}")
    print("\nTroubleshooting:")
    print("1. Check your API key in backend/.env")
    print("2. Make sure GEMINI_API_KEY is set correctly")
    print("3. Verify you've installed: pip install google-genai")

print("\n" + "=" * 60)