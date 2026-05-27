from sqlalchemy import Column,Integer,String,DateTime,func,Text; from app.models.database import Base
class SavedContent(Base):
    __tablename__="saved_contents"
    id=Column(Integer,primary_key=True,autoincrement=True)
    user_id=Column(Integer,nullable=False); project_id=Column(Integer)
    platform=Column(String(30)); content=Column(Text); note=Column(String(100))
    created_at=Column(DateTime,server_default=func.now())
