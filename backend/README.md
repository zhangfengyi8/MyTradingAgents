# 后端目录

此目录用于承载正式的产品后端实现。

## 规划职责

- FastAPI 应用入口
- REST API 接口
- Pydantic 请求与响应结构
- SQLAlchemy 模型与仓储层
- `TradingAgents` 集成服务
- 资产配置与风控服务
- 后台任务工作进程

## 目标结构

```text
backend/
  app/
    api/
    core/
    db/
    models/
    repositories/
    schemas/
    services/
    workers/
  alembic/
  requirements/
  tests/
```

## 当前已具备

- FastAPI 入口与分析 API 骨架
- SQLAlchemy / MySQL / Redis 配置入口
- Alembic 初始化文件与首个迁移样例
- `analysis_runs` 任务模型与仓储骨架
- 基于 `TradingAgents` 的最小分析服务闭环
- 真实 `TradingAgents + DeepSeek` 接入
- Yahoo Finance 限流后的真实行情兜底：`AkShare` + 本地缓存

## 本地启动方向

依赖安装完成后，建议从 `backend/` 目录执行：

```powershell
& "E:\Program Files (x86)\anaconda3\envs\tradingagents64\python.exe" -m pip install -r requirements\base.txt
& "E:\Program Files (x86)\anaconda3\envs\tradingagents64\python.exe" -m alembic upgrade head
& "E:\Program Files (x86)\anaconda3\envs\tradingagents64\python.exe" -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8001
```

数据库与模型配置可参考 `backend/.env.example`。

真实模式关键环境变量：

- `ANALYSIS_ENGINE_MODE=tradingagents`
- `TRADINGAGENTS_LLM_PROVIDER=deepseek`
- `TRADINGAGENTS_BACKEND_URL=https://api.deepseek.com/v1`
- `TRADINGAGENTS_DEEP_THINK_LLM=deepseek-reasoner`
- `TRADINGAGENTS_QUICK_THINK_LLM=deepseek-chat`
- `DEEPSEEK_API_KEY=...`
