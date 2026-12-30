# 企业备件履约 · Enterprise parts fulfillment

[简体中文](#简体中文) · [English](#english)

## 简体中文

**同一客户签了两份合同，该用哪份？** [选做实验](contracts.md#简体中文)固定同一笔订单和库存，比较项目条款，分清“建议 0 件”和“条款不明，未计算”。

**想自己做一套？** 先按下方说明装好依赖。以下命令展示每一步的检查入口，两步之间需要完成对应章节的编辑。已有 `stage4/` 时跳过初始化。所有练习只使用可信的本地本体和合成数据。

[一条写反的公理，为什么能让隔离品进入草案？](conflicts.md#简体中文) 用同一笔订单区分原始数据校验、推理冲突与合同复核。

| 顺序 | 需要做的事 | 在仓库根目录执行 |
| --- | --- | --- |
| [16](../../docs/zh-CN/book/16-business.md) | 写业务问题，准备目录 | `python examples/fulfillment/workshop.py init stage4` |
| [17](../../docs/zh-CN/book/17-design.md) | 在前缀下写类、关系和公理 | `python examples/fulfillment/workshop.py model stage4` |
| [18](../../docs/zh-CN/book/18-integration.md) | 写转换脚本并生成仓库表。[行数没变，怎么多出两件？](reconcile.md#简体中文) | `python examples/fulfillment/workshop.py mapping stage4` |
| [19](../../docs/zh-CN/book/19-decision.md)–[21](../../docs/zh-CN/book/21-approval.md) | 用自己的文件决策，按第 20 章选接本地模型 | `python examples/fulfillment/run.py --model stage4/model.ttl --data stage4/data --draft --lang zh` |
| [22](../../docs/zh-CN/book/22-acceptance.md) | 保留 held 与 released 两份快照再验收。[换行业，试做技师派工](dispatch.md#简体中文) | `python examples/fulfillment/workshop.py grade stage4` |

**先跑参考案例。** 按[首页](../../README.zh-CN.md#跑一次实验)安装 Python 3.12 和依赖，在仓库根目录运行。省略 `--model` 或 `--data` 时分别使用随书本体或数据。下面使用合成数据和离线策略，库存交易只在内存中模拟。

### 销售能告诉客户“已预留 6 件”吗？

[第 16 章](../../docs/zh-CN/book/16-business.md)算出东仓可以为 SO-1042/10 提议 6 件 F7 滤芯。现在模拟审批前另一笔业务抢先占用 B12 的 1 件。先预测这张单最终锁住了几件，再运行。

~~~sh
python examples/fulfillment/run.py --draft --simulate race --out audit-race --lang zh
~~~

用文本编辑器打开仓库根目录下的 `audit-race/trace.json`。**只有加上 `--out` 才会保存文件。** 遇到 `STOP OUTPUT_EXISTS` 时改用新目录名，例如 `--out audit-race-2`，再打开新目录里的文件。导出含全批数据和提问文本，只供本地排查，请勿提交。

| 要核对的问题 | 在这次导出里找什么 |
| --- | --- |
| 这 6 件来自哪里？ | `raw.ttl` 记录原始事实。`proofs.ttl` 中东仓 B11、B12 都已放行且适配 F7。回到 `trace.json` 的 `lots`，两批的 `free` 分别是 4 和 2。推理前后的 0 → 2 数的是合格批次。 |
| Agent 做了什么？ | `decision.proposed` 是 6。查看 `rounds` 最后一轮，`allowed` 列出可选工具，`selected` 是 `draft`。`draft` 记录了两批的数量和版本。 |
| 预留成功了吗？ | `simulation.events` 里是 `STALE_DRAFT`，`simulation.receipts` 是 0。B12 的版本变了，整笔预留回滚。`simulation.free` 显示 B11 仍有 4 件，B12 剩 1 件。 |

**这张单实际预留了 0 件。** B12 少的 1 件来自另一笔业务。现在还剩 5 件，也不能直接把原草案改成 5 件就承诺给客户。需要重新查库存、起草并审批。

<details>
<summary>同一笔预留提交两次，会有几张回执？</summary>

从原始快照另起一次模拟。这次没有别的业务抢占，在首次预留成功后，程序用同一个请求编号重试。

~~~sh
python examples/fulfillment/run.py --draft --simulate retry --out audit-retry --lang zh
~~~

对照两份 `trace.json`。两次的 `decision.proposed` 都是 6。新文件中 `simulation.events` 依次为 `RESERVED`、`ALREADY_RESERVED`，`simulation.receipts` 为 1。两批空闲量都降到 0，第二次提交复用了第一次的回执。

</details>

### 单独试一种操作

每行都是独立命令。只看解释时，`--draft` 和 `--simulate race` 要一起去掉。单独留下模拟参数会报 `--simulate requires --draft`。

~~~sh
python examples/fulfillment/run.py --contract --lang zh
python examples/fulfillment/run.py --lang zh
python examples/fulfillment/run.py --draft --lang zh
python examples/fulfillment/run.py --line SO-1043/10 --draft --lang zh
python examples/fulfillment/run.py --line SO-1044/10 --draft --lang zh
~~~

依次核对每条轨迹的最后一步。只问条款时停在 `contract`，没有评估库存。只算数量时停在 `explain`。允许起草后，三张单分别得到 `draft`（6 件）、`review`（整单交付，6 件不够）和 `draft`（全部 3 件）。这五条命令都没有发起预留。

检验拒绝路径时，给第二条命令加上 `--line SO-1042/20`（越权）或 `--now 2026-06-01T10:11:00Z`（快照过期），预期非零退出。运行 `python examples/fulfillment/test_lab.py` 检查完整离线回归。

[第 20 章](../../docs/zh-CN/book/20-agent.md)演示用本地 Ollama 代替固定策略。先启动 Ollama，拉取模型后再执行下方命令。模型评测独立于离线测试。只有模型路线接受自由文本。模型只选工具，服务端计算数量。所有预留均在内存 SQLite 模拟。

~~~sh
ollama pull qwen3:0.6b
python examples/fulfillment/run.py --ollama qwen3:0.6b --draft --ask "请根据库存生成一份备货草案。"
python examples/fulfillment/eval_model.py
~~~

练习入口见[第 22 章](../../docs/zh-CN/book/22-acceptance.md)。请使用合成数据。固定仓库、时钟和审批开关用于教学，接入真实系统需替换为受控的身份、数据和交易服务。

## English

**Which contract applies when a customer has two?** [Try the optional lab](contracts.md#english) with one order and one stock snapshot. Compare a proposal of zero with a decision blocked by missing or ambiguous terms.

**Build your own version.** Install the dependencies below first. Complete the chapter edits between these checkpoints. Skip initialization if you already have a `stage4/` folder. Use only trusted local ontologies and synthetic data.

[How can a reversed axiom put quarantined stock in a draft?](conflicts.md#english) Use one order to distinguish a bad input, a conflicting inference and a contract review.

| Chapter | Work to complete | Run from the repository root |
| --- | --- | --- |
| [16](../../docs/en/book/16-business.md) | Scope the question and initialize a folder | `python examples/fulfillment/workshop.py init stage4` |
| [17](../../docs/en/book/17-design.md) | Write classes, properties and axioms below the prefixes | `python examples/fulfillment/workshop.py model stage4` |
| [18](../../docs/en/book/18-integration.md) | Write the adapter and generate the warehouse table. [Same row count, two extra pieces?](reconcile.md#english) | `python examples/fulfillment/workshop.py mapping stage4` |
| [19](../../docs/en/book/19-decision.md)–[21](../../docs/en/book/21-approval.md) | Make decisions on your files. Optionally connect a local model in Chapter 20 | `python examples/fulfillment/run.py --model stage4/model.ttl --data stage4/data --draft --lang en` |
| [22](../../docs/en/book/22-acceptance.md) | Preserve both held and released snapshots for grading. [Try technician dispatch](dispatch.md#english) | `python examples/fulfillment/workshop.py grade stage4` |

**Try the reference first.** Follow the [Python 3.12 setup](../../README.md#try-the-lab) and run from the repository root. Omitting `--model` or `--data` selects the reference ontology or dataset respectively. The examples use synthetic records, an offline planner and an in-memory reservation service.

### Can sales tell the customer “We've reserved six filters”?

In [Chapter 16](../../docs/en/book/16-business.md), East could propose six F7 filters for SO-1042/10. Now another transaction takes one unit from B12 just before approval. Predict how many units this order actually reserves, then run the simulation.

~~~sh
python examples/fulfillment/run.py --draft --simulate race --out audit-race --lang en
~~~

Open `audit-race/trace.json` from the repository root in a text editor. **Only `--out` saves files.** If you see `STOP OUTPUT_EXISTS`, choose a fresh directory such as `--out audit-race-2` and inspect the files there. Exports include the entire batch and prompt. Keep them local and out of version control.

| Question | Evidence in this export |
| --- | --- |
| Where did six come from? | `raw.ttl` holds the source facts. In `proofs.ttl`, East lots B11 and B12 are both released and match F7. In the `lots` array of `trace.json`, their `free` counts are four and two. The change from 0 → 2 during inference counts qualifying lots. |
| What did the agent do? | `decision.proposed` is six. In the last entry in `rounds`, `allowed` lists the available tools and `selected` is `draft`. The `draft` array records quantities and versions for both lots. |
| Did the reservation succeed? | `simulation.events` contains `STALE_DRAFT` and `simulation.receipts` is zero. B12's version changed, so the entire reservation rolled back. In `simulation.free`, B11 still has four units and B12 has one. |

**This order reserved zero units.** The other transaction took the missing unit from B12. Five units remain free, but promising five requires a fresh stock check, a new draft and approval.

<details>
<summary>Try a comparison. How many receipts should two submissions produce?</summary>

Start a separate simulation from the original snapshot. This time no other transaction intervenes. After the first reservation succeeds, the program retries it with the same request ID.

~~~sh
python examples/fulfillment/run.py --draft --simulate retry --out audit-retry --lang en
~~~

Compare the two `trace.json` files. Both show six for `decision.proposed`. In the new file, `simulation.events` lists `RESERVED` then `ALREADY_RESERVED`, with one receipt in `simulation.receipts`. Both lots have zero free units. The second submission reused the first receipt.

</details>

### Try one operation at a time

Each line stands alone. For an explanation, remove both `--draft` and `--simulate race`. Leaving the simulation flag on its own gives `--simulate requires --draft`.

~~~sh
python examples/fulfillment/run.py --contract --lang en
python examples/fulfillment/run.py --lang en
python examples/fulfillment/run.py --draft --lang en
python examples/fulfillment/run.py --line SO-1043/10 --draft --lang en
python examples/fulfillment/run.py --line SO-1044/10 --draft --lang en
~~~

Check the final tool in each trace. A terms lookup ends at `contract` without evaluating stock. A quantity check ends at `explain`. With drafting enabled the three orders end at `draft` (six units), `review` (six cannot fill the whole order) and `draft` (all three units). None of these five commands attempts a reservation.

To test refusal, append `--line SO-1042/20` (out of scope) or `--now 2026-06-01T10:11:00Z` (expired snapshot) to the second command. Expect a nonzero exit. Run `python examples/fulfillment/test_lab.py` for the full offline regression suite.

[Chapter 20](../../docs/en/book/20-agent.md) replaces the fixed planner with local Ollama. Start Ollama and pull the model first. Model evaluation is separate from offline tests. Only the model path accepts free text. The model selects tools while the host computes quantities. All reservations run in disposable in-memory SQLite.

~~~sh
ollama pull qwen3:0.6b
python examples/fulfillment/run.py --ollama qwen3:0.6b --draft --ask "Check stock availability and prepare a draft allocation." --lang en
python examples/fulfillment/eval_model.py
~~~

Start the assignment in [Chapter 22](../../docs/en/book/22-acceptance.md). Use synthetic records only. Replace the fixed scope, clock and simulated approval with real authorization, data and transaction services before any deployment.

## 文件导航 · Files

| 层 / Layer | 文件 / Files |
| --- | --- |
| 来源与快照 / Exports | [ERP](data/erp.csv) · [CRM](data/crm.csv) · [WMS](data/wms.csv) · [Catalog](data/catalog.csv) · [Manifest](data/manifest.json) |
| 语义与检查 / Semantics | [OWL](model.ttl) · [SHACL](shapes.ttl) · [SPARQL](lots.rq) |
| 服务 / Services | [Mapping and policy](pipeline.py) · [Agent](agent.py) · [Reservation](ledger.py) · [CLI](run.py) |
| 验收 / Tests | [Offline](test_lab.py) · [Local model](eval_model.py) · [Supplier exercise](supplier.py) |
| 作业 / Checkpoints | [Workshop](workshop.py) |
