from fastapi import FastAPI
from supabase import create_client
import os
import time
from dotenv import load_dotenv
from .models.schemas import PostCreate
import httpx
from .agents.advisor import advisor_agent

load_dotenv()

app = FastAPI(title="IUS Mahala AI Backend")
supabase = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_SERVICE_ROLE_KEY"))
ZAPIER_WEBHOOK_URL = os.getenv("ZAPIER_WEBHOOK_URL")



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


# Advisor Agent Endpoint
from fastapi import Request
import logging

@app.post("/api/v1/advisor")
async def advisor_endpoint(request: Request):
		body = await request.json()
		question = body.get("question", "")
		start_time = time.time()
		result = advisor_agent(question)
		latency = time.time() - start_time
		# Log latency and placeholder accuracy
		logging.info(f"advisor_agent question='{question}' latency={latency:.2f}s accuracy={result.get('accuracy', 'N/A')}")
		return {"answer": result["answer"], "latency": latency, "data": result["data"]}
