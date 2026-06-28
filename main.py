from fastapi import FastAPI
from database import Base,engine
from routes import jobs,resume

app = FastAPI(root_path="/api/v1")

@app.get("/")
async def root():
    return {"message": "job queue api is working!"}
      
Base.metadata.create_all(engine)

app.include_router(jobs.router)
app.include_router(resume.router)