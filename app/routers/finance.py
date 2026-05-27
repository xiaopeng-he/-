from fastapi import APIRouter,Request,Form; from fastapi.responses import HTMLResponse,RedirectResponse
from jinja2 import Environment,FileSystemLoader; from pathlib import Path
from app.models.database import SessionLocal; from app.models.finance import FinanceRecord
from app.models.project import Project; from app.models.customer import Customer; from app.models.order import Order
from app.services.ai_agents import agents
t_dir=Path(__file__).parent.parent/"templates"; env=Environment(loader=FileSystemLoader(str(t_dir)),auto_reload=True)
router=APIRouter()
def _uid(r): return r.session.get("user_id")
def _render(n,ctx={}): return HTMLResponse(env.get_template(n).render(**ctx))

@router.get("/finance",response_class=HTMLResponse)
async def finance_page(request:Request,ftype:str=""):
    uid=_uid(request)
    if not uid: return RedirectResponse("/")
    db=SessionLocal()
    try:
        q=db.query(FinanceRecord).filter_by(user_id=uid)
        if ftype: q=q.filter_by(type=ftype)
        records=q.order_by(FinanceRecord.created_at.desc()).all()
        ps=db.query(Project).filter_by(user_id=uid).all()
        income=sum(r.amount for r in records if r.type=="收入")
        cost=sum(r.amount for r in records if r.type=="支出")
        total_orders=db.query(Order).filter_by(user_id=uid).count()
        total_customers=db.query(Customer).filter_by(user_id=uid).count()
        return _render("finance.html",{"request":request,"records":records,"projects":ps,"income":income,"cost":cost,"profit":income-cost,"total_orders":total_orders,"total_customers":total_customers,"user":uid})
    finally: db.close()

@router.post("/finance/add")
async def add_finance(request:Request,type:str=Form(...),amount:float=Form(...),note:str=Form(""),project_id:int=Form(0)):
    uid=_uid(request)
    if not uid: return RedirectResponse("/")
    db=SessionLocal()
    try:
        db.add(FinanceRecord(user_id=uid,type=type,amount=amount,note=note,project_id=project_id))
        db.commit()
    finally: db.close()
    return RedirectResponse("/finance",303)

@router.get("/finance/export")
async def export_finance(request:Request):
    uid=_uid(request)
    if not uid: return RedirectResponse("/")
    from fastapi.responses import StreamingResponse; import csv, io
    db=SessionLocal()
    try:
        records=db.query(FinanceRecord).filter_by(user_id=uid).order_by(FinanceRecord.created_at.desc()).all()
        output=io.StringIO(); w=csv.writer(output)
        w.writerow(["类型","金额","备注","时间"])
        for r in records: w.writerow([r.type,r.amount,r.note or "",str(r.created_at or "")])
        output.seek(0)
        return StreamingResponse(output,media_type="text/csv",headers={"Content-Disposition":"attachment;filename=finance_export.csv"})
    finally: db.close()

@router.get("/finance/review")
async def ai_review(request:Request):
    uid=_uid(request)
    if not uid: return RedirectResponse("/")
    db=SessionLocal()
    try:
        records=db.query(FinanceRecord).filter_by(user_id=uid).all()
        income=sum(r.amount for r in records if r.type=="收入")
        cost=sum(r.amount for r in records if r.type=="支出")
        orders=db.query(Order).filter_by(user_id=uid).count()
        customers=db.query(Customer).filter_by(user_id=uid).count()
        review=agents.finance_analyst(income,cost,orders,int(orders/max(customers,1)*100),10,"各渠道")
        return HTMLResponse(f"<div style='padding:20px;line-height:2;white-space:pre-wrap;font-size:14px;max-width:700px;margin:0 auto'><h2>经营复盘</h2><p>收入: {income}元 | 成本: {cost}元 | 利润: {income-cost}元</p><pre style='white-space:pre-wrap;font-family:inherit'>{review}</pre><br><a href='/finance'>← 返回财务中心</a></div>")
    finally: db.close()
