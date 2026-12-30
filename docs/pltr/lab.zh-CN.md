# 5 · 两份正确的草案，为什么一起就超卖了？

[English](lab.md) · [专题目录](README.zh-CN.md) · [上一节](agents.zh-CN.md) · [返回主课](../../README.zh-CN.md#curriculum)

准备纸笔写下三列，分别记**看到了什么、建议做什么、实际改变了什么**。做完每一步都填一次。你可以只按文中的数字手算，也可以运行实验核对。

按[首页安装步骤](../../README.zh-CN.md#跑一次实验)下载完整仓库，创建 Python 3.12 环境并装好依赖。在同时看得到 `examples` 和 `docs` 的仓库根目录执行。所有命令都使用合成数据和固定时钟。无须 Palantir、模型或 API Key。每次启动程序都是全新的一次实验。

## 第一步 · 固定库存，换合同

~~~sh
python examples/fulfillment/run.py --line SO-1042/10 --draft --lang zh
python examples/fulfillment/run.py --line SO-1043/10 --draft --lang zh
~~~

找两行结果。

~~~text
PARTIAL 可用 6 缺口 2 建议 6 仍待安排 2
REVIEW 可用 6 缺口 2 建议 0 仍待安排 8
~~~

`缺口 = max(0, 需求 − 合格量)`。`仍待安排 = 需求 − 建议量`。C42 要一次交齐，缺两件时整行都要另作安排。即便带了 `--draft`，第二条路径也必须停在 `review`。本步两次写入仓库的数量都是 0。

## 第二步 · 固定合同，换处理顺序

换成 C17 的另一张小单 `SO-1044/10`，它只要 3 件。和大单同时交给两名销售。**先猜**，若目标是“今天完整交付的订单行尽量多”，应该先处理哪张？

~~~sh
python docs/pltr/compare.py
~~~

| 程序中的计划 | 大单 1042 | 小单 1044 | 合计建议 | 超出库存 |
| --- | ---: | ---: | ---: | ---: |
| independent，各看一遍原库存 | 6 | 3 | 9 | 3 |
| large-first，先算大单，结转余额 | 6 | 0 | 6 | 0 |
| small-first，先算小单，结转余额 | 3 | 3 | 6 | 0 |

打开[比较程序](compare.py)看 `plan`。它复用主课的取数、推理、决策与分配函数。`shared` 开启时，每批可用量先扣掉同一方案中已分给前一单的件数。最后按批次核算超额，避免拿另一批的余量掩盖同一批被用两次。

手算小单优先。B11 的 4 件先给小单 3 件，大单再取 B11 剩的 1 件和 B12 的 2 件。两个可行方案都用了 6 件，小单优先能完整交付 1 行，大单优先为 0 行。若大单有更高的违约成本，选择可能改变。**业务要决定优化目标，系统要守住每批不能超分的约束。**

这个脚本只在内存中比较方案。它没有提交预留、加锁或调用 Palantir。[Ontology Scenarios](https://www.palantir.com/docs/foundry/ontology/overview-ontology-scenario/) 提供在本体上比较假设变更的机制，文档标为 Beta。场景会随基础数据更新，不能用来代替历史快照。若要明天重算今天的结果，另存输入批次、合同版本、规则版本和处理顺序。

## 第三步 · 有人抢先用了 1 件

~~~sh
python examples/fulfillment/run.py --line SO-1042/10 --draft --simulate race --out pltr-race --lang zh
~~~

这次只模拟大单。草案仍要求 B11 的 4 件（v31）和 B12 的 2 件（v18）。竞争方先用掉 B12 的 1 件并推进版本。本次请求在 B12 失败后，B11 的扣减随事务回滚。

| 在新生成的 `pltr-race` 中打开 | 亲手找证据 |
| --- | --- |
| `raw.ttl` | 查找 `EAST/B12`，定位认证状态、商品和数据来源。 |
| `proofs.ttl` | 查同一批次的 `Released` 与 `matchesSpec`。这份摘录只收集放行和规格事实，含其他仓库，不能直接求和。 |
| `trace.json` | `rounds` 最后选中 `draft`。`simulation.events` 是 `STALE_DRAFT`，余额 B11 为 4、B12 为 1，`receipts` 为 0。 |

为什么还有 5 件，却不自动提交 5 件？审批针对当时的明细与版本。新数量需要重算，按本课规则重新审批。出现 `STOP OUTPUT_EXISTS` 说明取证目录已存在。把命令里的 `pltr-race` 换成新目录名即可。

## 第四步 · 成功后重复投递

~~~sh
python examples/fulfillment/run.py --line SO-1042/10 --draft --simulate retry --lang zh
~~~

预期先见 `RESERVED`，再见 `ALREADY_RESERVED`。两批余额都为 0，成功凭据只有 1 条。[临时账本](../../examples/fulfillment/ledger.py)在同一个进程里按请求号比对明细。请求号由批次和订单行拼成，只适用于这个练习。重启程序会重新建库。生产环境要持久保存请求与结果，约定何时算同一次重试、何时是新审批版本。

**交卷标准**　你能否解释为什么“草案 6 件、余额 5 件、成功凭据 0 条”可以同时为真？若回答“库存错了”，请回到第三步，分别指出读取、竞争和提交的时刻。

## 换行业 · 两趟货能不能合一车？

[官方物流案例](https://www.palantir.com/docs/foundry/use-case-examples/reducing-the-number-of-containers-shipped-by-optimizing-their-utilization/)讲的是调度员寻找合并运输机会，需要一起看空间、地理位置、时间和客户约束。下面的数字是练习自拟的。

同一出发地、同一路线，一车限 10 托。货 A 占 6 托，最迟 10:00 发车。货 B 占 4 托，10:30 才装好。调度 Agent 建议合并，理由是装载率刚好 100%。请画对象、写一个提交条件、给出一个能推翻建议的测试。

<details>
<summary>展开评审参考</summary>

用 `Shipment` 表示货，`Trip` 表示一次车次，`ConsolidationProposal` 记录关联货物、车次、拟发时间和计划版本。空间通过，时间不通过。共同发车要求最晚备妥时间不晚于最早截止时间，10:30 晚于 10:00，拒绝提交。把 B 的备妥时间改到 09:45，假设其他约束都满足，才有可行窗口。批准前复查两票货未被其他车次占用，调度系统回执到达后再改成已排车。

这次迁移保留了资源、资格、方案、授权和执行凭据。删掉滤芯名词后仍能说明每一步，才算掌握了方法。

</details>

[返回专题](README.zh-CN.md) · [主课第 21 章 · 审批与写入](../zh-CN/book/21-approval.md)
