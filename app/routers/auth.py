from fastapi import APIRouter,Request,Form; from fastapi.responses import HTMLResponse,RedirectResponse
from jinja2 import Environment,FileSystemLoader; from pathlib import Path
from app.models.database import SessionLocal; from app.models.user import User
import hashlib
t_dir=Path(__file__).parent.parent/"templates"; env=Environment(loader=FileSystemLoader(str(t_dir)),auto_reload=True)
router=APIRouter()

def _render(name,ctx={}): return HTMLResponse(env.get_template(name).render(**ctx))

def _hash(pw): return hashlib.sha256(pw.encode()).hexdigest()

def _get_user(request:Request):
    uid=request.session.get("user_id"); return uid

@router.get("/",response_class=HTMLResponse)
async def index(request:Request):
    if _get_user(request): return RedirectResponse("/dashboard")
    return _render("login.html",{"request":request})

@router.post("/register")
async def register(request:Request,username:str=Form(...),password:str=Form(...),email:str=Form("")):
    db=SessionLocal()
    try:
        if db.query(User).filter_by(username=username).first():
            return _render("login.html",{"request":request,"error":"用户名已存在"})
        db.add(User(username=username,password=_hash(password),email=email)); db.commit()
        request.session["user_id"]=username
        return RedirectResponse("/dashboard",303)
    finally: db.close()

@router.post("/login")
async def login(request:Request,username:str=Form(...),password:str=Form(...)):
    db=SessionLocal()
    try:
        u=db.query(User).filter_by(username=username,password=_hash(password)).first()
        if u: request.session["user_id"]=username; return RedirectResponse("/dashboard",303)
        return _render("login.html",{"request":request,"error":"用户名或密码错误"})
    finally: db.close()

@router.get("/logout")
async def logout(request:Request):
    request.session.clear(); return RedirectResponse("/")
