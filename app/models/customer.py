from sqlalchemy import Column,Integer,String,DateTime,func,Text; from app.models.database import Base
class Customer(Base):
    __tablename__="customers"
    id=Column(Integer,primary_key=True,autoincrement=True)
    user_id=Column(Integer,nullable=False)
    project_id=Column(Integer)
    name=Column(String(50),nullable=False)
    source=Column(String(50))
    need=Column(Text)
    status=Column(String(20),default="新线索")
    next_action=Column(String(200))
    created_at=Column(DateTime,server_default=func.now())
