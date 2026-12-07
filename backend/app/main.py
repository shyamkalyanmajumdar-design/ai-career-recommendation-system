from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware


# Import our database and routers
from . import models
from .database import engine
from .router import auth, careers, assessments, recommendations 

# This line creates the database tables automatically when the app starts
models.Base.metadata.create_all(bind=engine)

# Initialize the FastAPI app
app = FastAPI(title="Career Recommendation API")

# Setup CORS to allow the React frontend to communicate with this backend
origins = [
    "http://localhost:5173",  # Your local React/Vite development server
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],  # Allows all HTTP methods (GET, POST, PUT, DELETE)
    allow_headers=["*"],  # Allows all headers (especially the Authorization header for our token)
)

# Connect all our router files to the main app
app.include_router(auth.router)
app.include_router(careers.router)
app.include_router(assessments.router)
app.include_router(recommendations.router)


# A simple root endpoint to verify the server is running
@app.get("/")
def root():
    return {"message": "Welcome to the Career Recommendation API! Go to /docs to view the Swagger UI."}