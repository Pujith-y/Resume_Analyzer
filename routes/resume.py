from fastapi import APIRouter,Depends, UploadFile, File
from database import get_db
from sqlalchemy.orm import Session
from jobqueue import job_queue
from models.jobs import Job
from worker import worker
import uuid
import os

router = APIRouter(prefix="/resume")

@router.post("/upload")
async def upload_resume(file : UploadFile = File(),db : Session = Depends(get_db)):

    file_extension = os.path.splitext(file.filename)[1]

    unique_filename = f"{uuid.uuid4()}{file_extension}"
    file_path = f"uploads/{unique_filename}"

    with open(file_path, "wb") as f:
        content = await file.read()
        f.write(content)

    new_job = Job(type="Resume Analysis",status="Pending",payload=file_path)
    db.add(new_job)
    db.commit()
    db.refresh(new_job)
    job_queue.enqueue(worker,new_job.id)

    return {"Message" : "File Uploaded", "file_path" : file_path}

    
