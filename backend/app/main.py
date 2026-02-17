from fastapi import FastAPI
from app.services.rewrite import rewrite_text
from app.models.request_models import HumanizeRequest

app = FastAPI()

@app.get("/")
def home():
    return {"message": "AI Humanizer API Running"}

@app.post("/humanize")
async def humanize(data: HumanizeRequest):
    result = rewrite_text(data.text, data.mode)
    return result
