from contextlib import asynccontextmanager
from ipaddress import ip_address

from fastapi import Body, FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from db import Base, add_requests_data, engine, get_user_requests
from gemini_client import get_answer_from_gemini

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(engine)
    print("таблица создана")
    yield

app = FastAPI(lifespan=lifespan)

@app.get("/request")
def get_my_request(request: Request):
    user_ip_address = request.client.host
    print(f"ip address: {user_ip_address}")
    user_requests = get_user_requests(ip_address=user_ip_address)
    return user_requests

@app.post("/request")
def send_prompt(
    request: Request,
    prompt: str = Body(embed=True),
    ):
    
    user_ip_address = request.client.host
    answer = get_answer_from_gemini(prompt)
    add_requests_data(
        ip_address=user_ip_address, 
        prompt=prompt, 
        response=answer)
    return {"answer": answer}


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5500"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
