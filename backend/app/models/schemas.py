from pydantic import BaseModel, Field

class PostCreate(BaseModel):
	user_id: int
	mahala_id: int
	heading: str = Field(..., min_length=5, max_length=100)
	content: str

# For advisor endpoint input validation (CognitX requirement)
class AdvisorQuery(BaseModel):
	question: str = Field(..., min_length=10, max_length=500)
