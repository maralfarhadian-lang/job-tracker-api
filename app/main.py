from fastapi import FastAPI , HTTPException , Depends
from pydantic import BaseModel
from app.database import Base , engine ,get_db
from app import models
from sqlalchemy.orm import Session 

app=FastAPI()
Base.metadata.create_all(bind=engine)
 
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
def get_jobs(db:Session = Depends(get_db)):
    return db.query(models.Job).all()


@app.post("/jobs")
def create_job(job: JobPost , db: Session =Depends(get_db)):
    new_job=models.Job(title=job.title , company=job.company)
    db.add(new_job)
    db.commit()
    db.refresh(new_job)
    return new_job

@app.delete("/jobs/{job_id}")
def delete_job(job_id : int):
    for job in jobs:
        if job.id == job_id :
            jobs.remove(job)
            return {"message" : "job deleted"}
    raise HTTPException(status_code=404 , detail=" job not found") 

@app.put("/jobs/{job_id}")
def update_job(job_id : int , updated_job : JobPost):
    for job in jobs:
        if job.id == job_id :
            job.title = updated_job.title
            job.company =updated_job.company 
            return job
    raise HTTPException(status_code=404 , detail=" job not found")

   