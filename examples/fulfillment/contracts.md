# 同一客户，多份合同 · One customer, multiple contracts

[简体中文](#简体中文) · [English](#english) · [实验手册 / Handbook](README.md)

## 简体中文

销售问：“C17 上次可以分批收货，这一单也能先备 6 件吗？”先别急着答。**订单行属于哪个项目？按哪个时点判断条款生效？** 两个问题都能回答，才有可能选对版本。

[第 17 章](../../docs/zh-CN/book/17-design.md)的基础案例假设每位客户只有一条当前条款。给 `crm.csv` 多加一行 C17，即使同步更新清单行数，导入也会报 `STOP DUPLICATE_KEY customer/C17`。保留这项检查。这个选做实验用[独立的合同图](contracts.ttl)表达版本，沿用原订单、库存和[数量计算](pipeline.py)，不改原文件，也不生成草案。

### 先选合同，再算数量

把 SO-1042/10 分别放进 A、B、C、D 四个假设项目。每次都是 C17 向东仓要 8 件 F7，合格库存是同一批 6 件。四次独立评估。实际接入时项目号应由经过核对的订单行提供，不能让 Agent 自选。

为什么让版本单独占一个节点？如果把“允许拆单”和“不允许拆单”都挂在 C17 上，查客户会拿到两个答案。把项目、起止时间、条款都连到同一个版本，才能证明你读到的是这个项目在这个时点的约定。

1. 打开 `contracts.ttl`，找同时符合客户和项目的版本。例如 `v:A-2` 是版本标识，它把客户、项目、有效期、拆单条款放在一起。
2. 库存快照取自 09:55 UTC。本题约定按 **2026-06-01 10:00 UTC 的决策时间**选条款。起点算，终点不算，条件是 `validFrom ≤ 决策时间 < validUntil`。A-1 在 10:00 结束，A-2 同时开始。用库存时间会选中哪一份？
3. 先写每个项目的候选版本号。恰好一份时才读它的 `partialAllowed` 并算备货量。没有或多于一份都要停下来核对合同。即使两份都写着允许拆单，也要能说明依据的是哪一份。

按[首页](../../README.zh-CN.md#跑一次实验)安装依赖，在仓库根目录运行。无需先创建 `stage4/`。

~~~sh
python examples/fulfillment/contracts.py --lang zh
~~~

<details>
<summary>对照版本和结果，解释为什么有两行没有数量</summary>

| 项目 | 10:00 生效的版本 | 结果 | 理由 |
| --- | --- | --- | --- |
| A | A-2 | `PARTIAL`，建议 6 件 | 新版本允许拆单。误用 09:55 会选中要求整单的 A-1。 |
| B | B-1 | `REVIEW`，建议 0 件 | 条款明确，需一次交齐。合格库存仍是 6 件。 |
| C | 无 | `NO_CONTRACT`，未计算 | C-1 属于 C42。请核对项目归属和合同导出。 |
| D | D-1、D-2 | `AMBIGUOUS_CONTRACT`，未计算 | 有效期重叠。两条都允许拆单，合并布尔值会掩盖版本冲突。 |

打开[程序](contracts.py)，找到 `versions, decision = evaluate(...)`。`applicable` 先按客户、项目和时间筛出版本。`evaluate` 始终返回两项。C 的结果是 `([], None)`，D 的第一项保留两个版本，第二项也是 `None`。这两种情况都跳过 `decide`，要请合同负责人核对。

**给 Agent 写判断时，检查 `decision is None`。** 整个返回值是一个含有两项的元组，即使没有匹配也会被 Python 判为真。只有拿到决策后才读 `decision["proposed"]`。B 的这个值是 `0`，说明按合同算过了，仍有 6 件合格库存。

</details>

### 只改一个结束时间

把 `examples/fulfillment/contracts.ttl` 复制到仓库根目录，副本命名为 `my-terms.ttl`。只在 `v:D-1` 那一段把 `validUntil` 的时间改为 `2026-06-01T10:00:00Z`。先预测哪个版本留下，再验证。第二行用原始样例独立检查生效边界，以及无匹配和重叠时是否跳过数量计算。

~~~sh
python examples/fulfillment/contracts.py --terms my-terms.ttl --lang zh
python examples/fulfillment/test_lab.py Lab.test_contract_versions
~~~

D 行应变成 `contract/D-2 | PARTIAL | 6`，其余三行不变。若 D 仍有两份版本，检查是否编辑了 D-1 的结束时间、是否指定了副本。[回归测试](test_lab.py)只核对参考行为，不读取你的副本。

本例假设拿到了完整且可信的版本清单。真实业务若按签单时点确定条款，或已锁定特定合同版本，先确认业务依据，再调整选择条件。

## English

Sales asks, “C17 took a partial delivery last time. Can we prepare six filters now?” First ask **which project owns the order line and when the terms must be valid**.

[Chapter 17](../../docs/en/book/17-design.md) starts with one current term per customer. A second C17 row in `crm.csv` raises `STOP DUPLICATE_KEY customer/C17` even after you update the manifest count. Keep that check. This optional lab reads versions from a [separate contract graph](contracts.ttl) and reuses the order, stock and [quantity calculation](pipeline.py). It leaves the original files untouched and creates no draft.

### Select a version before calculating a quantity

Consider four independent scenarios in which SO-1042/10 belongs to project A, B, C or D. Each time C17 requests eight F7 filters from East and the same six qualify. In an integration the verified order line must supply the project ID. The agent has no authority to choose it.

Why give each version its own node? Attach both “split allowed” and “split forbidden” directly to C17 and a customer lookup returns both answers. Linking the project, dates and clause to the same version lets you show which clause applies to this project at this instant.

1. In `contracts.ttl`, find versions that match both customer and project. A version ID such as `v:A-2` ties the customer, project, validity interval and split-delivery clause together.
2. The stock snapshot is from 09:55 UTC. This exercise selects terms at the **decision time of 10:00 UTC on June 1, 2026**. Include the start and exclude the end, so `validFrom ≤ decision time < validUntil`. A-1 ends at 10:00 and A-2 starts then. Which version would the stock timestamp pick?
3. List the candidate IDs for each project. Read `partialAllowed` and calculate a proposal only when exactly one version qualifies. With zero or multiple matches, stop for contract review. Even when two versions both allow a split, you still need to establish which one governs the order.

Follow the [setup instructions](../../README.md#try-the-lab), then run from the repository root. You can do this before creating `stage4/`.

~~~sh
python examples/fulfillment/contracts.py --lang en
~~~

<details>
<summary>Check each version and explain why two rows have no quantity</summary>

| Project | Active at 10:00 | Result | Reason |
| --- | --- | --- | --- |
| A | A-2 | `PARTIAL`, propose six | The new version permits a split. Using 09:55 would select A-1, which requires one delivery. |
| B | B-1 | `REVIEW`, propose zero | The clause is clear. All eight must ship together and six still qualify. |
| C | None | `NO_CONTRACT`, no calculation | C-1 belongs to C42. Check project ownership and the export. |
| D | D-1 and D-2 | `AMBIGUOUS_CONTRACT`, no calculation | The intervals overlap. Both flags are true, so deduplicating the flags would hide the conflict. |

Find `versions, decision = evaluate(...)` in the [program](contracts.py). `applicable` filters versions by customer, project and time. `evaluate` returns a pair. C gives `([], None)`. D keeps both version IDs in the first item and also gives `None` in the second. Both cases skip `decide` and require a contract review.

**In your agent, check `decision is None`.** Python treats the two-item tuple as true even when no version matches. Read `decision["proposed"]` only after you have a decision. B has a calculated proposal of `0` because the contract requires all eight together. Six pieces still qualify.

</details>

### Change one end time

Copy `examples/fulfillment/contracts.ttl` to the repository root as `my-terms.ttl`. In the `v:D-1` block alone, change the `validUntil` timestamp to `2026-06-01T10:00:00Z`. Predict which version remains, then check. The second command independently checks the time boundary and verifies that missing or overlapping versions skip quantity calculation.

~~~sh
python examples/fulfillment/contracts.py --terms my-terms.ttl --lang en
python examples/fulfillment/test_lab.py Lab.test_contract_versions
~~~

Row D should now show `contract/D-2 | PARTIAL | 6`. The other three rows stay fixed. If D still has two versions, check the end time on D-1 and the path to your copy. The [regression test](test_lab.py) runs against the reference data independently of your edits.

This example assumes a complete, trusted list of versions. If a business uses signing time or pins a specific version, establish that policy before adapting the selection rule.
