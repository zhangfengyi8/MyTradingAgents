# 技术架构设计：AI 投研与资产配置系统 MVP

## 1. 文档目标

本文档用于定义 MVP 的技术实现方案，明确如何基于当前仓库中的 `TradingAgents` 构建一个可对外提供服务的人工智能投研与资产配置系统。

重点回答三个问题：

1. 现有 `TradingAgents` 能复用什么
2. MVP 还需要补哪些系统层能力
3. 前后端如何围绕统一结果协议协同开发

## 2. 当前项目基础能力

结合当前仓库代码，可确认本项目已经具备以下基础能力：

- `TradingAgentsGraph` 作为主编排入口
- Analyst / Researcher / Trader / Risk / 组合管理器 多角色链路
- 基于 LangGraph 的状态流转
- 可配置的 LLM Provider 和模型参数
- 现成的市场、新闻、基本面、技术指标工具节点

关键代码参考：

- [TradingAgents/tradingagents/graph/trading_graph.py](E:\开发\myProject\MyTradingAgents\TradingAgents\tradingagents\graph\trading_graph.py)
- [TradingAgents/tradingagents/agents/trader/trader.py](E:\开发\myProject\MyTradingAgents\TradingAgents\tradingagents\agents\trader\trader.py)
- [TradingAgents/tradingagents/agents/managers/portfolio_manager.py](E:\开发\myProject\MyTradingAgents\TradingAgents\tradingagents\agents\managers\portfolio_manager.py)
- [TradingAgents/tradingagents/default_config.py](E:\开发\myProject\MyTradingAgents\TradingAgents\tradingagents\default_config.py)

## 3. 架构设计原则

MVP 阶段建议坚持以下原则：

- 尽量复用已有多智能体引擎，不重写投研核心
- 在引擎外增加“产品层”和“规则层”
- 让 LLM 输出先结构化，再展示
- 让风控和合规逻辑通过确定性规则补强
- 用有限股票池换取时延、成本和稳定性

## 4. 总体架构

系统建议拆成 5 层：

1. 前端交互层
2. 应用服务层
3. 智能体投研引擎层
4. 配置与风控层
5. 数据与存储层

### 4.1 架构图

```mermaid
flowchart TD
    A["用户输入金额"] --> B["前端页面"]
    B --> C["MVP API 服务"]
    C --> D["股票池服务"]
    C --> E["投研编排服务"]
    E --> F["TradingAgentsGraph"]
    F --> G["分析师团队"]
    F --> H["Researcher Debate"]
    F --> I["交易智能体"]
    F --> J["Risk + 组合管理器"]
    J --> K["评分与配置服务"]
    D --> K
    K --> L["结果结构化服务"]
    L --> M["合规与风控后处理"]
    M --> C
    C --> N["结果页 / 饼图 / 购买清单"]
```

## 5. 模块划分

### 5.1 前端交互层

职责：

- 接收用户输入金额
- 发起分析请求
- 展示分析中的状态
- 展示最终资产配置结果

建议页面：

- 首页
- 分析中页
- 结果页

建议前端输出组件：

- 金额输入框
- 分析进度条
- 资产配置饼图
- 股票推荐卡片
- 购买清单模块
- 风险提示模块

### 5.2 应用服务层

职责：

- 接收前端请求
- 协调股票池、投研引擎、配置逻辑和结果输出
- 对外提供统一 API

建议新增服务：

- `analysis_controller`
- `analysis_service`
- `result_schema_adapter`

### 5.3 智能体投研引擎层

职责：

- 复用现有 `TradingAgentsGraph`
- 对候选股票执行多智能体分析
- 返回研究结论和最终交易建议

当前能力特点：

- 更适合“单标的深度分析”
- 默认输出偏自然语言报告
- 已具备市场、新闻、基本面和风险管理的完整链路

对 MVP 的启示：

- 需要在其外层包一层“多标的批量分析 + 结构化抽取”

### 5.4 配置与风控层

职责：

- 将多标的分析结果转为组合配置
- 执行确定性风控约束
- 生成金额分配和购买顺序

建议新增模块：

- `candidate_selector`
- `portfolio_allocator`
- `risk_rules_engine`
- `compliance_guard`

### 5.5 数据与存储层

职责：

- 提供行情、新闻、基本面数据
- 缓存分析结果
- 存储历史推荐记录

建议新增：

- 分析结果存储表
- 请求任务表
- 股票池配置文件

## 6. 推荐目录规划

结合当前仓库结构，建议在项目根目录新增应用层目录，例如：

```text
app/
  api/
  services/
  schemas/
  allocators/
  guards/
  repositories/
  prompts/
frontend/
doc/
TradingAgents/
```

说明：

- `TradingAgents/` 继续作为底层投研引擎
- `app/` 作为产品化封装层
- `frontend/` 作为页面层

## 7. 核心调用链路设计

### 7.1 主流程

```text
用户输入金额
-> API 创建分析任务
-> 读取固定股票池
-> 对股票池逐只调用 TradingAgentsGraph
-> 解析每只股票的最终决策与理由
-> 做评分与排序
-> 应用风控和仓位约束
-> 生成组合配置与购买清单
-> 返回结构化结果
```

### 7.2 单标的分析流程

```text
Ticker
-> TradingAgentsGraph.propagate(ticker, trade_date)
-> 生成 market/news/fundamentals/sentiment report
-> 进行 bull/bear debate
-> trader 生成投资计划
-> risk debate 给出风险判断
-> portfolio manager 产出最终交易决策
```

## 8. 数据流设计

### 8.1 输入

MVP 建议输入协议：

```json
{
  "investment_amount": 10000,
  "risk_profile": "balanced",
  "investment_horizon": "mid_term",
  "analysis_date": "2026-04-05"
}
```

说明：

- `risk_profile` 和 `investment_horizon` 可在 V0.1 先给默认值
- `analysis_date` 若前端不传，由后端自动补为最近交易日

### 8.2 中间结果

建议对每只股票生成中间结构：

```json
{
  "ticker": "AAPL",
  "raw_final_decision": "Buy ...",
  "score": 82,
  "rating": "buy",
  "confidence": 0.71,
  "risk_level": "medium",
  "summary": "基本面稳定，技术趋势偏强，新闻面中性偏多。"
}
```

### 8.3 输出结果

最终输出给前端的协议建议与 PRD 一致，包含：

- 分析日期
- 用户投资金额
- 市场摘要
- 推荐组合列表
- 现金比例与金额
- 购买指令
- 风险提示

## 9. 候选股票池设计

### 9.1 MVP 建议方案

V0.1 不建议让系统扫描全市场，建议采用白名单股票池。

示例来源：

- 美股核心蓝筹
- 高流动性科技龙头
- 稳定大盘 ETF

优点：

- 降低分析成本
- 降低时延
- 降低低质量标的混入风险

### 9.2 后续扩展方案

- 按行业维护股票池
- 按风险等级维护股票池
- 增加动态股票池筛选器

## 10. 配置算法设计

### 10.1 MVP 目标

将“多只候选股票的分析结论”转成“金额级配置方案”。

### 10.2 MVP 简化算法建议

1. 对候选股票得到基础评分
2. 过滤掉明显负向或高风险标的
3. 取 Top N 作为最终组合
4. 按评分归一化初始权重
5. 应用风险规则修正权重
6. 预留现金仓位
7. 转换为金额和建议顺序

### 10.3 风控规则建议

- 单只股票仓位不超过 40%
- 至少保留 5% 到 15% 现金
- 高风险股票最高权重减半
- 同行业持仓数量限制

## 11. 输出结构化策略

当前 `TradingAgents` 的输出以自然语言为主，因此 MVP 必须增加结构化层。

建议采用两段式：

1. 原始智能体输出
2. 规则抽取 / LLM 结构化抽取后生成统一字段

建议新增 `result_schema_adapter`，负责：

- 抽取评级
- 抽取推荐理由
- 生成风险标签
- 生成可展示摘要

## 12. API 设计建议

### 12.1 创建分析任务

`POST /api/v1/analysis`

请求体：

```json
{
  "investment_amount": 10000
}
```

返回：

```json
{
  "task_id": "task_001",
  "status": "processing"
}
```

### 12.2 查询分析结果

`GET /api/v1/analysis/{task_id}`

返回：

```json
{
  "task_id": "task_001",
  "status": "completed",
  "result": {
    "analysis_date": "2026-04-05",
    "investment_amount": 10000,
    "recommended_portfolio": []
  }
}
```

### 12.3 查询历史记录

`GET /api/v1/history`

此接口可在 V0.2 再补。

## 13. 任务执行模型

由于多智能体分析耗时较长，不建议用纯同步阻塞式请求。

MVP 推荐：

- 创建任务接口异步返回 `task_id`
- 后端后台执行分析
- 前端轮询任务状态

状态定义建议：

- `pending`
- `running`
- `completed`
- `failed`
- `degraded_completed`

## 14. 缓存与性能策略

### 14.1 缓存建议

- 同一交易日同一股票分析结果可短时缓存
- 技术指标和新闻数据可缓存
- 股票池配置可本地文件缓存

### 14.2 性能优化建议

- 限制 V0.1 股票池规模
- 优先并发分析多标的
- 对失败标的允许跳过并降级返回

## 15. 错误处理与降级

### 15.1 常见异常

- 新闻数据缺失
- 个别股票分析超时
- LLM 返回格式不稳定
- 数据供应商偶发失败

### 15.2 降级策略

- 新闻失败时退化为技术面 + 基本面
- 个别标的失败时跳过并继续剩余分析
- 无法生成优质组合时返回“谨慎观望”
- 输出解析失败时返回最小可读结果

## 16. 合规与安全设计

### 16.1 文案保护

建议对最终输出进行统一审查，过滤以下内容：

- 保本承诺
- 保证收益
- 绝对化推荐

### 16.2 金额保护

- 对超大金额输入设置二次确认
- 对异常金额设置提示

### 16.3 日志与审计

- 记录任务输入
- 记录原始 Agent 输出
- 记录最终返回结果

方便后续排查推荐异常。

## 17. 推荐技术分工

### 后端

- 封装 API 和任务机制
- 封装 `TradingAgents` 调用服务
- 实现评分器、配置器和结果适配器

### 前端

- 实现输入、进度、结果三页
- 渲染图表和购买清单
- 轮询任务状态

### AI 工程

- 优化输出模板
- 设计结构化抽取规则
- 设计小白解释层与风控文案

## 18. 第一阶段建议实现顺序

1. 定义结果 Schema
2. 固定股票池
3. 跑通单标的分析封装
4. 跑通多标的批量分析
5. 实现评分和配置
6. 输出 JSON
7. 前端渲染结果页
8. 增加异常处理和风控兜底

## 19. 技术负责人视角的关键判断

- 当前 `TradingAgents` 更像研究引擎，不是终端产品服务
- MVP 成功的关键不在于重写 Agent，而在于把 Agent 结果产品化、结构化、可解释化
- 最需要新增的不是“更多智能体”，而是“组合分配层、规则层和结果层”

## 20. 结论

本项目非常适合孵化一个 AI 投研与资产配置 MVP，因为多智能体投研主链路已经存在。接下来的核心工作，不是从零构建分析引擎，而是围绕 `TradingAgents` 增加产品化封装：

- 向上接用户输入和前端页面
- 向中做候选池、评分、配置和结构化输出
- 向下补风控、缓存、降级和合规能力

只要控制好股票池范围和输出格式，这个 MVP 完全可以在现有基础上较快落地。



