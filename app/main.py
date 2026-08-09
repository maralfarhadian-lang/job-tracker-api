from fastapi import FastAPI
from pydantic import BaseModel
app=FastAPI()

jobs=[]
job_id_counter=0

class JobPost(BaseModel):
    id:int | None =None
    title:str
    company:str
    
@app.get("/health")
def health_check():
    return {"status":"ok"}

@app.get("/jobs")
def get_jobs():
    return jobs


@app.post("/jobs")
def create_job(job: JobPost):
    global job_id_counter
    job_id_counter +=1
    job.id = job_id_counter
    jobs.append(job)
    return job
