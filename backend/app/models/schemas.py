from pydantic import BaseModel, Field

class PostCreate(BaseModel):
	user_id: int
	mahala_id: int
	heading: str = Field(..., min_length=5, max_length=100)
	content: str
