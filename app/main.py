from fastapi import FastAPI
from pydantic import BaseModel
app=FastAPI()

jobs=[]
class JobPost(BaseModel):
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
    jobs.append(job)
    return job
