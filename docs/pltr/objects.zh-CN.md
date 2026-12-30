# 1 · 两批 B11 是同一批货吗？

[English](objects.md) · [专题目录](README.zh-CN.md) · [下一节 · 接数据](data.zh-CN.md)

打开[仓库导出表](../../examples/fulfillment/data/wms.csv)。第一行数据说 B11 有 7 件，已占 3 件。最后一行说 B11 有 30 件，已占 0 件。假如程序用 `lots["B11"] = row` 逐行读取，最后一次赋值会盖掉第一次。东仓销售可能看见 30 件，整批订单都能答应了。

先问仓管员“同一串编号在什么范围内唯一？”本例在**仓库内**唯一。按 `EAST/B11` 和 `WEST/B11` 存，再把两行的读取顺序颠倒，东仓仍应得到 4 件。这个能反复验证的约定，是设计本体的第一步。

## 从表格走到对象

[Core concepts](https://www.palantir.com/docs/foundry/ontology/core-concepts/) 用表、行、列、单元格和连接帮助入门。逐一把术语换成你会问仓管员的话。

| 问题 | Foundry 术语 | 在本案中的含义 |
| --- | --- | --- |
| 每一行究竟代表什么？ | Object type 对象类型 | `StockLot` 表示一个仓库的一批实物。来一份更新不会自动多出一批。 |
| 正在查哪一个？ | Object 对象实例 | `EAST/B11`。修正数量后仍是它。 |
| 记录了什么，当前值是多少？ | Property 属性与 property value 属性值 | `onHand` 是字段，`7` 是值，单位取自商品目录。 |
| 想一起查看哪些对象？ | Object set 对象集合 | 东仓的四个批次。附加放行和规格条件后只剩两个。集合成员可以改变。 |
| 哪两类事物能连，实际连了谁？ | Link type 连接类型与 link 连接 | 订单行属于客户。`SO-1042/10` 这一行属于 `C17`。 |
| 允许一次改变什么？ | Action type 动作类型与 action 动作 | `SubmitDraft` 规定怎样提交草案。销售今天提交 D1 是一次具体执行。 |

**主键、标题和 API 名分开选。** 在整理数据时生成一列稳定的 `lotId` 作为主键，标题可显示“东仓 · B11”。程序用类型的 API 名 `StockLot` 找到这类对象。改显示语言时身份应该保持不变。下游代码依赖 API 名，改它要做兼容测试。参考[创建对象类型](https://www.palantir.com/docs/foundry/object-link-types/create-object-type/)和[类型元数据](https://www.palantir.com/docs/foundry/object-link-types/object-type-metadata/)。

这里假设仓库代码稳定、批号不复用、两段都不含分隔符。若工厂每年重发 B11，需加入稳定的生产批次标识。若整批货会迁仓且要追踪原批次，就把“生产批次”和“某仓的库存余额”拆开。**用什么做主键取决于业务希望哪件事物的身份持续不变。**

## 先画能回答问题的路径

~~~mermaid
flowchart LR
    C["Customer · C17"] --- L["OrderLine · SO-1042/10"]
    L -->|取货仓| W["Warehouse · EAST"]
    L -->|要求| S["Specification · F7"]
    B["StockLot · EAST/B12"] -->|所在仓| W
    B -->|对应商品| K["SKU · FILTER-B"]
    K -->|获准用于| S
    L -.-> D["Draft · D1"]
    D -.-> I["DraftLine · D1/2 · 2 件 · v18"]
    I -.-> B
~~~

沿实线走两遍。先看订单行和批次是否连到同一仓，再看批次经过商品能否连到订单要求的规格。仍需另查放行状态。虚线是建议在应用中持久化的草案，当前实验只在内存里生成分配明细。

[连接类型](https://www.palantir.com/docs/foundry/object-link-types/link-types-overview/)可以从两端走。一个客户可以有多条订单行，本例中每条订单行只属于一个客户。在订单行保存客户键，对到客户主键，就能从 C17 反查所有订单行。无需反向再造一条关系。多对多也可用[连接表](https://www.palantir.com/docs/foundry/object-link-types/create-link-type/)，例如未来同一商品允许用于多种规格，同一规格也可选多种商品。

**哪种关系值得升成对象？** “草案 D1 用了 B12”回答不了用了几件、依据哪版库存。把分配记录建为 `DraftLine`，连接 D1 与 B12，保存 `units=2`、`expectedVersion=18`。B12 更新到 19 时，D1 仍能解释当初为何要 2 件。把这些数字写回批次会让下一张草案覆盖上一张的依据。

## 三种复用，分别省了什么

- [共享属性](https://www.palantir.com/docs/foundry/object-link-types/shared-property-overview/)复用同一含义和元数据。订单创建时间和草案创建时间都指该记录的创建时刻时，可以共用 `createdAt`。不要因为同为整数就把箱数和件数当成同一属性。
- [值类型](https://www.palantir.com/docs/foundry/object-link-types/value-types-overview/)为基础类型附加领域含义和约束。例如给字符串加仓库码格式约束。格式通过仍需检查仓库存在。先核对空间支持情况，文档列明 Default ontology 不支持值类型。
- [接口](https://www.palantir.com/docs/foundry/interfaces/interface-overview/)让不同对象按同一组能力被使用。如果发货草案和调拨草案都要进待审列表，可抽出 `Reviewable`，要求提供提交人、提交时间和状态。审批规则仍可各自不同。只有一种草案时先保留具体类型。

## 和主课的本体有什么关系？

[OWL 2](https://www.w3.org/TR/owl2-primer/)给公理定义逻辑语义。[实验词表](../../examples/fulfillment/model.ttl)写明“已认证的批次属于已放行批次”，所以推理能给 B12 增加放行证据。Foundry 中给对象增加 `status` 字段，只定义了可记录的属性。要得到同样的判断，设计者还要在转换或函数里实现并测试这条规则，或接入已有的推理结果。也不能靠声明 OWL 子类自动生成审批和库存锁。

<details>
<summary>自测 · 把版本号放进库存主键，今天的 v18 和明天的 v19 就都能查到了。哪里有风险？</summary>

这样建的是两次观察。若应用仍把每个对象当成当前余额求和，就会重复计数。可以保留一个当前批次对象，再把历史放进按批次与版本识别的观察记录。若只保留历史表，就要先明确截止时间、唯一版本及冲突处理，再取每批一条。

</details>

[下一节 · 从四份数据还原 6 件](data.zh-CN.md)
