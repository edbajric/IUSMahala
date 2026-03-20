import os
import time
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


def query_db(table, filters=None):
    start_time = time.time()
    query = supabase.table(table)
    if filters:
        for key, value in filters.items():
            query = query.eq(key, value)
    result = query.select("*").execute()
    latency = time.time() - start_time
    accuracy = 1 if result.data else 0 
    print(f"Query latency: {latency:.3f}s, accuracy: {accuracy}")
    return result.data

def advisor_agent(question):
    response = openai.chat.completions.create(
        model= "groq/compound",
        messages=[{"role": "system", "content": "You are an advisor agent that answers questions by querying the database."},
                  {"role": "user", "content": question}]
    )
    data = query_db("posts")
    return {"answer": response.choices[0].message.content, "data": data}

if __name__ == "__main__":
    question = "When is the next exam?"
    result = advisor_agent(question)
    print(result)
