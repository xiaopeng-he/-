from sqlalchemy import Column,Integer,String,DateTime,func,Text; from app.models.database import Base
class Task(Base):
    __tablename__="tasks"
    id=Column(Integer,primary_key=True,autoincrement=True)
    order_id=Column(Integer,nullable=False)
    title=Column(String(200),nullable=False)
    description=Column(Text)
    status=Column(String(20),default="待完成")
    deadline=Column(String(50))
    created_at=Column(DateTime,server_default=func.now())
