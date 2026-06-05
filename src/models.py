from pydantic import BaseModel
from typing import Literal, Optional

class AgentResponse(BaseModel):
    response_text: str
    is_done: bool