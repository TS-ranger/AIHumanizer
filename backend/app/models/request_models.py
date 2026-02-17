from pydantic import BaseModel
from typing import Optional

class HumanizeRequest(BaseModel):
    text: str
    mode: Optional[str] = "academic"  # default
