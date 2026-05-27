from fastapi import APIRouter,Request,Form; from fastapi.responses import HTMLResponse,RedirectResponse
from jinja2 import Environment,FileSystemLoader; from pathlib import Path
from app.models.database import SessionLocal; from app.models.customer import Customer; from app.models.project import Project
from app.services.ai_agents import agents
t_dir=Path(__file__).parent.parent/"templates"; env=Environment(loader=FileSystemLoader(str(t_dir)),auto_reload=True)
router=APIRouter()
def _uid(r): return r.session.get("user_id")
def _render(n,ctx={}): return HTMLResponse(env.get_template(n).render(**ctx))

@router.get("/customers",response_class=HTMLResponse)
async def customers_page(request:Request):
    uid=_uid(request)
    if not uid: return RedirectResponse("/")
    db=SessionLocal()
    try:
        cs=db.query(Customer).filter_by(user_id=uid).order_by(Customer.created_at.desc()).all()
        ps=db.query(Project).filter_by(user_id=uid).all()
        return _render("customers.html",{"request":request,"customers":cs,"projects":ps,"user":uid})
    finally: db.close()

@router.post("/customers/create")
async def create_customer(request:Request,name:str=Form(...),source:str=Form(""),need:str=Form(""),project_id:int=Form(0)):
    uid=_uid(request)
    if not uid: return RedirectResponse("/")
    db=SessionLocal()
    try:
        db.add(Customer(user_id=uid,name=name,source=source,need=need,project_id=project_id,status="新线索"))
        db.commit()
    finally: db.close()
    return RedirectResponse("/customers",303)

@router.post("/customers/{cid}/update")
async def update_customer(request:Request,cid:int,status:str=Form(...),next_action:str=Form("")):
    uid=_uid(request)
    if not uid: return RedirectResponse("/")
    db=SessionLocal()
    try:
        c=db.query(Customer).filter_by(id=cid,user_id=uid).first()
        if c: c.status=status; c.next_action=next_action; db.commit()
    finally: db.close()
    return RedirectResponse("/customers",303)

@router.get("/customers/{cid}/reply")
async def ai_reply(request:Request,cid:int):
    uid=_uid(request)
    if not uid: return RedirectResponse("/")
    db=SessionLocal()
    try:
        c=db.query(Customer).filter_by(id=cid,user_id=uid).first()
        if not c: return HTMLResponse("客户不存在")
        reply=agents.sales_assistant(c.name,c.need or "未说明","基础版29元/标准版59元/高级版99元",f"客户状态: {c.status}")
        return HTMLResponse(f"<div style='padding:20px;line-height:2;white-space:pre-wrap;font-size:14px'><h3>AI回复建议</h3>{reply}<br><br><a href='/customers'>← 返回客户列表</a></div>")
    finally: db.close()
