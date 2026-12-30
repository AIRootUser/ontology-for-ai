# 行数没变，怎么多出两件？ · Same row count, two extra pieces?

[简体中文](#简体中文) · [English](#english) · [实验手册 / Handbook](README.md)

## 简体中文

销售问：“刚才还差两件，现在 Agent 给了整单草案。仓库真的取消了一箱的预留吗？”你有同一批次的两份表，都是 5 行，批号和版本也相同。**先判断哪一份能作为备货依据。**

### 先在纸上算

客户 C42 的订单 `SO-1043/10` 要 8 件，必须一次交齐。东仓只有 B11 和 B12 合格。B11 空闲 4 件。按[目录](data/catalog.csv)，B12 每箱 2 件。下面两行分别来自[随书仓库表](data/wms.csv)和一份待核对的副本。

~~~text
warehouse,lot,wms_code,status,on_hand,reserved,version
EAST,B12,M-B,CERTIFIED,2,1,18
EAST,B12,M-B,CERTIFIED,2,0,18
~~~

分别算出 `(在手箱数 − 预留箱数) × 每箱件数`，加上 B11。哪份会让 Agent 起草方案？两行都满足“预留不超过在手”，这条检查能帮你选出可信的记录吗？

### 复现一次误判

按[首页](../../README.zh-CN.md#跑一次实验)装好依赖，在仓库根目录运行。只用合成数据，无需先完成第 18 章。第一行创建独立副本。若出现 `FileExistsError`，换一个未用过的目录名，并替换后文所有 `stock-check`。

~~~sh
python -c "from shutil import copytree; copytree('examples/fulfillment/data', 'stock-check/data')"
python examples/fulfillment/workshop.py mapping stock-check
python examples/fulfillment/run.py --data stock-check/data --line SO-1043/10 --draft --lang zh
~~~

先确认 `PASS mapping`，工具轨迹以 `review` 结束。只改 **`stock-check/data/wms.csv`** 第二条数据的 `reserved`，把 `2,1,18` 改成 `2,0,18`。保存为 UTF-8。保持原表、行序、版本和清单不动。

为了看清跳过对账的后果，先让离线程序试算一次，再独立检查副本。第一条只在本地试算，不写库存。第二条**预期非零退出**。

~~~sh
python examples/fulfillment/run.py --data stock-check/data --line SO-1043/10 --draft --lang zh
python examples/fulfillment/workshop.py mapping stock-check
~~~

<details>
<summary>对照数量、来源和报错，决定能不能承诺 8 件</summary>

| 输入 | B12 空闲 | 东仓合格 | 建议 | 最后一个工具 |
| --- | --- | --- | --- | --- |
| 原始副本 | (2 − 1) × 2 = 2 件 | 6 件 | 0 件 | `review` |
| 改过的副本 | (2 − 0) × 2 = 4 件 | 8 件 | 8 件 | `draft` |

合同没改。多出的两件刚好补齐整单缺口。两次都指向 `source/F-0601-0955/WMS/2`，它只告诉你去哪个批次的第几条记录找，无法证明那条记录的内容没变。

~~~text
STOP MAPPING
  missing    lot/EAST/B12 f:reserved "1"^^xsd:integer
  unexpected lot/EAST/B12 f:reserved "0"^^xsd:integer
~~~

按“对象、属性、值”读每一行。`missing` 表示参考图中有、导入图中缺少的事实。东仓 B12 应有 1 箱预留。`unexpected` 表示导入图多出的事实，预留成了 0 箱。`^^xsd:integer` 表示整数。两边各只显示第一处差异，遇到多处变化先核对对象和属性是否相同。

[导入程序](pipeline.py)检查行数、键和字段，[形状](shapes.ttl)检查数值关系。0 和 1 都合法。[练习验收器](workshop.py)另有一份冻结的参考数据，能逐条比对图中的事实。`run.py` 不会自动做这次比对。**停止使用这份草案**，没有证据表明仓库真的取消了预留。

</details>

### 恢复并验收

对照[原表](data/wms.csv)把副本中 B12 的 `reserved` 恢复成 `1`。先运行第一条，看到 `PASS mapping` 后再运行第二条。应回到 `REVIEW`、可用 6、建议 0，没有草案。若刚才始终看见 6，检查保存的路径和 `--data` 是否指向同一份副本。

~~~sh
python examples/fulfillment/workshop.py mapping stock-check
python examples/fulfillment/run.py --data stock-check/data --line SO-1043/10 --draft --lang zh
~~~

**换成真实仓库呢？** 若仓库确实取消了一箱的预留，应取得仓库方确认的新版本及对应批次。按同一截止点和仓库、批号对齐，核对版本与余额，再允许 Agent 计算。不能把待查副本再复制一遍当作独立证据，也不能拿随书答案验收新批次。回到[第 18 章](../../docs/zh-CN/book/18-integration.md)，检查你自己的映射如何保留这些依据。

## English

Sales asks, “We were two pieces short. Now the agent has drafted the whole order. Did the warehouse cancel a reservation for one box?” Two exports claim the same batch. Both have five rows, identical lot IDs and identical revisions. **Which one can support a stock recommendation?**

### Predict before running anything

C42 requires all eight pieces on order line `SO-1043/10` together. Only B11 and B12 qualify in East. B11 has four free pieces. The [catalog](data/catalog.csv) specifies two pieces per box for B12. Compare the [reference export](data/wms.csv) with a copy awaiting reconciliation.

~~~text
warehouse,lot,wms_code,status,on_hand,reserved,version
EAST,B12,M-B,CERTIFIED,2,1,18
EAST,B12,M-B,CERTIFIED,2,0,18
~~~

For each row, work out `(boxes on hand − boxes reserved) × pieces per box`, then add B11. Which input produces a draft? Both rows satisfy “reserved cannot exceed on hand.” Can that rule tell you which record to trust?

### Reproduce the mistake

Follow the [setup instructions](../../README.md#try-the-lab) and run from the repository root. This uses synthetic data and works independently of Chapter 18. The first command creates a separate copy. If you see `FileExistsError`, use a fresh folder name in place of `stock-check` throughout.

~~~sh
python -c "from shutil import copytree; copytree('examples/fulfillment/data', 'stock-check/data')"
python examples/fulfillment/workshop.py mapping stock-check
python examples/fulfillment/run.py --data stock-check/data --line SO-1043/10 --draft --lang en
~~~

Look for `PASS mapping` and a tool sequence ending in `review`. Edit **`stock-check/data/wms.csv`** only. On the second data row change `reserved` by replacing `2,1,18` with `2,0,18`. Save as UTF-8. Leave the reference, row order, revision and manifest untouched.

To see the cost of skipping reconciliation, run the offline planner first, then check the copy independently. The first command makes no inventory changes. The second **should exit with a nonzero status**.

~~~sh
python examples/fulfillment/run.py --data stock-check/data --line SO-1043/10 --draft --lang en
python examples/fulfillment/workshop.py mapping stock-check
~~~

<details>
<summary>Compare the quantities, source references and error before promising eight pieces</summary>

| Input | Free pieces in B12 | Eligible in East | Proposed | Last tool |
| --- | --- | --- | --- | --- |
| Original copy | (2 − 1) × 2 = 2 | 6 | 0 | `review` |
| Edited copy | (2 − 0) × 2 = 4 | 8 | 8 | `draft` |

The terms stayed the same. Two extra pieces closed the exact gap for an all-or-nothing order. Both results point to `source/F-0601-0955/WMS/2`. That address tells you where to look in the batch. It cannot prove the contents stayed the same.

~~~text
STOP MAPPING
  missing    lot/EAST/B12 f:reserved "1"^^xsd:integer
  unexpected lot/EAST/B12 f:reserved "0"^^xsd:integer
~~~

Read each line as subject, property and value. The reference graph says East B12 has one box reserved. That fact is `missing` from the import. The import adds an `unexpected` fact claiming zero. The suffix `^^xsd:integer` marks an integer. Only the first difference in each direction is shown. When several facts change, check that the subjects and properties match before comparing values.

The [importer](pipeline.py) checks counts, keys and fields. The [shapes](shapes.ttl) check relationships between values. Both zero and one are valid. The [exercise checker](workshop.py) has a frozen reference to compare graph facts against. `run.py` does not run that comparison. **Discard the draft.** You have no evidence that the warehouse cancelled a reservation.

</details>

### Restore and verify

Check the [reference row](data/wms.csv) and restore B12’s `reserved` to `1` in the copy. Run the first command and wait for `PASS mapping` before running the second. Expect `REVIEW`, six available, zero proposed and no draft. If both runs always showed six, check that `--data` points to the folder you edited.

~~~sh
python examples/fulfillment/workshop.py mapping stock-check
python examples/fulfillment/run.py --data stock-check/data --line SO-1043/10 --draft --lang en
~~~

**What if the warehouse really cancelled the reservation?** Obtain the new revision and batch from the warehouse. Align the cutoff, warehouse and lot, then reconcile revisions and balances before the agent calculates anything. Another copy of the suspect file provides no independent evidence. The book’s fixed reference cannot validate a new batch. Return to [Chapter 18](../../docs/en/book/18-integration.md) and check how your mapping preserves the evidence.
