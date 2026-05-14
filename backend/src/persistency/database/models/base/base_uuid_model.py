from sqlmodel import Field
from uuid import uuid4, UUID
from .base_model import BaseModel

class BaseUUIDModel(BaseModel):
    id: UUID = Field(default_factory=uuid4, primary_key=True, index=True)
