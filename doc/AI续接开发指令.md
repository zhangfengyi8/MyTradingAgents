# AI 续接开发指令

请先阅读以下文件再继续开发：

1. `doc/项目进度清单.md`
2. `doc/技术选型方案.md`
3. `doc/本地启动说明.md`
4. `backend/README.md`

然后继续推进当前重点：

- 在真实 `TradingAgents + DeepSeek` 已跑通的基础上，继续优化批量任务耗时
- 将当前后台线程异步任务升级为更稳的 worker / queue / retry 模式
- 扩大后端异常分支测试与前端页面测试覆盖
- 继续增强结果页解释能力与风险说明

如果批量链路进一步稳定，再继续：

- 继续扩充真实行情 / 新闻数据源
- 设计 worker / queue / retry / timeout 策略

注意：

- 当前后端应优先使用 `E:\Program Files (x86)\anaconda3\envs\tradingagents64\python.exe`
- 前端使用 `pnpm`
- 不要重复做技术选型，按现有文档继续推进
- 后端现在固定从 `backend/.env` 读取配置
- 默认 `8000` 端口后端已验证连库成功
- 前端 `pnpm build` 已通过
- `/api/v1/analysis/tasks` 当前已是真异步接口，返回 `pending`，并可查询 `stage / progress / status_message`
- 当前自动化测试状态：后端 `4 passed`，前端 `5 passed`
- 真实 provider 已切到 `deepseek`
- 本地 `TradingAgents` 已支持 `deepseek-chat` / `deepseek-reasoner`
- Yahoo Finance 被限流时，历史行情已自动切到 `AkShare` 并写入本地缓存
