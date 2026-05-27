from sqlalchemy import Column,Integer,String,DateTime,func; from app.models.database import Base
class User(Base):
    __tablename__="users"
    id=Column(Integer,primary_key=True,autoincrement=True)
    username=Column(String(50),unique=True,nullable=False)
    password=Column(String(100),nullable=False)
    email=Column(String(100))
    created_at=Column(DateTime,server_default=func.now())
