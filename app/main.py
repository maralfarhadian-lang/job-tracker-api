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

@app.delete("/jobs/{job_id}")
def delete_job(job_id : int):
    for job in jobs:
        if job.id == job_id :
            jobs.remove(job)
            return {"message" : "job deleted"}
    return {"error" : "job not found "} 

@app.put("/jobs/{job_id}")
def update_job(job_id : int , updated_job : JobPost):
    for job in jobs:
        if job.id == job_id :
            job.title = updated_job.title
            job.company =updated_job.company 
            return job
    return {"error" : "job not found"}

   