from sqlalchemy import Column,Integer,String,Float,DateTime,func; from app.models.database import Base
class FinanceRecord(Base):
    __tablename__="finance_records"
    id=Column(Integer,primary_key=True,autoincrement=True)
    user_id=Column(Integer,nullable=False)
    project_id=Column(Integer)
    type=Column(String(10),nullable=False)
    amount=Column(Float,nullable=False)
    note=Column(String(200))
    created_at=Column(DateTime,server_default=func.now())
