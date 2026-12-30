# 2 · 为什么 21 件只剩 6 件？

[English](data.md) · [专题目录](README.zh-CN.md) · [上一节](objects.zh-CN.md) · [下一节 · 审批](actions.zh-CN.md)

销售后台说 6 件，刚接入的 Agent 算出 5 件。两边读到的库存表逐字相同。先找哪一行能解释这一件差额。

## 先确定一行的含义和负责的人

| 源记录 | 一行代表什么 | 映射到哪里 | 上线前请负责人回答 |
| --- | --- | --- | --- |
| [ERP 订单](../../examples/fulfillment/data/erp.csv) | 单号和行号共同识别的一项需求 | `OrderLine` 连客户、仓库和规格，`units` 为件 | 能否跨仓？为什么同一单的 10、20 行不能相加？ |
| [CRM 条款](../../examples/fulfillment/data/crm.csv) | 每个客户一条当前政策 | `Customer.partialAllowed` | 空值表示禁止还是还没同步？本例遇到空值停止。 |
| [产品目录](../../examples/fulfillment/data/catalog.csv) | WMS 物料码对应的商品、适用规格与包装 | `SKU` 连规格，还提供每包装件数 | 一码匹配两条有效记录时谁裁决？ |
| [WMS 库存](../../examples/fulfillment/data/wms.csv) | 每仓每批当前余额 | `StockLot` 连仓库和商品，保留状态、在库、占用、版本 | 占用数和在库数是否同单位？允许拆箱吗？ |

WMS 是仓库管理系统。这里假设两个数量都用目录指定的单位，统一换算成件后可按件分配。若只许整箱交付，单有 `pieces_per_unit` 还不够，分配函数要约束整箱倍数。拿一箱两件、只剩一件需求就能测出差异。

## 手算，再沿着证据走回去

`SO-1042/10` 要东仓 F7。每批先算 `(在库 − 已占) × 每单位件数`，再判断放行和适配。只看东仓。

| 批次 | 空闲件数 | 质量依据 | 目录依据 | 计入 |
| --- | ---: | --- | --- | ---: |
| B11 | (7 − 3) × 1 = 4 | INSPECTED | M-A → FILTER-A → F7 | 4 |
| B12 | (2 − 1) × 2 = 2 | CERTIFIED | M-B → FILTER-B → F7 | 2 |
| B13 | (9 − 0) × 1 = 9 | HOLD，隔离 | M-A → FILTER-A → F7 | 0 |
| B14 | (6 − 0) × 1 = 6 | INSPECTED | M-C → FILTER-C → F9 | 0 |

合计空闲 21，能用于这张单的是 6。**5 是怎么来的？** 如果把 B12 剩下的 1 箱当成 1 件，刚好得到 4 + 1。先比 B12 的中间值和单位，再判断是否为这个原因。若得到 12，另一个嫌疑是把已放行的 F9 也加了进来。用差额提出假设，再用行级证据排除。

顺着[转换代码](../../examples/fulfillment/pipeline.py)的 `ingest` 查 B12。它读到 `CERTIFIED`，并用 M-B 找到 FILTER-B。[OWL 规则](../../examples/fulfillment/model.ttl)从认证推出放行，又沿 `hasSKU → approvedFor` 推出 `matchesSpec F7`。[批次查询](../../examples/fulfillment/lots.rq)把两条证据分别标为真假，保留没能通过的行。若一开始就只返回合格批次，销售便看不见 B13 为什么消失了。

## 在 Foundry 中从数据走到可用对象

这是按官方组件设计的搭建顺序，可在纸上评审。租户中的菜单与可用功能可能不同。

1. 用 [Data Connection](https://www.palantir.com/docs/foundry/data-connection/overview/) 接入来源。把每批次的截止时间、源行数和是否完整写入交付约定。四份文件都到了，也有可能读到昨天的目录。
2. 用 [Pipeline Builder](https://www.palantir.com/docs/foundry/pipeline-builder/overview/) 统一代码、单位和主键。验证每条库存能且只能匹配一条商品。若 M-B 在目录重复，连接后 B12 可能贡献 4 件。把异常交给目录负责人，别靠去重掩盖异议。
3. 在 Ontology Manager [新建对象类型](https://www.palantir.com/docs/foundry/object-link-types/create-object-type/)，选清洗后的库存作数据源，挑选属性，指定主键和显示标题，配置安全策略并保存变更。向导里的 Create 只暂存更改。再为商品建类型，按 `skuId` [配置连接](https://www.palantir.com/docs/foundry/object-link-types/create-link-type/)。验收时从 B12 点到 FILTER-B，再反查关联批次。
4. 让对象可查。[Object Storage v2 的索引](https://www.palantir.com/docs/foundry/object-indexing/overview/)支持批量、流式等路径。确认源更新时间和对象实际可见时间。若源中 B12 已是 19、页面仍是 18，先查[数据血缘](https://www.palantir.com/docs/foundry/data-lineage/overview/)与索引进度。血缘帮你找上游，具体是哪条记录还需保留业务键、批次和版本。
5. 划定更新权。让 WMS 负责库存余额，销售改草案。若源更新和用户编辑落在同一对象，要核对[冲突处理策略](https://www.palantir.com/docs/foundry/object-edits/how-edits-applied/)。假如手工把 B12 改成可用，随后质检隔离了它，哪一方生效必须有明确的测试。

**哪些值可以存下来？** 包装换算可随这版目录和库存预计算。“适用于这张单”还依赖规格、时间和仓库。把这个结论永久存成批次上的 `eligible=true`，下一张 F9 单就可能错误使用 F7 批次。[结构设计指南](https://www.palantir.com/docs/foundry/ontology/ontology-structural-guidance/)区分预计算与运行时派生。需要复盘时，把当时的输入版本和结果一起记在决策记录上。

## 同一客户有两份合同怎么办？

基础实验把拆单条款放在客户上。现在 C17 的项目 A 在 10:00 换版，项目 B 仍要求整单。先把 `ContractVersion` 单独建成对象，包含客户、项目、起止时间和拆单条款。订单先按客户和项目找候选，再按 `生效时刻 ≤ 决策时刻 < 到期时刻` 选唯一版本。零份或多份时，暂停报价。

按[首页](../../README.zh-CN.md#跑一次实验)装好依赖，在仓库根目录运行[合同实验](../../examples/fulfillment/contracts.md#简体中文)。

~~~sh
python examples/fulfillment/contracts.py --lang zh
~~~

<details>
<summary>库存是 09:55 的，决策时间是 10:00。先预测 A、B、C、D，再看答案。</summary>

A 命中 A-2，允许先备 6 件。按库存时间会错选 A-1。B 命中 B-1，明确建议 0。C 缺合同，D 同时命中两份。后两种都没有建议数量。把它们也显示成 0 会让数据缺失伪装成业务决定。

</details>

[下一节 · 谁可以让草案生效？](actions.zh-CN.md)
