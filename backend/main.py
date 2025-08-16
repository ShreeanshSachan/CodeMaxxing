# backend/main.py
import os
from fastapi import FastAPI
from routers import auth as auth_router
from routers import problems as problems_router
from dependency import db # Import the database client from dependencies

app = FastAPI()

app.include_router(auth_router.router, tags=["Authentication"])
app.include_router(problems_router.router, tags=["Problems"])