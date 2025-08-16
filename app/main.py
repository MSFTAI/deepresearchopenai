# main.py

from fastapi import FastAPI, HTTPException, Request, BackgroundTasks
from pydantic import BaseModel, EmailStr
import os
import openai
from dotenv import load_dotenv
from app.utils.pdf import generate_pdf_report
from app.utils.email import send_email_report

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
MINDSDB_SERVER_URL = os.getenv("MINDSDB_SERVER_URL")
MINDSDB_MCP_TOKEN = os.getenv("MINDSDB_MCP_ACCESS_TOKEN")
OPENAI_WEBHOOK_SECRET = os.getenv("OPENAI_WEBHOOK_SECRET")

openai_client = openai.OpenAI(api_key=OPENAI_API_KEY, webhook_secret=OPENAI_WEBHOOK_SECRET)

app = FastAPI()
pending_tasks = {}

class ResearchRequest(BaseModel):
    prompt: str
    email: EmailStr

@app.post("/research")
async def submit_research(request: ResearchRequest):
    system_message = (
        "You are a research assistant. Provide a succinct, structured report in fewer than 600 words."
    )
    try:
        response = openai_client.responses.create(
            model="o4-mini-deep-research-2025-06-26",
            input=[
                {"role": "developer", "content": [{"type": "input_text", "text": system_message}]},
                {"role": "user", "content": [{"type": "input_text", "text": request.prompt}]}
            ],
            # reasoning={"summary": "auto"},
            tools=[
                {"type": "web_search_preview"}
                # {
                #     "type": "mcp",
                #     "server_label": "mdb",
                #     "server_url": MINDSDB_SERVER_URL,
                #     "headers": {"Authorization": f"Bearer {MINDSDB_MCP_TOKEN}"},
                #     "require_approval": "never"
                # }
            ],
            background=True,
            metadata={"email": request.email},
            stream=False,
            
        )
        print("submitted",response)    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to initiate research: {str(e)}")

    task_id = response.id
    pending_tasks[task_id] = request.email
    return {"status": "submitted", "research_id": task_id}
@app.post("/openai/webhook")
async def receive_webhook(request: Request, background_tasks: BackgroundTasks):
    body = await request.body()
    headers = request.headers

    try:
        print("📩 Webhook received")
        print("🧾 Raw Headers:", dict(headers))
        print("🔐 ENV Secret:", OPENAI_WEBHOOK_SECRET)
        event = openai_client.webhooks.unwrap(body, headers)
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid webhook signature")

    if event.type != "response.completed":
        print(f"⚠️ Ignoring unsupported event type: {event.type}")
        return {"status": "ignored", "type": event.type}

    task_id = event.data.id
    recipient = os.getenv("EMAIL_SENDER")
    print(f"📦 Task ID: {task_id}")
    print(f"📧 Resolved recipient from metadata: {recipient}")

    if not recipient:
        print("❌ No recipient email found in metadata.")
        return {"status": "error", "detail": "Email not found in metadata."}

    try:
        resp = openai_client.responses.retrieve(task_id)
        final_item = next((o for o in resp.output if hasattr(o, "content")), None)
        result_text = final_item.content[0].text if final_item else ""
        print("📝 Result extracted.")
    except Exception as e:
        print(f"❌ Error retrieving result: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch final research result")

    pdf_path = generate_pdf_report(result_text, task_id)
    print(f"📄 PDF generated at {pdf_path}")
    background_tasks.add_task(send_email_report, recipient, pdf_path)
    print(f"📧 Email scheduled to: {recipient}")
    return {"status": "ok"}
