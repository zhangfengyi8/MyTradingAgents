# MyTradingAgents 单仓库项目

这是一个基于现有 `TradingAgents` 引擎构建人工智能投研与资产配置最小可行产品的工作区。

## 仓库结构

```text
MyTradingAgents/
  TradingAgents/   # 底层多 Agent 投研引擎
  backend/         # 产品后端（FastAPI、MySQL、Redis、任务编排）
  frontend/        # 产品前端（Next.js）
  deploy/          # 部署配置（docker-compose、nginx 等）
  doc/             # PRD、架构、技术选型等文档
  app/             # 早期临时原型，后续逐步迁移到 backend/app
```

## 当前方向

- 产品形态：人工智能投研与资产配置最小可行产品
- Agent 引擎：`TradingAgents` 及其内部 `LangGraph` 编排
- 后端技术栈：FastAPI + SQLAlchemy 2 + Alembic + MySQL + Redis
- 前端技术栈：Next.js + Tailwind CSS
- 仓库策略：采用单仓库模式，明确区分产品层与研究引擎层

## 当前进展

- 已完成 PRD、技术选型、架构文档
- 已创建正式单仓库目录：`backend/`、`frontend/`、`deploy/`
- 已将第一版产品层原型迁移到 `backend/app`
- 已跑通前后端 MVP 主链路，可输出结构化资产配置结果
- 已接入真实 `TradingAgents + DeepSeek`
- 已验证真实单票分析链路

## 快速启动

后端：

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\start-backend.ps1
```

前端：

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\start-frontend.ps1
```

联调检查：

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\check-local.ps1
```

更多细节可查看：

- `doc/项目进度清单.md`
- `doc/技术选型方案.md`
- `doc/本地启动说明.md`
