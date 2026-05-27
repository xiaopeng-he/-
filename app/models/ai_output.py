from sqlalchemy import Column,Integer,String,DateTime,func,Text; from app.models.database import Base
class AIOutput(Base):
    __tablename__="ai_outputs"
    id=Column(Integer,primary_key=True,autoincrement=True)
    user_id=Column(Integer,nullable=False)
    agent_type=Column(String(30)); input_text=Column(Text); output_text=Column(Text)
    created_at=Column(DateTime,server_default=func.now())
