from fastapi import APIRouter,Depends, HTTPException
from models.jobs import Job
from schemas.jobs import New_Job
from database import get_db
from sqlalchemy.orm import Session
from jobqueue import job_queue
from worker import worker

router = APIRouter()

@router.post("/jobs")
async def create_job(body: New_Job, db: Session = Depends(get_db)):
    new_job = Job(type = body.type, payload = body.payload, status = "pending", retry_count = 0)
    db.add(new_job)
    db.commit()
    db.refresh(new_job)
    job_queue.enqueue(worker, new_job.id)
    return {
        "job_id" : new_job.id,
        "status": new_job.status
    }

@router.get("/jobs/{id}")
async def get_job_by_id(id : int, db: Session = Depends(get_db)):
    job = db.query(Job).filter(Job.id == id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job

@router.get("/jobs/{id}/retry")
async def retry_job(id: int, db: Session = Depends(get_db)):
    job = db.query(Job).filter(Job.id == id).first()
    if not job:
        raise HTTPException(404,"There is no job with this id")
    
    if job.status != "failed":
        raise HTTPException(400, "This job is not failed")
    
    job.status = "pending"
    job.retry_count = 0
    db.commit()

    job_queue.enqueue(worker,job.id)

    return {"message" : "Job retried"}
