from jobqueue import job_queue
from models.jobs import Job
from database import get_db,Sessionlocal
from sqlalchemy.orm import Session
from fastapi import Depends
import time
import random
from jobqueue import job_queue
import fitz
import os

Max_Retries = 3

def worker(job_id: int):
    db = Sessionlocal()
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        print("Job not found with id : ", job_id)
        db.close()
        return

    try:
        job.status = "processing"
        db.commit()
        print("processing job id : ", job.id, " with type : ", job.type)

        file_extension = os.path.splitext(job.payload)[1].lower()
        with open(job.payload,"r") as f:
            content = f.read()

        with fitz.open(stream=content, filetype=file_extension.replace(".", "")) as doc:
            text = ""
            for page in doc:
                text += page.get_text()
        

        job.status = "completed"
        job.result = f"Resume Analysis Result : {text}"
        db.commit()
        db.close()

    except Exception as e:
        job.retry_count += 1
        job.error = str(e)

        if job.retry_count <= Max_Retries:
            job.status = "retrying"
            db.commit()
            print("retrying the job",job_id," status: ",job.status)

            job_queue.enqueue(worker,job_id)
            db.close()
        else:
            job.status = "failed"
            db.commit()
            print("Job failed after max retries : ", job_id)
            db.close()

