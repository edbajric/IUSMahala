from fastapi import FastAPI
from supabase import create_client
import os
import time
from dotenv import load_dotenv
from .models.schemas import PostCreate, AdvisorQuery
import httpx
from .agents.advisor import advisor_agent
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()

app = FastAPI(title="IUS Mahala AI Backend")
supabase = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_SERVICE_ROLE_KEY"))
ZAPIER_WEBHOOK_URL = os.getenv("ZAPIER_WEBHOOK_URL")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/api/v1/posts")
async def create_mahala_post(post: PostCreate):
	data = {
		"user_id": post.user_id,
		"mahala_id": post.mahala_id,
		"heading": post.heading,
		"content": post.content
	}
	result = supabase.table("posts").insert(data).execute()

	# Zapier webhook notification
	print(f"Pinging Zapier at: {ZAPIER_WEBHOOK_URL}")
	async with httpx.AsyncClient() as client:
		payload = {
			"heading": post.heading,
			"content": post.content,
			"user_id": post.user_id,
			"event_type": "new_mahala_post"
		}
		response = await client.post(ZAPIER_WEBHOOK_URL, json=payload)
		print(f"Zapier Response Status: {response.status_code}")

	return {"status": "success", "data": result.data, "message": "Post created and automation triggered"}




# Advisor Agent Endpoint with Pydantic validation and error handling
from fastapi import HTTPException

@app.post("/api/v1/advisor/query")
async def ask_advisor(query: AdvisorQuery):
    try:
        result = advisor_agent(query.question)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
