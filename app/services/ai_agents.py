"""6个AI智能体——战略/产品/运营/销售/交付/财务，调用结果自动存入历史"""
import json, logging
from app.config import config
logger=logging.getLogger(__name__)

def _save_ai(user_id,agent_type,input_text,output_text):
    try:
        from app.models.database import SessionLocal; from app.models.ai_output import AIOutput
        db=SessionLocal(); db.add(AIOutput(user_id=user_id,agent_type=agent_type,input_text=input_text[:500],output_text=output_text[:2000])); db.commit(); db.close()
    except Exception as e: logger.warning(f"AI save failed: {e}")

class AIAgents:
    def __init__(self):
        self._client=None; self._uid="anonymous"
    def set_user(self,uid): self._uid=uid
    @property
    def client(self):
        if self._client is None:
            from openai import OpenAI
            self._client=OpenAI(api_key=config.DEEPSEEK_API_KEY,base_url=config.DEEPSEEK_BASE_URL)
        return self._client

    def _call(self,system,user,temp=0.4,max_t=1500):
        agent=system[:20]
        if not config.DEEPSEEK_API_KEY: return "请先配置DEEPSEEK_API_KEY"
        try:
            r=self.client.chat.completions.create(model=config.DEEPSEEK_MODEL,messages=[{"role":"system","content":system},{"role":"user","content":user}],temperature=temp,max_tokens=max_t)
            result=r.choices[0].message.content.strip()
            _save_ai(self._uid,agent,user[:500],result[:2000])
            return result
        except Exception as e:
            err=f"AI调用失败: {str(e)[:100]}"
            _save_ai(self._uid,agent,user[:500],err)
            return err

    # 1. 战略顾问
    def strategist(self,project_name,target_user,resources,goal):
        return self._call("你是创业战略顾问，输出清晰可落地的分析。",
            f"分析项目: {project_name}\n目标用户: {target_user}\n资源: {resources}\n目标: {goal}\n\n请输出: 1)商业模式 2)目标用户画像 3)核心痛点 4)竞争优势 5)风险提示 6)MVP建议。每点80字内，具体可落地。")

    # 2. 产品经理
    def product_manager(self,project_name,target_user,business_model):
        return self._call("你是产品经理，为个人创业者设计产品方案。",
            f"项目: {project_name}\n目标用户: {target_user}\n商业模式: {business_model}\n\n请设计: 1)产品功能列表(5-8项) 2)服务套餐(基础/标准/高级，含价格建议) 3)交付标准 4)用户使用流程 5)迭代方向。每点50字内。")

    # 3. 内容运营
    def content_operator(self,product_desc,target_user,platform,goal):
        return self._call("你是内容运营专家，写真实有吸引力的推广文案。",
            f"产品: {product_desc}\n用户: {target_user}\n平台: {platform}\n目标: {goal}\n\n请生成: 1)吸睛标题(3个) 2)正文(150字) 3)核心卖点(3点) 4)行动引导 5)私信转化话术。语气自然真诚，不浮夸。")

    # 4. 销售助理
    def sales_assistant(self,customer_name,customer_need,product_prices,comm_history):
        return self._call("你是销售助理，帮助个人创业者自然成交。",
            f"客户: {customer_name}\n需求: {customer_need}\n产品报价: {product_prices}\n沟通背景: {comm_history}\n\n请生成: 1)微信回复话术(自然亲切) 2)报价建议 3)成交引导策略 4)下一步跟进动作。语气真实，像朋友推荐而非推销。")

    # 5. 交付经理
    def delivery_manager(self,order_title,order_amount,deadline,requirements):
        return self._call("你是交付经理，把订单拆成可执行任务。",
            f"订单: {order_title}\n金额: {order_amount}元\n截止: {deadline}\n要求: {requirements}\n\n请输出JSON格式任务列表: [{{\"title\":\"任务名\",\"desc\":\"具体做什么\"}}]，5-10个任务，按先后顺序。只输出JSON数组。")

    # 6. 财务分析师
    def finance_analyst(self,month_income,month_cost,order_count,close_rate,time_spent,customer_sources):
        return self._call("你是个人创业财务顾问，分析经营状况。",
            f"本月收入: {month_income}元\n成本: {month_cost}元\n订单数: {order_count}\n成交率: {close_rate}%\n时间投入: {time_spent}小时\n客户来源: {customer_sources}\n\n请分析: 1)业务健康度(盈利/亏损) 2)哪个业务最赚钱 3)哪个渠道客户质量最高 4)3条具体改进建议(每条30字内)")

agents=AIAgents()
