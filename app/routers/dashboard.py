from fastapi import APIRouter,Request; from fastapi.responses import HTMLResponse,RedirectResponse
from jinja2 import Environment,FileSystemLoader; from pathlib import Path
from app.models.database import SessionLocal; from app.models.project import Project
from app.models.customer import Customer; from app.models.order import Order
from app.models.finance import FinanceRecord; from app.models.ai_output import AIOutput
from app.services.ai_agents import agents
t_dir=Path(__file__).parent.parent/"templates"; env=Environment(loader=FileSystemLoader(str(t_dir)),auto_reload=True)
router=APIRouter()
def _uid(r): return r.session.get("user_id")
def _render(n,ctx={}): return HTMLResponse(env.get_template(n).render(**ctx))

@router.get("/dashboard",response_class=HTMLResponse)
async def dashboard(request:Request):
    uid=_uid(request)
    if not uid: return RedirectResponse("/")
    db=SessionLocal()
    try:
        p_count=db.query(Project).filter_by(user_id=uid).count()
        c_count=db.query(Customer).filter_by(user_id=uid).count()
        pending=db.query(Order).filter_by(user_id=uid).filter(Order.status!="已完成").count()
        records=db.query(FinanceRecord).filter_by(user_id=uid).all()
        income=sum(r.amount for r in records if r.type=="收入")
        cost=sum(r.amount for r in records if r.type=="支出")
        total_orders=db.query(Order).filter_by(user_id=uid).count()
        close_rate=int(pending/max(c_count,1)*100)

        # 客户来源统计
        customers=db.query(Customer).filter_by(user_id=uid).all()
        sources={}
        for c in customers:
            src=c.source or "其他"; sources[src]=sources.get(src,0)+1
        source_labels=list(sources.keys())[:5]
        source_vals=[sources[k] for k in source_labels]

        # 最近AI输出
        recent_ai=db.query(AIOutput).filter_by(user_id=uid).order_by(AIOutput.created_at.desc()).limit(3).all()

        # 活跃客户(待跟进)
        active_customers=db.query(Customer).filter_by(user_id=uid).filter(Customer.status.in_(["新线索","已沟通","已报价"])).all()
        tips=[f"跟进: {c.name}({c.status})" for c in active_customers[:5]]
        if not tips: tips=["创建你的第一个项目","添加一个潜在客户","生成推广内容开始获客"]

        # AI 建议 (基于真实数据)
        if income>0:
            advice=agents.finance_analyst(income,cost,total_orders,close_rate,0,",".join(source_labels[:3]))
            advice=advice[:300]
        else:
            advice="你还没有收入记录。建议：1)创建项目 2)生成推广内容 3)添加第一个客户 4)成交后记录收入。一步一步来!"

        # 月度趋势 (简化柱状图数据)
        months=["本月"]; vals=[income]

        return _render("dashboard.html",{"request":request,"user":uid,"projects":p_count,"customers":c_count,
            "pending_orders":pending,"income":income,"cost":cost,"profit":income-cost,
            "today_tasks":tips,"advice":advice,"total_orders":total_orders,"close_rate":close_rate,
            "source_labels":source_labels,"source_vals":source_vals,"recent_ai":recent_ai,
            "months":months,"vals":vals})
    finally: db.close()

@router.get("/profile",response_class=HTMLResponse)
async def profile_page(request:Request):
    uid=_uid(request)
    if not uid: return RedirectResponse("/")
    db=SessionLocal()
    try:
        p_count=db.query(Project).filter_by(user_id=uid).count()
        c_count=db.query(Customer).filter_by(user_id=uid).count()
        o_count=db.query(Order).filter_by(user_id=uid).count()
        ai_count=db.query(AIOutput).filter_by(user_id=uid).count()
        records=db.query(FinanceRecord).filter_by(user_id=uid).all()
        income=sum(r.amount for r in records if r.type=="收入")
        return _render("profile.html",{"request":request,"user":uid,"projects":p_count,"customers":c_count,"orders":o_count,"ai_calls":ai_count,"income":income})
    finally: db.close()
