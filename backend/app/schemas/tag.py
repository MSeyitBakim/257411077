from pydantic import BaseModel, Field

from app.schemas.common import Strict


class TagWrite(Strict):
    title: str = Field(min_length=1, max_length=50)


class TagRead(BaseModel):
    id: int
    title: str
    created_at: str
    updated_at: str
