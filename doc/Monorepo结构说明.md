# 单仓库结构说明

## 1. 目标

本文档用于说明当前项目为什么采用单仓库，以及各目录的职责边界，确保后续多智能体并行开发时不会互相踩目录。

## 2. 为什么采用单仓库

当前项目由以下强相关模块组成：

- `TradingAgents`：底层多智能体投研引擎
- `backend`：对外产品后端
- `frontend`：对外产品前端
- `deploy`：部署配置
- `doc`：需求、架构、技术文档

这些模块在 MVP 阶段改动频繁、联动很强，因此单仓库比多仓库更适合当前阶段。

## 3. 顶层目录职责

### `TradingAgents/`

职责：

- 作为底层投研引擎
- 保留其多智能体研究和决策能力
- 尽量少做深度侵入式改造

### `backend/`

职责：

- 提供 FastAPI 服务
- 对接 MySQL / Redis
- 封装 TradingAgents 调用
- 实现资产配置、风险规则、任务状态管理

### `frontend/`

职责：

- 提供 Next.js Web 页面
- 实现输入页、分析中页、结果页
- 对接 backend API

### `deploy/`

职责：

- 放置 docker-compose 和 nginx 配置
- 统一本地和部署环境

### `doc/`

职责：

- 管理 PRD、技术选型、架构设计、排期等文档

## 4. 关于当前根目录 `app/`

根目录当前存在一个临时 `app/` 目录，它是技术选型确定前创建的过渡性产品层原型。

当前约定如下：

- 不再把它视为最终目录结构
- 其中可复用的代码后续迁移到 `backend/app/`
- 后续新增正式实现时优先落在 `backend/` 下

## 5. 多智能体并行开发建议边界

建议的并行拆分：

- 智能体 1：`backend/app/api`、`backend/app/core`、`backend/app/models`
- 智能体 2：`backend/app/services`、`backend/app/schemas`、`backend/app/repositories`
- 智能体 3：`frontend/app`、`frontend/components`、`frontend/services`
- 智能体 4：`deploy/`、`backend/tests`、`frontend/tests`

## 6. 原则

- 产品逻辑优先写到 `backend/` 和 `frontend/`
- `TradingAgents` 作为底层引擎，优先通过封装调用
- 文档永远跟着实现一起更新
- 避免在根目录继续扩散新的临时模块


