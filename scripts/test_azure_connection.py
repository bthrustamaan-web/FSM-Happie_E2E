"""
Azure OpenAI Connection Diagnostic Script
=========================================
Tests the Azure OpenAI endpoint, deployment name, API key, and API version.
"""

import sys
import json
from pathlib import Path

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from config.settings import settings

def test_azure():
    print("=" * 60)
    print(">>> AZURE OPENAI CONNECTION DIAGNOSTIC TOOL <<<")
    print("=" * 60)
    print(f"LLM_PROVIDER:                 {settings.LLM_PROVIDER}")
    print(f"AZURE_OPENAI_ENDPOINT:        {settings.AZURE_OPENAI_ENDPOINT or '[NOT SET]'}")
    print(f"AZURE_OPENAI_DEPLOYMENT_NAME: {settings.AZURE_OPENAI_DEPLOYMENT_NAME}")
    print(f"AZURE_OPENAI_API_VERSION:     {settings.AZURE_OPENAI_API_VERSION}")
    masked_key = f"{settings.AZURE_OPENAI_API_KEY[:4]}...{settings.AZURE_OPENAI_API_KEY[-4:]}" if len(settings.AZURE_OPENAI_API_KEY) > 8 else ("[NOT SET]" if not settings.AZURE_OPENAI_API_KEY else "***")
    print(f"AZURE_OPENAI_API_KEY:         {masked_key}")
    print("-" * 60)

    if not settings.AZURE_OPENAI_ENDPOINT:
        print("❌ Error: AZURE_OPENAI_ENDPOINT is not set in .env")
        print("   Example: AZURE_OPENAI_ENDPOINT=https://my-openai-instance.openai.azure.com/")
        return False

    if not settings.AZURE_OPENAI_API_KEY:
        print("❌ Error: AZURE_OPENAI_API_KEY is not set in .env")
        return False

    try:
        from openai import AzureOpenAI
        print("\n[Diagnostic] Initializing AzureOpenAI client...")
        client = AzureOpenAI(
            api_key=settings.AZURE_OPENAI_API_KEY,
            api_version=settings.AZURE_OPENAI_API_VERSION,
            azure_endpoint=settings.AZURE_OPENAI_ENDPOINT
        )

        print(f"[Diagnostic] Sending ping prompt to deployment '{settings.AZURE_OPENAI_DEPLOYMENT_NAME}'...")
        response = client.chat.completions.create(
            model=settings.AZURE_OPENAI_DEPLOYMENT_NAME,
            messages=[
                {"role": "system", "content": "You are a test agent. Respond in valid JSON."},
                {"role": "user", "content": "Respond with {\"status\": \"ok\", \"message\": \"Azure OpenAI connection successful\"}"}
            ],
            response_format={"type": "json_object"}
        )

        reply = response.choices[0].message.content
        print("\n✅ Azure OpenAI Response:")
        print(reply)
        print("\n" + "=" * 60)
        print("🎉 SUCCESS! Azure OpenAI is fully operational and ready to use in tests.")
        print("=" * 60)
        return True

    except Exception as e:
        print("\n❌ Azure OpenAI Connection Error:")
        print(f"   {type(e).__name__}: {e}")
        print("\nTroubleshooting tips:")
        print("1. Check that AZURE_OPENAI_ENDPOINT matches your Azure resource URL (must end in .openai.azure.com/).")
        print("2. Check that AZURE_OPENAI_DEPLOYMENT_NAME matches the exact Deployment Name in Azure AI Foundry / Azure OpenAI Studio (not just model name).")
        print("3. Check that AZURE_OPENAI_API_KEY is correct (from Azure Portal > Keys and Endpoint).")
        print("4. Check that AZURE_OPENAI_API_VERSION is compatible with your deployment (e.g. 2024-08-01-preview or 2024-02-15-preview).")
        return False

if __name__ == "__main__":
    success = test_azure()
    sys.exit(0 if success else 1)

