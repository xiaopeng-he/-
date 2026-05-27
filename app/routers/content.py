from fastapi import APIRouter,Request,Form; from fastapi.responses import HTMLResponse,RedirectResponse
from jinja2 import Environment,FileSystemLoader; from pathlib import Path
from app.models.database import SessionLocal; from app.models.project import Project
from app.models.saved_content import SavedContent
from app.services.ai_agents import agents
t_dir=Path(__file__).parent.parent/"templates"; env=Environment(loader=FileSystemLoader(str(t_dir)),auto_reload=True)
router=APIRouter()
def _uid(r): return r.session.get("user_id")
def _render(n,ctx={}): return HTMLResponse(env.get_template(n).render(**ctx))

@router.get("/content",response_class=HTMLResponse)
async def content_page(request:Request):
    uid=_uid(request)
    if not uid: return RedirectResponse("/")
    db=SessionLocal()
    try:
        ps=db.query(Project).filter_by(user_id=uid).all()
        saved=db.query(SavedContent).filter_by(user_id=uid).order_by(SavedContent.created_at.desc()).limit(12).all()
        return _render("content.html",{"request":request,"projects":ps,"saved":saved,"user":uid})
    finally: db.close()

@router.post("/content/generate")
async def generate_content(request:Request,project_id:int=Form(0),platform:str=Form("小红书"),goal:str=Form("获取客户咨询")):
    uid=_uid(request)
    if not uid: return RedirectResponse("/")
    db=SessionLocal()
    try:
        p=db.query(Project).filter_by(id=project_id,user_id=uid).first() if project_id else None
        desc=p.description or p.name if p else "个人专业服务"
        target=p.target_user or "有需求的用户" if p else "有需求的用户"
        agents.set_user(uid)
        result=agents.content_operator(desc,target,platform,goal)
        db.add(SavedContent(user_id=uid,project_id=project_id,platform=platform,content=result))
        db.commit()
        return _render("content_result.html",{"request":request,"result":result,"platform":platform,"user":uid})
    finally: db.close()

@router.get("/content/{cid}")
async def view_content(request:Request,cid:int):
    uid=_uid(request)
    if not uid: return RedirectResponse("/")
    db=SessionLocal()
    try:
        c=db.query(SavedContent).filter_by(id=cid,user_id=uid).first()
        if not c: return HTMLResponse("内容不存在")
        return _render("content_result.html",{"request":request,"result":c.content,"platform":c.platform,"user":uid})
    finally: db.close()

@router.get("/content/{cid}/delete")
async def delete_content(request:Request,cid:int):
    uid=_uid(request); db=SessionLocal()
    try:
        c=db.query(SavedContent).filter_by(id=cid,user_id=uid).first()
        if c: db.delete(c); db.commit()
    finally: db.close()
    return RedirectResponse("/content",303)
