import openai
import os
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# Retrieve API key
api_key = os.getenv("OPENAI_API_KEY")

# Check if the API key was loaded
if not api_key:
    print("❌ ERROR: OPENAI_API_KEY not found in environment variables.")
    exit(1)
else:
    print("✅ API key loaded successfully.")

# Set the OpenAI API key
openai.api_key = api_key

# Replace with your actual response ID
response_id = "resp_688fe017653c81a3b0a281e3ef3e845c04963289381c7684"

try:
    # Retrieve the response
    response = openai.responses.retrieve(response_id)
    print(f"\n✅ Status: {response.status}")

    if response.status == "completed":
        output_item = next((o for o in response.output if hasattr(o, "content")), None)
        if output_item:
            print("\n📄 Output:\n", output_item.content[0].text)
        else:
            print("⚠️ Output not available.")
    elif response.status == "failed":
        print("❌ The request failed.")
        print("Reason:", response.incomplete_details or "No additional error info.")
    else:
        print("⏳ Still processing...")

except Exception as e:
    print("❌ Error retrieving response:", str(e))
