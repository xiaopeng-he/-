"""SoloPilot 启动脚本 — 自动检查依赖"""
import sys, os

# 检查关键依赖
missing = []
for mod in ["uvicorn","fastapi","sqlalchemy","jinja2","openai","itsdangerous"]:
    try: __import__(mod)
    except ImportError: missing.append(mod)

if missing:
    print("缺少依赖包，请运行:")
    print(f"  pip install {' '.join(missing)}")
    print("或使用 conda 环境:")
    print("  conda run -n daily_stock_analysis python run.py")
    sys.exit(1)

os.chdir(os.path.dirname(os.path.abspath(__file__)))
import uvicorn
from app.config import config
print(f"SoloPilot 启动: http://{config.HOST}:{config.PORT}")
uvicorn.run("app.main:app", host=config.HOST, port=config.PORT, reload=True)
