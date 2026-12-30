# 隔离品怎么进了草案？ · How did quarantined stock get into a draft?

[简体中文](#简体中文) · [English](#english) · [实验手册 / Handbook](README.md)

## 简体中文

销售要给 C42 备齐 8 件 F7。东仓 B11 有 4 件、B12 有 2 件符合要求。B13 也符合规格，还有 9 件，但仓库把它标成了 `HOLD`。有人说：“只差两件，给模型加一条规则就能凑够。”

**先不运行。** [仓库表](data/wms.csv)没变。比较这两句话，哪一句会把 B13 算进去？如果同一批次既被隔离又被判为放行，应该建议 0 件、起草 8 件，还是停止计算？

- 每个已放行批次都是库存批次。
- 每个库存批次都已放行。

### 只给模型副本加一行

按[首页](../../README.zh-CN.md#跑一次实验)安装依赖，在仓库根目录运行。用随书合成数据，默认离线。先记下 C42 的基准结果。

~~~sh
python examples/fulfillment/run.py --line SO-1043/10 --draft --lang zh
~~~

应看到 `REVIEW`，可用 6，建议 0。用文本编辑器打开 [examples/fulfillment/model.ttl](model.ttl)，在仓库根目录另存为 `quality-check.ttl`（和 `requirements.txt` 同级）。只在副本末尾另起一行，故意加上第二句话。保留原有公理。

~~~turtle
f:StockLot rdfs:subClassOf f:Released .
~~~

~~~sh
python examples/fulfillment/run.py --model quality-check.ttl --line SO-1043/10 --draft --lang zh
~~~

<details>
<summary>核对停止原因，找出该修的那一层</summary>

预期非零退出，显示 `STOP INFERENCE_CONFLICT lot/EAST/B13 Released + Quarantined`。这次没有可用量、建议、草案或预留。若仍看到 `REVIEW`，检查是否保存了副本，命令是否带上 `--model`。

1. **原始数据。** B13 只有一个来源状态 `HOLD`，导入为 `Quarantined`。本例的 [SHACL 形状](shapes.ttl)在推理前检查三种来源状态恰好命中一种。这一关通过了。
2. **推理。** 沿 `rdfs:subClassOf` 从左读到右。原公理说“放行的都是库存批次”。加上反向公理，连 B13 这样的库存批次都能推出 `Released`。原先的 `Quarantined` 仍在。同一对象落入两个互斥类，出现矛盾。
3. **执行。** 如果只看放行和适配两项正面证据，程序会把 9 件也算上，得到 15 件，再从隔离品里取 2 件凑单。[expand](pipeline.py) 在把图交给 Agent 前检查冲突并停止。删掉互斥声明也不会解除仓库的隔离要求。

`REVIEW` 表示已经算出 6 件，合同要求一次交齐，因此建议 0 件。`STOP` 表示证据有冲突，连 6 件这个数字也不能从本次运行中对外报告。这里采用发现冲突就停下整个批次的策略。程序也会报告规则引擎检测到的其他错误（`STOP OWL_RL`），检查范围限于本实验，不能保证任意 OWL 本体一致。

</details>

### 修复，再换一张订单

只删除副本中刚追加的那一行。保留原来的 `Released` 到 `StockLot` 的方向。先重跑 C42，再换成允许拆单的 C17。

~~~sh
python examples/fulfillment/run.py --model quality-check.ttl --line SO-1043/10 --draft --lang zh
python examples/fulfillment/run.py --model quality-check.ttl --line SO-1042/10 --draft --lang zh
~~~

两次都只有 6 件合格，B13 均被排除。C42 回到 `REVIEW`，C17 得到 `PARTIAL` 和 4 + 2 件待审草案。两次均未预留。若销售只想改变拆单政策，应核对客户条款和 [decide](pipeline.py)，无需改放行公理。若仓库真的解除了隔离，应取得带新状态和版本的仓库记录。

继续阅读[第 17 章](../../docs/zh-CN/book/17-design.md)与[第 19 章](../../docs/zh-CN/book/19-decision.md)。规范依据见 [OWL 2 RL 表 7 的 cax-sco、cax-dw](https://www.w3.org/TR/owl2-profiles/#Reasoning_in_OWL_2_RL_and_RDF_Graphs_using_Rules) 和 [SHACL 的 sh:xone](https://www.w3.org/TR/shacl/#XoneConstraintComponent)。

## English

C42 needs all eight F7 filters together. East has four eligible pieces in B11 and two in B12. B13 also matches the specification and has nine free pieces, but the warehouse marked it `HOLD`. Someone suggests adding a rule to cover the two-piece shortfall.

**Predict first.** The [warehouse export](data/wms.csv) stays fixed. Which sentence would include B13? If one lot is both quarantined and released, should the agent propose zero, draft eight or stop before calculating?

- Every released lot is a stock lot.
- Every stock lot is released.

### Add one line to a copy of the model

Follow the [setup instructions](../../README.md#try-the-lab) and run from the repository root. The default planner runs offline on synthetic data. Record C42’s baseline first.

~~~sh
python examples/fulfillment/run.py --line SO-1043/10 --draft --lang en
~~~

Expect `REVIEW`, six available and zero proposed. Open [examples/fulfillment/model.ttl](model.ttl) in a text editor and save a copy as `quality-check.ttl` beside `requirements.txt` at the repository root. Add the second statement as a new axiom at the end of the copy. Keep the original axioms.

~~~turtle
f:StockLot rdfs:subClassOf f:Released .
~~~

~~~sh
python examples/fulfillment/run.py --model quality-check.ttl --line SO-1043/10 --draft --lang en
~~~

<details>
<summary>Check why processing stopped and decide where to fix it</summary>

Expect a nonzero exit with `STOP INFERENCE_CONFLICT lot/EAST/B13 Released + Quarantined`. This run produces no availability, proposal, draft or reservation. If you still see `REVIEW`, check that you saved the copy and supplied `--model`.

1. **Input.** B13 has one source status, `HOLD`, mapped to `Quarantined`. The [SHACL shapes](shapes.ttl) check that exactly one of three source status branches matches before inference. This check passes.
2. **Inference.** Read `rdfs:subClassOf` from left to right. The original axiom puts every released lot in the stock lot class. The reverse direction makes every stock lot, including B13, a member of `Released`. B13 remains a member of `Quarantined`. One individual now belongs to two disjoint classes.
3. **Execution.** Counting positive release and match evidence alone would add nine pieces, report 15 available and take two from quarantine. [expand](pipeline.py) stops before the agent receives the graph. Removing the disjointness declaration cannot lift a warehouse hold either.

`REVIEW` means a valid calculation found six and proposed zero under the all-or-nothing contract. `STOP` means the evidence conflicts. Even the previous six cannot be reported as the result of this run. This lab stops the entire batch on conflict. It also surfaces other errors detected by the rule engine (`STOP OWL_RL`). These checks cannot establish consistency for every OWL ontology.

</details>

### Repair the model and switch orders

Delete only the line you appended. Keep the original direction from `Released` to `StockLot`. Retry C42, then switch to C17, who accepts partial delivery.

~~~sh
python examples/fulfillment/run.py --model quality-check.ttl --line SO-1043/10 --draft --lang en
python examples/fulfillment/run.py --model quality-check.ttl --line SO-1042/10 --draft --lang en
~~~

Both runs exclude B13 and find six eligible pieces. C42 returns to `REVIEW`. C17 gets `PARTIAL` with a draft for 4 + 2 pieces awaiting approval. Neither run reserves stock. If sales wants to change partial delivery terms, check the contract and [decide](pipeline.py). Leave the release axiom alone. If the warehouse actually lifted the hold, obtain a new warehouse record with the updated status and revision.

Continue with [Chapter 17](../../docs/en/book/17-design.md) and [Chapter 19](../../docs/en/book/19-decision.md). See [OWL 2 RL Table 7, cax-sco and cax-dw](https://www.w3.org/TR/owl2-profiles/#Reasoning_in_OWL_2_RL_and_RDF_Graphs_using_Rules) and [SHACL sh:xone](https://www.w3.org/TR/shacl/#XoneConstraintComponent).
