from fastapi import APIRouter,Request,Form; from fastapi.responses import HTMLResponse,RedirectResponse
from jinja2 import Environment,FileSystemLoader; from pathlib import Path
from app.models.database import SessionLocal; from app.models.project import Project
from app.services.ai_agents import agents
t_dir=Path(__file__).parent.parent/"templates"; env=Environment(loader=FileSystemLoader(str(t_dir)),auto_reload=True)
router=APIRouter()
def _uid(r): return r.session.get("user_id")
def _render(n,ctx={}): return HTMLResponse(env.get_template(n).render(**ctx))

@router.get("/projects",response_class=HTMLResponse)
async def projects_page(request:Request):
    uid=_uid(request)
    if not uid: return RedirectResponse("/")
    db=SessionLocal()
    try:
        ps=db.query(Project).filter_by(user_id=uid).order_by(Project.created_at.desc()).all()
        return _render("projects.html",{"request":request,"projects":ps,"user":uid})
    finally: db.close()

@router.post("/projects/create")
async def create_project(request:Request,name:str=Form(...),target_user:str=Form(""),description:str=Form(""),goal:str=Form("")):
    uid=_uid(request)
    if not uid: return RedirectResponse("/")
    db=SessionLocal()
    try: db.add(Project(user_id=uid,name=name,target_user=target_user,description=description,goal=goal)); db.commit()
    finally: db.close()
    return RedirectResponse("/projects",303)

@router.post("/projects/{pid}/edit")
async def edit_project(request:Request,pid:int,name:str=Form(...),target_user:str=Form(""),description:str=Form(""),goal:str=Form("")):
    uid=_uid(request)
    if not uid: return RedirectResponse("/")
    db=SessionLocal()
    try:
        p=db.query(Project).filter_by(id=pid,user_id=uid).first()
        if p: p.name=name; p.target_user=target_user; p.description=description; p.goal=goal; db.commit()
    finally: db.close()
    return RedirectResponse("/projects",303)

@router.get("/projects/{pid}/delete")
async def delete_project(request:Request,pid:int):
    uid=_uid(request)
    if not uid: return RedirectResponse("/")
    db=SessionLocal()
    try:
        p=db.query(Project).filter_by(id=pid,user_id=uid).first()
        if p: db.delete(p); db.commit()
    finally: db.close()
    return RedirectResponse("/projects",303)

@router.get("/projects/{pid}/plan")
async def ai_plan(request:Request,pid:int):
    uid=_uid(request)
    if not uid: return RedirectResponse("/")
    db=SessionLocal()
    try:
        p=db.query(Project).filter_by(id=pid,user_id=uid).first()
        if not p: return HTMLResponse("项目不存在")
        agents.set_user(uid)
        result=agents.strategist(p.name,p.target_user or "未指定","个人","月成交20单")
        prices=agents.product_manager(p.name,p.target_user or "未指定","个人服务")
        return _render("project_plan.html",{"request":request,"project":p,"plan":result,"prices":prices,"user":uid})
    finally: db.close()

@router.get("/projects/{pid}/detail")
async def project_detail(request:Request,pid:int):
    uid=_uid(request)
    if not uid: return RedirectResponse("/")
    db=SessionLocal()
    try:
        p=db.query(Project).filter_by(id=pid,user_id=uid).first()
        if not p: return HTMLResponse("项目不存在")
        from app.models.customer import Customer; from app.models.order import Order; from app.models.finance import FinanceRecord
        customers=db.query(Customer).filter_by(user_id=uid,project_id=pid).all()
        orders=db.query(Order).filter_by(user_id=uid).all()
        records=db.query(FinanceRecord).filter_by(user_id=uid,project_id=pid).all()
        income=sum(r.amount for r in records if r.type=="收入")
        cost=sum(r.amount for r in records if r.type=="支出")
        return _render("project_detail.html",{"request":request,"project":p,"customers":customers,"orders":orders,"income":income,"cost":cost,"profit":income-cost,"user":uid})
    finally: db.close()
