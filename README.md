# SoloPilot — 一人公司 AI 作战系统

> 让一个人具备小型创业团队的经营能力。  
> 通过 6 个 AI 智能体模拟创业团队不同岗位，覆盖从项目规划到经营复盘的完整商业闭环。

## 项目背景

许多大学生和自由职业者有创业想法，但在实际开展业务时面临：

- **不会规划** — 不知道项目面向谁、怎么设计产品
- **不会获客** — 不知道怎么通过小红书、朋友圈、社群等渠道吸引客户
- **不会销售** — 报价、沟通、成交过程不规范
- **不会交付** — 接单后任务混乱、进度拖延
- **不会复盘** — 不知道哪些赚钱、哪些客户值得维护

SoloPilot 通过多 AI 智能体协同工作，帮助个人以极低成本完成小型公司的核心经营流程。

## 核心设计理念

普通 AI 工具：**用户提问 → AI 回答**

SoloPilot：**用户设定目标 → AI 拆解任务 → AI 协助执行 → 系统记录数据 → AI 复盘优化**

系统将创业过程拆解为战略、产品、运营、销售、交付、财务 6 个岗位，由不同 AI 智能体分别完成。

## 6 个 AI 智能体

| 角色 | 职责 | 输出 |
|------|------|------|
| 🎯 战略顾问 | 分析项目方向与商业模式 | 商业模式、用户画像、竞争分析、MVP 建议 |
| 📦 产品经理 | 设计产品与定价 | 功能列表、服务套餐（含价格）、交付标准 |
| ✍️ 内容运营 | 生成获客内容 | 小红书/朋友圈/公众号/短视频/社群文案 |
| 💬 销售助理 | 协助客户沟通与成交 | 微信回复话术、报价建议、成交引导 |
| 📋 交付经理 | 拆解订单任务 | JSON 任务清单、交付流程 |
| 📊 财务分析师 | 分析与复盘 | 利润分析、业务复盘、优化建议 |

## 完整商业闭环

```
项目定位 → 产品设计 → 内容获客 → 客户跟进 → 成交下单 → 订单交付 → 财务记录 → 经营复盘 → 优化增长
```

## 技术架构

| 层面 | 技术选型 |
|------|----------|
| 后端框架 | FastAPI |
| 前端 | Jinja2 模板 + HTMX |
| 数据库 | SQLite + SQLAlchemy ORM |
| AI 引擎 | DeepSeek API（OpenAI 兼容） |
| 会话管理 | Starlette SessionMiddleware |
| 密码安全 | SHA256 哈希存储 |

## 数据库设计（8 张表）

| 表名 | 说明 |
|------|------|
| `users` | 用户账号（密码 SHA256 加密） |
| `projects` | 业务项目（名称、目标用户、价格套餐） |
| `customers` | 客户信息（来源、需求、状态） |
| `orders` | 订单（标题、金额、截止时间） |
| `tasks` | 交付任务（AI 自动拆解） |
| `finance_records` | 收支记录 |
| `ai_outputs` | AI 调用历史 |
| `saved_contents` | 内容库（推广文案保存复用） |

## 快速开始

### 环境要求

- Python 3.10+
- DeepSeek API Key（[platform.deepseek.com](https://platform.deepseek.com) 免费注册）

### 安装与启动

```bash
# 1. 克隆项目
git clone https://github.com/xiaopeng-he/SoloPilot.git
cd SoloPilot

# 2. 安装依赖
pip install -r requirements.txt

# 3. 配置 API Key
cp .env.example .env
# 编辑 .env，填入 DEEPSEEK_API_KEY=sk-xxxxxxxx

# 4. 启动
python run.py
```

浏览器打开 `http://localhost:8010`

### 使用 conda 环境

```bash
conda run -n daily_stock_analysis python run.py
```

## 功能模块（42 个 API 端点）

| 模块 | 路由 | 功能 |
|------|------|------|
| 驾驶舱 | `/dashboard` | 业务全景：收入/利润/客户/待办/AI 建议/柱状图/来源分布 |
| 项目中心 | `/projects` | 创建项目、AI 战略分析、AI 产品方案、项目详情统计 |
| AI 员工 | `/agents` | 6 个智能体独立调用 |
| 客户中心 | `/customers` | 客户 CRUD、状态管理、搜索筛选、AI 回复话术 |
| 订单交付 | `/orders` | 订单 CRUD、AI 任务拆解、任务勾选 |
| 内容获客 | `/content` | AI 生成多平台文案、内容库保存复用 |
| 财务复盘 | `/finance` | 收支记录、AI 复盘、CSV 导出 |
| 知识库 | `/knowledge` | 文件上传供 AI 参考 |
| 个人中心 | `/profile` | 用户数据统计 |

## 使用教程

完整教程见 [TUTORIAL.md](TUTORIAL.md)

典型工作流：

```
创建项目 → AI 分析商业前景 → 设计产品套餐 → AI 生成推广文案 → 发布获客
→ 添加咨询客户 → AI 生成回复话术 → 客户成交 → 创建订单 → AI 拆解任务
→ 完成交付 → 记录收入 → AI 经营复盘
```

## 项目结构

```
├── run.py                     # 启动入口
├── .env.example               # 配置模板
├── requirements.txt           # Python 依赖
├── TUTORIAL.md                # 完整使用教程
├── app/
│   ├── main.py                # FastAPI 应用入口
│   ├── config.py              # 配置管理
│   ├── models/                # 8 个数据模型
│   ├── routers/               # 9 个路由模块
│   ├── services/              # AI 智能体引擎
│   ├── templates/             # 14 个页面模板
│   └── static/                # 静态资源
└── data/                      # SQLite 数据库 + 知识库文件
```

## 安全声明

- 密码使用 SHA256 单向哈希存储，不可逆向还原
- API Key 通过 `.env` 文件管理，已加入 `.gitignore`
- 所有 AI 结论仅供参考，不构成投资或经营建议
- 系统不会自动执行任何交易或对外发送消息

## License

本项目基于 MIT License 开源，详见 [LICENSE](LICENSE)

---

**让一个人也能像公司一样经营。**
