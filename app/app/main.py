import uuid
from typing import Union
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware
 
import sys
 
sys.path.append('../')
 
from app.api.api_v1.api import api_router

app = FastAPI()
get_secret_key = uuid.uuid4()

app.add_middleware(SessionMiddleware, secret_key= get_secret_key)
 
origins = ["*"]
 
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=origins,
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "http://localhost:8080"],  # your frontend port
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Pothole-Count", "X-Video-ID","Content-Range", "Accept-Ranges", "Content-Length"], 
)
 
app.include_router(api_router)