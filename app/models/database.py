from sqlalchemy import create_engine; from sqlalchemy.orm import sessionmaker, declarative_base; from pathlib import Path
from app.config import config
engine=create_engine(config.DB,echo=False,connect_args={"check_same_thread":False})
SessionLocal=sessionmaker(autocommit=False,autoflush=False,bind=engine)
Base=declarative_base()
def get_db(): db=SessionLocal(); yield db; db.close()
def init_db():
    from app.models.user import User; from app.models.project import Project
    from app.models.customer import Customer; from app.models.order import Order
    from app.models.task import Task; from app.models.finance import FinanceRecord
    from app.models.ai_output import AIOutput; from app.models.saved_content import SavedContent
    Path(Path(__file__).parent.parent.parent/"data").mkdir(parents=True,exist_ok=True)
    Base.metadata.create_all(bind=engine)
