from sqlalchemy import Column,Integer,String,Float,DateTime,func,Text; from app.models.database import Base
class Order(Base):
    __tablename__="orders"
    id=Column(Integer,primary_key=True,autoincrement=True)
    customer_id=Column(Integer)
    project_id=Column(Integer)
    user_id=Column(Integer,nullable=False)
    title=Column(String(200),nullable=False)
    amount=Column(Float,default=0)
    deadline=Column(String(50))
    status=Column(String(20),default="待交付")
    created_at=Column(DateTime,server_default=func.now())
