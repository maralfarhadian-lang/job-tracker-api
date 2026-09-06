from app.security import hash_password ,verify_password , create_access_token , get_current_user
from fastapi import FastAPI , HTTPException , Depends
from pydantic import BaseModel
from app.database import Base , engine ,get_db
from app import models
from sqlalchemy.orm import Session 
from pydantic import BaseModel , Field
from fastapi.security import OAuth2PasswordRequestForm

app=FastAPI()
Base.metadata.create_all(bind=engine)
 
class CompanyPost(BaseModel):
    id:int | None =None
    name : str
    location :str | None =None
    
    
class JobPost(BaseModel):
    id:int | None =None
    title:str
    company_id:int
    
class UserRegister(BaseModel):
    username:str
    password:str =Field( ...,min_length=6 ,max_length=72 )


class UserLogin(BaseModel):
    username:str
    password:str

@app.get("/companies")
def get_companies(db:Session = Depends(get_db)):
    return db.query(models.Company).all()
 
    
@app.get("/health")
def health_check():
    return {"status":"ok"}

@app.get("/jobs")
def get_jobs(
    skip: int = 0,
    limit: int = 10,
    title: str | None = None,
    company_id: int | None = None,
    db: Session = Depends(get_db)
):
    query = db.query(models.Job)

    if title:
        query = query.filter(models.Job.title.contains(title))

    if company_id:
        query = query.filter(models.Job.company_id == company_id)

    return query.offset(skip).limit(limit).all()

@app.post("/companies")
def create_company(company: CompanyPost , db: Session =Depends(get_db), current_user:str = Depends(get_current_user)):
    new_company=models.Company(name=company.name , location =company.location)
    db.add(new_company)
    db.commit()
    db.refresh(new_company)
    return new_company



@app.put("/companies/{company_id}")
def update_company(company_id: int, updated_company: CompanyPost, db: Session = Depends(get_db), current_user: str = Depends(get_current_user)):
    company = db.query(models.Company).filter(models.Company.id == company_id).first()
    if company is None:
        raise HTTPException(status_code=404, detail="Company not found")

    company.name = updated_company.name
    company.location = updated_company.location
    db.commit()
    db.refresh(company)
    return company


@app.delete("/companies/{company_id}")
def delete_company(company_id: int, db: Session = Depends(get_db), current_user: str = Depends(get_current_user)):
    company = db.query(models.Company).filter(models.Company.id == company_id).first()
    if company is None:
        raise HTTPException(status_code=404, detail="Company not found")
    db.delete(company)
    db.commit()
    return {"message": "Company deleted"}




@app.post("/jobs")
def create_job(job: JobPost, db: Session = Depends(get_db) , current_user:str = Depends(get_current_user)):
    company = db.query(models.Company).filter(models.Company.id == job.company_id).first()
    if company is None:
        raise HTTPException(status_code=404, detail="Company not found")

    new_job = models.Job(title=job.title, company_id=job.company_id)
    db.add(new_job)
    db.commit()
    db.refresh(new_job)
    return new_job

@app.delete("/jobs/{job_id}")
def delete_job(job_id : int , db :Session =Depends(get_db) , current_user:str = Depends(get_current_user)):
    job=db.query(models.Job).filter(models.Job.id== job_id).first()
    if job is None:
        raise HTTPException(status_code=404 ,detail="job not found")
    db.delete(job)
    db.commit()
    return {"message":"job deleted"}


@app.put("/jobs/{job_id}")
def update_job(job_id: int, updated_job: JobPost, db: Session = Depends(get_db), current_user:str = Depends(get_current_user)):
    job = db.query(models.Job).filter(models.Job.id == job_id).first()
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")

    company = db.query(models.Company).filter(models.Company.id == updated_job.company_id).first()
    if company is None:
        raise HTTPException(status_code=404, detail="Company not found")

    job.title = updated_job.title
    job.company_id = updated_job.company_id
    db.commit()
    db.refresh(job)
    return job

@app.post("/register")
def register(user: UserRegister, db: Session = Depends(get_db)):
    existing_user = db.query(models.User).filter(models.User.username == user.username).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Username already registered")

    hashed_pw = hash_password(user.password)
    new_user = models.User(username=user.username, hashed_password=hashed_pw)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"message": "User created successfully"}

@app.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(models.User.username == form_data.username).first()
    if db_user is None:
        raise HTTPException(status_code=401, detail="Invalid username or password")

    if not verify_password(form_data.password, db_user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid username or password")

    token = create_access_token(data={"sub": db_user.username})
    return {"access_token": token, "token_type": "bearer"}
