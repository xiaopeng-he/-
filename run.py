"""SoloPilot 启动脚本"""
import os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.getcwd())

import uvicorn
from app.config import config
print(f"\n  SoloPilot 一人公司AI作战系统")
print(f"  地址: http://{config.HOST}:{config.PORT}")
print(f"  DeepSeek: {'已配置' if config.DEEPSEEK_API_KEY else '未配置'}\n")
uvicorn.run("app.main:app", host=config.HOST, port=config.PORT, reload=True)
