from sqlalchemy import Column, Integer, String, ForeignKey
from app.database import Base
from sqlalchemy.orm import relationship

class Company(Base):
    __tablename__="companies"
    id = Column(Integer , primary_key=True, index=True)
    name = Column(String , index=True)
    location = Column(String , nullable=True)


class Job(Base):
    __tablename__="jobs"
    id=Column(Integer , primary_key=True , index=True)
    title = Column(String ,index=True )
    company_id= Column(Integer , ForeignKey("companies.id"))
    company = relationship("Company")

class User(Base):
    __tablename__="users"
    id= Column(Integer , primary_key= True ,index= True)
    username=Column(String , unique= True, index= True)
    hashed_password=Column(String)
