import os
import time
import logging
import json
from datetime import datetime
from supabase import create_client
from openai import OpenAI
from dotenv import load_dotenv


load_dotenv()


SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")


supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
openai = OpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key=GROQ_API_KEY
)


def query_db(table: str, filters: dict = None):
    start_time = time.time()
    query = supabase.table(table)
    if filters:
        for key, value in filters.items():
            query = query.eq(key, value)
    result = query.select("*").execute()
    latency = time.time() - start_time
    accuracy = 1 if result.data else 0
    logging.info(f"query_db: table={table}, filters={filters}, latency={latency:.3f}s, accuracy={accuracy}")
    return {"data": result.data, "latency": latency, "accuracy": accuracy}


logging.basicConfig(
    level=logging.INFO,
    format='%(message)s', # We will manually format as JSON
    handlers=[
        logging.FileHandler("advisor_audit.log"),
        logging.StreamHandler()
    ]
)



def log_metric(event_type: str, data: dict):
    """Helper to ensure all metrics are logged as parsable JSON."""
    log_entry = {
        "timestamp": datetime.utcnow().isoformat(),
        "event": event_type,
        **data
    }
    logging.info(json.dumps(log_entry))




def advisor_agent(question: str):
    """
    Agentic workflow: LLM receives the question, decides if it needs to call a tool (query_db),
    and returns a summarized answer with evaluation metrics.
    """
    start_total = time.time()
    model_name = "llama3-70b-8192"  # Use a real production model

    tools = [{
        "type": "function",
        "function": {
            "name": "query_db",
            "description": "Query the student posts or mahala updates from the Supabase database",
            "parameters": {
                "type": "object",
                "properties": {
                    "table": {"type": "string", "enum": ["posts", "mahalas"]},
                },
                "required": ["table"]
            }
        }
    }]

    response = openai.chat.completions.create(
        model=model_name,
        messages=[{"role": "user", "content": question}],
        tools=tools,
        tool_choice="auto"
    )

    # Check if the LLM decided to call a tool
    tool_calls = getattr(response.choices[0].message, "tool_calls", None)
    if tool_calls:
        tool_data = None
        tool_latency = None
        tool_accuracy = None
        for call in tool_calls:
            if call.function.name == "query_db":
                args = json.loads(call.function.arguments)
                db_result = query_db(args["table"])
                tool_data = db_result["data"]
                tool_latency = db_result["latency"]
                tool_accuracy = db_result["accuracy"]
                break
    else:
        tool_data, tool_latency, tool_accuracy = None, None, None

    # Now, let the LLM summarize the data (if any)
    summary_response = openai.chat.completions.create(
        model=model_name,
        messages=[
            {"role": "system", "content": "You are a campus advisor agent. Summarize the following posts for the user question."},
            {"role": "user", "content": f"Question: {question}\nPosts: {tool_data}"}
        ]
    )
    answer = summary_response.choices[0].message.content


    usage = summary_response.usage
    prompt_tokens = usage.prompt_tokens
    completion_tokens = usage.completion_tokens
    total_tokens = prompt_tokens + completion_tokens
    cost_per_million = 0.05
    cost_usd = round((total_tokens / 1_000_000) * cost_per_million, 6)
    total_latency = time.time() - start_total


    metrics = {
        "question": question,
        "latency_metrics": {
            "tool_latency": round(tool_latency, 3) if tool_latency else None,
            "total_latency": round(total_latency, 3)
        },
        "cost_metrics": {
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
            "total_tokens": total_tokens,
            "cost_usd": cost_usd
        },
        "accuracy_metrics": {
            "db_success": tool_accuracy
        },
        "model_used": model_name
    }


    log_metric("agent_execution", metrics)


    return {
        "answer": answer,
        "data": tool_data,
        "metrics": metrics
    }


if __name__ == "__main__":
    question = "When is the next exam?"
    result = advisor_agent(question)
    print(result)
