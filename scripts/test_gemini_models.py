"""Test which Gemini models are available with your API key"""
import os
from dotenv import load_dotenv

load_dotenv()

# List of models to test (Feb 2026)
MODELS_TO_TEST = [
    "gemini-2.0-flash",
    "gemini-2.5-flash-lite",
    "gemini-3-flash-preview",
    "gemini-1.5-flash",
    "gemini-1.5-pro",
    "gemini-pro",
]

def test_models():
    """Test which models work with your API key"""
    api_key = os.getenv("GOOGLE_API_KEY")

    if not api_key:
        print("❌ GOOGLE_API_KEY not found in .env")
        return

    try:
        import google.generativeai as genai
        genai.configure(api_key=api_key)

        print("🧪 Testing Gemini models...\n")

        working_models = []
        failed_models = []

        for model_name in MODELS_TO_TEST:
            try:
                print(f"Testing {model_name}...", end=" ")
                model = genai.GenerativeModel(model_name)

                # Try a simple generation
                response = model.generate_content("Say 'test' in one word")

                print(f"✅ WORKS")
                working_models.append(model_name)

            except Exception as e:
                error_msg = str(e)
                if "404" in error_msg:
                    print(f"❌ Not found (404)")
                elif "403" in error_msg:
                    print(f"❌ No access (403)")
                else:
                    print(f"❌ Error: {error_msg[:50]}")
                failed_models.append((model_name, error_msg))

        print("\n" + "="*50)
        print(f"\n✅ Working models ({len(working_models)}):")
        if working_models:
            for m in working_models:
                print(f"  - {m}")
        else:
            print("  None found")

        print(f"\n❌ Failed models ({len(failed_models)}):")
        for m, _ in failed_models:
            print(f"  - {m}")

        if working_models:
            print(f"\n💡 Recommended: Use '{working_models[0]}' in ai_service.py")
        else:
            print("\n⚠️  No models found. Check API key or account access.")

    except ImportError:
        print("❌ google-generativeai not installed")
        print("Run: pip install google-generativeai")

if __name__ == "__main__":
    test_models()
