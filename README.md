# SoloPilot 一人公司 AI 作战系统

面向大学生创业者、自由职业者和轻资产创业人群的 AI 经营辅助平台。

## 核心理念

**让一个人具备小型创业团队的经营能力。**

通过 6 个 AI 智能体模拟创业团队的不同岗位角色，帮助用户完成：项目规划 → 产品设计 → 内容获客 → 客户跟进 → 订单交付 → 经营复盘 的完整闭环。

## 技术栈

| 层面 | 技术 |
|------|------|
| 后端 | FastAPI + SQLAlchemy + SQLite |
| 前端 | Jinja2 模板 + HTMX |
| AI | DeepSeek API (6个专业智能体) |
| 会话 | Starlette SessionMiddleware |

## 快速启动

```bash
# 1. 安装依赖
pip install fastapi uvicorn sqlalchemy jinja2 python-dotenv openai itsdangerous python-multipart

# 2. 配置 API Key
cp .env.example .env
# 编辑 .env，填入 DEEPSEEK_API_KEY

# 3. 启动
python run.py
# http://localhost:8009
```

## 功能模块 (30 API)

| 模块 | 功能 |
|------|------|
| 驾驶舱 | 项目数/客户/订单/收入/利润统计 + AI建议 |
| 项目中心 | 创建项目 + AI战略分析 + AI产品方案 |
| AI员工中心 | 6个AI智能体独立调用 |
| 客户中心 | 客户管理 + AI回复话术 |
| 订单交付 | 订单管理 + AI任务拆解 |
| 内容获客 | AI生成推广文案(多平台) |
| 财务复盘 | 收支记录 + AI经营分析 |
| 知识库 | 上传资料供AI参考 |

## 6个AI智能体

| 角色 | 职责 |
|------|------|
| 🎯 战略顾问 | 商业模式/用户画像/竞争分析/MVP建议 |
| 📦 产品经理 | 功能设计/套餐定价/交付标准 |
| ✍️ 内容运营 | 小红书/朋友圈/公众号/短视频文案 |
| 💬 销售助理 | 客户回复话术/报价建议/成交引导 |
| 📋 交付经理 | 订单任务拆解/时间安排 |
| 📊 财务分析师 | 利润分析/业务复盘/优化建议 |

## License

MIT
