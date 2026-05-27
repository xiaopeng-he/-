from sqlalchemy import Column,Integer,String,Float,DateTime,func,Text; from app.models.database import Base
class Project(Base):
    __tablename__="projects"
    id=Column(Integer,primary_key=True,autoincrement=True)
    user_id=Column(Integer,nullable=False)
    name=Column(String(100),nullable=False)
    target_user=Column(String(200))
    description=Column(Text)
    price_plans=Column(Text)
    goal=Column(String(200))
    status=Column(String(20),default="进行中")
    price_plans=Column(Text,default="")
    created_at=Column(DateTime,server_default=func.now())
