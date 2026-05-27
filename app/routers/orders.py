from fastapi import APIRouter,Request,Form; from fastapi.responses import HTMLResponse,RedirectResponse
from jinja2 import Environment,FileSystemLoader; from pathlib import Path
from app.models.database import SessionLocal; from app.models.order import Order; from app.models.task import Task
from app.models.customer import Customer; from app.services.ai_agents import agents
import json
t_dir=Path(__file__).parent.parent/"templates"; env=Environment(loader=FileSystemLoader(str(t_dir)),auto_reload=True)
router=APIRouter()
def _uid(r): return r.session.get("user_id")
def _render(n,ctx={}): return HTMLResponse(env.get_template(n).render(**ctx))

@router.get("/orders",response_class=HTMLResponse)
async def orders_page(request:Request):
    uid=_uid(request)
    if not uid: return RedirectResponse("/")
    db=SessionLocal()
    try:
        os=db.query(Order).filter_by(user_id=uid).order_by(Order.created_at.desc()).all()
        cs=db.query(Customer).filter_by(user_id=uid).all()
        return _render("orders.html",{"request":request,"orders":os,"customers":cs,"user":uid})
    finally: db.close()

@router.post("/orders/create")
async def create_order(request:Request,title:str=Form(...),amount:float=Form(0),deadline:str=Form(""),customer_id:int=Form(0)):
    uid=_uid(request)
    if not uid: return RedirectResponse("/")
    db=SessionLocal()
    try: db.add(Order(user_id=uid,title=title,amount=amount,deadline=deadline,customer_id=customer_id)); db.commit()
    finally: db.close()
    return RedirectResponse("/orders",303)

@router.post("/orders/{oid}/edit")
async def edit_order(request:Request,oid:int,title:str=Form(...),amount:float=Form(0),deadline:str=Form(""),status:str=Form("待交付")):
    uid=_uid(request)
    if not uid: return RedirectResponse("/")
    db=SessionLocal()
    try:
        o=db.query(Order).filter_by(id=oid,user_id=uid).first()
        if o: o.title=title; o.amount=amount; o.deadline=deadline; o.status=status; db.commit()
    finally: db.close()
    return RedirectResponse("/orders",303)

@router.get("/orders/{oid}/delete")
async def delete_order(request:Request,oid:int):
    uid=_uid(request)
    if not uid: return RedirectResponse("/")
    db=SessionLocal()
    try:
        o=db.query(Order).filter_by(id=oid,user_id=uid).first()
        if o: db.query(Task).filter_by(order_id=oid).delete(); db.delete(o); db.commit()
    finally: db.close()
    return RedirectResponse("/orders",303)

@router.get("/orders/{oid}/tasks")
async def ai_tasks(request:Request,oid:int):
    uid=_uid(request)
    if not uid: return RedirectResponse("/")
    db=SessionLocal()
    try:
        o=db.query(Order).filter_by(id=oid,user_id=uid).first()
        if not o: return HTMLResponse("订单不存在")
        result=agents.delivery_manager(o.title,o.amount,o.deadline or "一周内","按客户要求完成")
        try:
            tasks=json.loads(result.strip().strip("```json").strip("```"))
            for t in tasks: db.add(Task(order_id=oid,title=t.get("title",""),description=t.get("desc","")))
            db.commit()
        except:
            db.add(Task(order_id=oid,title="完成交付",description=result[:200])); db.commit()
        ts=db.query(Task).filter_by(order_id=oid).all()
        return _render("order_tasks.html",{"request":request,"order":o,"tasks":ts,"user":uid})
    finally: db.close()

@router.post("/tasks/{tid}/toggle")
async def toggle_task(request:Request,tid:int):
    uid=_uid(request)
    if not uid: return RedirectResponse("/")
    db=SessionLocal()
    try:
        t=db.query(Task).filter_by(id=tid).first()
        if t: t.status="已完成" if t.status=="待完成" else "待完成"; db.commit()
        return RedirectResponse(request.headers.get("referer","/orders"),303)
    finally: db.close()

@router.get("/tasks/{tid}/delete")
async def delete_task(request:Request,tid:int):
    uid=_uid(request)
    if not uid: return RedirectResponse("/")
    db=SessionLocal()
    try:
        t=db.query(Task).filter_by(id=tid).first()
        if t: db.delete(t); db.commit()
    finally: db.close()
    return RedirectResponse(request.headers.get("referer","/orders"),303)
