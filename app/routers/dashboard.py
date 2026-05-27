from fastapi import APIRouter,Request; from fastapi.responses import HTMLResponse,RedirectResponse
from jinja2 import Environment,FileSystemLoader; from pathlib import Path
from app.models.database import SessionLocal
from app.models.project import Project; from app.models.customer import Customer
from app.models.order import Order; from app.models.finance import FinanceRecord
t_dir=Path(__file__).parent.parent/"templates"; env=Environment(loader=FileSystemLoader(str(t_dir)),auto_reload=True)
router=APIRouter()

def _uid(r:Request): return r.session.get("user_id")
def _render(name,ctx={}): return HTMLResponse(env.get_template(name).render(**ctx))

@router.get("/dashboard",response_class=HTMLResponse)
async def dashboard(request:Request):
    uid=_uid(request)
    if not uid: return RedirectResponse("/")
    db=SessionLocal()
    try:
        projects=db.query(Project).filter_by(user_id=uid).count()
        customers=db.query(Customer).filter_by(user_id=uid).count()
        orders=db.query(Order).filter_by(user_id=uid,status="待交付").count()
        today_orders=db.query(Order).filter_by(user_id=uid).count()
        records=db.query(FinanceRecord).filter_by(user_id=uid,type="收入").all()
        income=sum(r.amount for r in records)
        costs=db.query(FinanceRecord).filter_by(user_id=uid,type="支出").all()
        cost_total=sum(c.amount for c in costs)
        # 今日待办
        pending_customers=db.query(Customer).filter_by(user_id=uid).filter(Customer.status.in_(["新线索","已报价"])).all()
        today_tasks=[f"跟进客户: {c.name}({c.status})" for c in pending_customers[:3]]
        if orders>0: today_tasks.append(f"待交付订单: {orders}个")
        from app.services.ai_agents import agents
        advice=agents.finance_analyst(income,cost_total,today_orders,0 if not customers else int(orders/customers*100),0,"")
        if "AI调用失败" in advice: advice="今日优先跟进已报价客户，同时发布新的推广内容。"
        return _render("dashboard.html",{"request":request,"user":uid,"projects":projects,"customers":customers,
            "pending_orders":orders,"income":income,"cost":cost_total,"profit":income-cost_total,
            "today_tasks":today_tasks,"advice":advice[:200]})
    finally: db.close()
