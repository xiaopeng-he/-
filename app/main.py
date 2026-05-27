from contextlib import asynccontextmanager; from pathlib import Path
from fastapi import FastAPI; from fastapi.staticfiles import StaticFiles; from app.config import config
from starlette.middleware.sessions import SessionMiddleware
@asynccontextmanager
async def lifespan(app:FastAPI):
    from app.models.database import init_db; init_db()
    import asyncio; asyncio.create_task(_warmup()); yield
async def _warmup():
    try: print("[SoloPilot] AI agents ready")
    except: pass

app=FastAPI(title="SoloPilot 一人公司AI作战系统",version="0.1.0",lifespan=lifespan)
app.add_middleware(SessionMiddleware,secret_key=config.SECRET_KEY)
static_dir=Path(__file__).parent/"static"; static_dir.mkdir(parents=True,exist_ok=True)
app.mount("/static",StaticFiles(directory=str(static_dir)),name="static")

from app.routers import auth,dashboard,projects,customers,orders,content,finance,agents
app.include_router(auth.router); app.include_router(dashboard.router)
app.include_router(projects.router); app.include_router(customers.router)
app.include_router(orders.router); app.include_router(content.router)
app.include_router(finance.router); app.include_router(agents.router)

if __name__=="__main__":
    import uvicorn; uvicorn.run("app.main:app",host=config.HOST,port=config.PORT,reload=True)
