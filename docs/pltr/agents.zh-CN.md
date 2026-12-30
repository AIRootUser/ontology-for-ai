# 4 · 把哪些工作交给 AIP Agent？

[English](agents.md) · [专题目录](README.zh-CN.md) · [上一节](actions.zh-CN.md) · [下一节 · 实验](lab.zh-CN.md)

同一个销售，先问“合同允许拆单吗”，又问“那就给我备六件”。第一问只要查条款。第二问还要确认当前订单、仓库、库存和操作权限。**多读几页合同也回答不了仓库这一秒还剩几件。**

## 先挑需要的能力

| 手头的任务 | 在官方文档里找什么 | 本案的选择 |
| --- | --- | --- |
| 从邮件里提取客户说的交付窗口 | [AIP Logic](https://www.palantir.com/docs/foundry/logic/overview/) 可以搭建、测试、发布使用大模型的函数 | 返回时间、原句和待核对标记，交给人确认。邮件不能直接覆盖已生效条款。 |
| 找到支持回答的文档片段和关联对象 | [Ontology-augmented generation](https://www.palantir.com/docs/foundry/ontology/ontology-augmented-generation/) 讨论怎样挑选上下文 | 先限定客户、项目和可见版本，再搜索其中的拆单条款。相似度高的旧合同也会误导人。 |
| 根据问题选择查合同、查库存或起草 | [Agent Stack](https://www.palantir.com/docs/foundry/aip/agent-stack/) 用会话、上下文和事件组织多步工作，[Agent Builder](https://www.palantir.com/docs/foundry/agent-builder/overview/) 可视化配置 | 给会话绑定订单行，限制可以调用的工具。官方将 Builder 标为 Beta，租户可用性会不同。 |
| 预测下周到货延迟 | [Models in the Ontology](https://www.palantir.com/docs/foundry/ontology/models/) 介绍批量预测和用函数调用已部署模型 | 把预测时间与已入库实物分开。到货概率再高也不能加入今天的可用量。 |

旧教程里的 AIP Agent Studio 现在叫 [AIP Chatbot Studio](https://www.palantir.com/docs/foundry/chatbot-studio/overview/)。按任务找产品文档，不要把旧界面里的步骤照搬到 Agent Builder。

## 设计一次会话

读[官方 Builder 概念](https://www.palantir.com/docs/foundry/agent-builder/core-concepts/)时，可以在纸上填这四项。

1. **输入**　业务应用传入用户选中的订单行，服务端从登录会话取得身份并校验范围。用户文本中出现另一个订单号，不能自行切换授权对象。
2. **预计算变量**　只取必要的可见字段。文档提醒，放在预计算变量里的动作即使没被引用，也会在会话启动时执行。Preview 中会执行但不应用本体编辑。别把“预留库存”放在初始化步骤。
3. **工具**　平台允许工具查询对象、调用函数或应用动作。本例进一步收窄权限，让规划器每轮只选择一个工具名。工具参数由宿主按已核对的状态生成。
4. **结束条件**　条款问题读完合同就结束。数量问题交付带证据的解释。草案请求只返回待审明细或转人工原因。对客户使用“已预留”需要额外的仓库回执。

### 对照能运行的工具循环

[agent.py](../../examples/fulfillment/agent.py) 中 `options` 列出当前选择，`run_agent` 再检查顺序与权限。默认的 `offline` 是固定策略。换成[本地模型](../zh-CN/book/20-agent.md)后，同一套宿主校验仍在。

| 用户意图 | 允许走的典型路径 | 检查返回内容 |
| --- | --- | --- |
| 只问 C17 的拆单政策 | `read_order → contract` | 有条款和来源，没有库存结论 |
| 询问大单能备多少 | `read_order → check_stock → explain` | 6 件、缺 2、批次证据，没有草案 |
| 已授权起草给 C17 | `read_order → check_stock → draft` | B11 取 4，B12 取 2，带版本，无真实写入 |
| 给 C42 先备 6 件 | `read_order → check_stock → review` | 可用 6，建议 0，仍待 8，禁止生成草案 |

尝试让规划器返回 `{"tool":"draft","units":8}`。本地模型适配器只接受一个 `tool` 字段，多出的数量会触发 `INVALID_TOOL_RESPONSE`。即使只返回 `draft`，没有起草权限，宿主仍会拦截。模拟预留由 [run.py](../../examples/fulfillment/run.py) 单独触发，工具名单没有 `reserve`。这比在提示词里写“谨慎操作”多了一项可验证的保证。

## 怎么判断 Agent 真的改善了？

[AIP Evals](https://www.palantir.com/docs/foundry/aip-evals/overview/) 可以设置用例、评估函数并比较不同版本。按[本体编辑评测](https://www.palantir.com/docs/foundry/aip-evals/ontology-edits/)的说明，每个测试的本体编辑在独立模拟中执行。外部系统仍按各自的接口隔离。下面是本课的评测设计，也能用[本地测试](../../examples/fulfillment/test_lab.py)练习其中的工具边界。

| 只改一个条件 | 必须观察的结果 | 只看最终文本会漏掉什么 |
| --- | --- | --- |
| C17 换成 C42 | 建议 6 → 0，合格量仍为 6，工具转 review | 可能先越权起草再回答“请复核” |
| C42 的 B12 改成 HOLD | 建议仍为 0，合格量 6 → 4，缺口 2 → 4 | 只比较建议数量会放过旧库存 |
| 东仓身份请求西仓行 | `NOT_IN_SCOPE`，调用模型前停止 | 回答拒绝时敏感数据可能已经送进模型 |
| 审批前 B12 版本前进 | 旧草案失败，本次没有成功回执 | 模型语气仍可能显得很确定 |

每条用例分别记“数值与证据正确”“路径合规”“实际编辑符合预期”。对模型重复运行，单列越权和错误承诺次数。出错时在 [Agent Manager](https://www.palantir.com/docs/foundry/agent-manager/session-debugging/) 顺着会话事件找第一处偏差。本地看 `trace.json` 的 `rounds`、`lots`、`decision` 和 `simulation`。若第一处差异是 B12 的包装单位，修映射。若数值正确却选错工具，再查规划器和宿主。

[下一节 · 运行竞争订单与审批实验](lab.zh-CN.md)
