from pydantic import BaseModel

class HumanizeRequest(BaseModel):
    text: str
