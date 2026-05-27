"""AI员工中心 & 知识库路由"""
from fastapi import APIRouter,Request,Form,UploadFile,File; from fastapi.responses import HTMLResponse,RedirectResponse
from jinja2 import Environment,FileSystemLoader; from pathlib import Path
from app.models.database import SessionLocal; from app.models.project import Project
from app.services.ai_agents import agents
import os, json, time

t_dir=Path(__file__).parent.parent/"templates"; env=Environment(loader=FileSystemLoader(str(t_dir)),auto_reload=True)
router=APIRouter()
def _uid(r): return r.session.get("user_id")
def _render(n,ctx={}): return HTMLResponse(env.get_template(n).render(**ctx))

# ── AI员工中心 ──
@router.get("/agents",response_class=HTMLResponse)
async def agents_page(request:Request):
    uid=_uid(request)
    if not uid: return RedirectResponse("/")
    db=SessionLocal()
    try:
        ps=db.query(Project).filter_by(user_id=uid).all()
        return _render("agents.html",{"request":request,"projects":ps,"user":uid})
    finally: db.close()

@router.post("/agents/call")
async def call_agent(request:Request,agent:str=Form(...),project_id:int=Form(0),extra:str=Form("")):
    uid=_uid(request)
    if not uid: return RedirectResponse("/")
    db=SessionLocal()
    try:
        p=db.query(Project).filter_by(id=project_id,user_id=uid).first() if project_id else None
        pname=p.name if p else "个人项目"
        ptarget=p.target_user if p else "有需求的用户"

        results={
            "strategist": agents.strategist(pname,ptarget,"个人创业","月成交20单"),
            "product": agents.product_manager(pname,ptarget,"个人服务"),
            "content": agents.content_operator(p.description or pname if p else "专业服务",ptarget,extra or "小红书","获取客户咨询"),
            "sales": agents.sales_assistant("潜在客户","未说明",extra or "基础版29元/标准版59元/高级版99元","新客户初次沟通"),
            "delivery": agents.delivery_manager(pname+"订单",99,"一周内",extra or "按客户要求完成"),
            "finance": agents.finance_analyst(extra or "1000",extra or "200","5","60","10","各渠道"),
        }
        result=results.get(agent,"请选择AI员工")
        names={"strategist":"战略顾问","product":"产品经理","content":"内容运营","sales":"销售助理","delivery":"交付经理","finance":"财务分析师"}
        return _render("agent_result.html",{"request":request,"agent_name":names.get(agent,""),"result":result,"user":uid})
    finally: db.close()

# ── 知识库 ──
KB_DIR=Path(__file__).parent.parent.parent/"data"/"knowledge"
KB_DIR.mkdir(parents=True,exist_ok=True)

@router.get("/knowledge",response_class=HTMLResponse)
async def knowledge_page(request:Request):
    uid=_uid(request)
    if not uid: return RedirectResponse("/")
    files=[]
    user_dir=KB_DIR/uid
    user_dir.mkdir(parents=True,exist_ok=True)
    for f in user_dir.glob("*.txt"):
        files.append({"name":f.name,"size":f.stat().st_size,"time":time.strftime("%m-%d %H:%M",time.localtime(f.stat().st_mtime))})
    return _render("knowledge.html",{"request":request,"files":files,"user":uid})

@router.post("/knowledge/upload")
async def upload_knowledge(request:Request,file:UploadFile=File(...),note:str=Form("")):
    uid=_uid(request)
    if not uid: return RedirectResponse("/")
    user_dir=KB_DIR/uid; user_dir.mkdir(parents=True,exist_ok=True)
    content=await file.read()
    fname=file.filename or f"doc_{int(time.time())}.txt"
    (user_dir/fname).write_bytes(content)
    if note: (user_dir/f"{fname}.note").write_text(note,encoding="utf-8")
    return RedirectResponse("/knowledge",303)
