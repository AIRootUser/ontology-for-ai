# 3 · 点了批准，仓库就一定扣了吗？

[English](actions.md) · [专题目录](README.zh-CN.md) · [上一节](data.zh-CN.md) · [下一节 · Agent](agents.zh-CN.md)

下午两点，销售把系统里“已批准”的截图发给客户。两点零一分，仓库说没收到预留请求。两边都可能说了实话。排查前先把“批准草案”和“库存已预留”拆成两个能单独验证的事实。

## 给审批人设计一块屏幕

[Object Views](https://www.palantir.com/docs/foundry/object-views/overview/)适合打开某个对象查看属性、关联对象和应用。[Workshop](https://www.palantir.com/docs/foundry/workshop/overview/)可以用对象数据、函数和动作搭建业务应用。假设你负责的是一个订单队列，试着画三块区域。

| 区域 | 打开 SO-1042/10 时看见什么 | 为什么需要 |
| --- | --- | --- |
| 左侧待办 | 本人可见的订单行、客户、状态、数据时间 | 从队列选行，防止把另一行的草案拿来批准 |
| 中间证据 | 需求 8、可分批、B11 取 4、B12 取 2、另两批排除原因 | 审批人能追问“为什么少 2 件” |
| 右侧操作 | 提交草案、批准、驳回和回执状态，按角色开放 | 清楚区分“等待仓库确认”和“已预留” |

已有自己的网页？可以在 Developer Console 管理 [Ontology SDK（OSDK）](https://www.palantir.com/docs/foundry/ontology-sdk/overview/) 应用，用类型化客户端读对象、调用动作。把同一条订单行分别交给网页和 Workshop，核对身份、权限、建议和拒绝原因。只安装客户端包仍需要可访问的后端、应用配置与授权。下面的名称是本课的业务接口设计。

## 把一个按钮拆成能测试的约定

[Function](https://www.palantir.com/docs/foundry/functions/overview/) 封装计算。本例把 `evaluate(line)` 设计成只读，输出合格量、建议量、排除理由和依据的版本。函数也能参与编辑，是否写入取决于设计。[Action type](https://www.palantir.com/docs/foundry/action-types/overview/) 定义一次提交要做的一组编辑及相关行为。

| 要设计的部分 | 我们的 `ApproveDraft` |
| --- | --- |
| 参数 | 草案标识、审批人看见的草案版本、审批备注。登录身份从受信上下文取得。 |
| [提交条件](https://www.palantir.com/docs/foundry/action-types/submission-criteria/) | 属于该仓审批组、草案仍待审、审批人与提交人不同。 |
| 重新计算 | 读取当前合同、批次和权限，复核分配。数量、资格或依据版本变化就退回，不能偷偷把 6 改成 5。 |
| 对象编辑 | 标记批准，记录审批人、时间和批准的草案版本，生成待确认请求。 |
| 外部效果 | 由独立执行端带稳定请求号向 WMS 预留，核对成功回执后再把请求标为已预留。 |

简单字段更新可以用动作规则表达。遍历多条明细、校验合计、生成一组关联编辑时，可考虑[函数支持的动作](https://www.palantir.com/docs/foundry/action-types/function-actions-overview/)。上表的职责分离和待确认请求是我们的方案，需自行配置和实现。

**检查一次权限穿透。** 让东仓销售从网页直接请求批准，绕过隐藏的按钮，服务端仍应拒绝。再用有审批资格的东仓主管尝试西仓订单，也应停下。按[对象与属性安全策略](https://www.palantir.com/docs/foundry/object-permissioning/managing-object-security/)控制可见记录和字段。按[动作权限](https://www.palantir.com/docs/foundry/action-types/permissions/)核对相关类型、数据源以及提交条件。行列读取限制不会自动保护写出的内容，尤其要检查通知、日志和外部请求中有没有泄露敏感条款。

## 读懂两种 webhook 的时间顺序

Webhook 就是由一个系统向另一个系统发出的 HTTP 请求。如果改用动作自带的 [webhook](https://www.palantir.com/docs/foundry/action-types/webhooks/)，必须选择调用时机。

| 做法 | 先后顺序 | 故障时能说什么 |
| --- | --- | --- |
| Writeback | 先调用外部系统，再做对象变更 | 调用失败时停止后续变更，用户看见错误。若请求已送达但响应丢失，还要查外部系统。 |
| Side effect | 先做对象变更，后调用外部系统 | 用户可能已看到成功。外部失败不会反映在这次成功提示里。适合异步通知等场景。 |

**一次 Action 的对象事务有边界。** 不能由此推断另一个系统也会同步回滚。我们的方案让请求保留 `PENDING` 状态，等 WMS 回执后改为 `RESERVED`。若超时，保留原请求号查询。只有在接收端支持相同请求去重时，才按约定重试。相同请求号配不同明细应被拒绝。库存版本和数量还需在 WMS 真正扣减时再次检查，两位审批人有可能同时通过前面的检查。

**安全试跑。** 在隔离环境打开 [Action Test run](https://www.palantir.com/docs/foundry/action-types/test-run/) 的表单预览，填入测试参数，查看拟编辑对象和执行明细。它跳过提交后的副作用，不落本体编辑。为了算出结果，经确认后仍可能调用写回 webhook 或访问外部资源的函数。练习时使用模拟端点，先查清所有调用目标。

## 还原开头那次事故

1. 查 [Action log](https://www.palantir.com/docs/foundry/action-types/action-log/)（需配置），找成功提交的动作、操作者和草案版本。失败尝试另查执行记录。想查对象的全部编辑要看编辑历史。
2. 查这个版本生成的请求号。若只有“批准”记录，先查执行端是否取到了请求。若使用副作用 webhook，核对实际的投递结果。
3. 按同一请求号查 WMS。已成功就补齐本地回执。版本冲突就失效旧草案并重算。结果未知时，面向客户只能显示“待确认”。

<details>
<summary>自测 · B11 扣了 4 件，随后 B12 版本冲突，应留下什么？</summary>

本课要求两条明细一起成功。若仓库支持同一事务，回滚本次对 B11 的修改，保留竞争方已经做过的修改。第 5 节实跑这个例子。若真实仓库接口只能逐批处理，需额外设计释放、核对和人工处理部分成功的流程，不能套用单库保证。

</details>

[下一节 · 给 Agent 哪些工具？](agents.zh-CN.md)
