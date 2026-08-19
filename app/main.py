from fastapi import FastAPI , HTTPException , Depends
from pydantic import BaseModel
from app.database import Base , engine ,get_db
from app import models
from sqlalchemy.orm import Session 

app=FastAPI()
Base.metadata.create_all(bind=engine)
 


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
def delete_job(job_id : int , db :Session =Depends(get_db)):
    job=db.query(models.Job).filter(models.Job.id== job_id).first()
    if job is None:
        raise HTTPException(status_code=404 ,detail="job not found")
    db.delete(job)
    db.commit()
    return {"message":"job deleted"}

@app.put("/jobs/{job_id}")
def update_job(job_id : int , updated_job : JobPost ,db :Session =Depends(get_db)):
    job=db.query(models.Job).filter(models.Job.id== job_id).first()
    if job is None:
        raise HTTPException(status_code=404 ,detail="job not found")
    job.title =updated_job.title
    job.company = updated_job.company
    db.commit()
    db.refresh(job)
    return job
