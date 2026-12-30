# 8.3　一条记录能证明恰好一个吗？

[English](../../en/book/08c-cardinality.md) · [学习路线](../../../README.zh-CN.md) · [术语表](reference.md) · [按主题查阅](coverage.md)

<a name="p-5-3"></a>

借用单 L17 写了一台电钻。你要向同事保证它只借了一件工具。先尝试让同一张借用单多借一件不同的梯子。只要这样做仍然符合前提，原来的保证就缺少证据。

```mermaid
flowchart LR
    a["恰好一个"] --> b["至少一个"]
    a --> c["至多一个"]
    b --> d["一条工具记录足以证明"]
    c --> e["要排除第二个不同对象"]
```

## “几个”要数不同对象，还要问数的是哪一类

这里用 `forTool` 连接“借用事件”和“工具”。

| 表达式 | 约束 |
| --- | --- |
| `forTool min 2 Tool` | 至少有两个彼此不同、且都属于 Tool 的对象 |
| `forTool max 1 Tool` | 属于 Tool 的关系对象最多一个 |
| `forTool exactly 1 Tool` | 属于 Tool 的关系对象至少一个且至多一个 |
| `forTool exactly 1` | 不管终点属于什么类型，关系对象总数恰好一个 |

前三个叫**限定基数**，后一个是不限定具体类的基数。在案例中 `forTool` 的全局值域是 Tool，所以每个关系对象都算作 Tool。换成一个通用属性如“关联资产”时，`exactly 1 Tool` 完全允许还有一份说明书和一个充电器，只要它们不增加 Tool 的数量。

课堂中两种计数特别容易读反：

1. 看到一条边，最多只能从这条边确认至少有一个对象。不能只靠图里可见的一条边证明“恰好一个”。
2. 看到两个名称也不一定证明至少两个对象。你需要不同个体断言，或者其他能证明它们不可能相同的公理。

[完整案例](../../../examples/owl2/library.ttl) 中，`futureLoan` 是 SingleToolLoan，所以必有一件工具，但我们不知道是哪件。`loan17` 显式给出了电钻记录，不能据此推出 loan17 是 SingleToolLoan。那条“它没有借扳手”的负断言只排除一个具体候选，仍可能有其他工具。

<a name="task-08-c"></a>

**试一试 · 08-C**　业务说“一件工具恰好有一个已知服务点”。分别写出逻辑要求和提交要求。若填了两个不同的 IRI 会怎样？

<details>
<summary>需要一点提示</summary>

区分两个 RDF 节点与两个已证明不同的对象。

</details>

<details>
<summary>核对判断与理由</summary>

在简单属性上写 `keptAt exactly 1 Site`。这要求存在一个地点，也允许那个地点尚未命名。若两个值都属于 Site，上限会让它们指同一对象。若又能证明二者不同，就会冲突。要检查提交图中的值，使用 SHACL 的 `sh:minCount 1`、`sh:maxCount 1`、`sh:nodeKind sh:IRI` 和 `sh:class lib:Site`。在未合并节点的原始图上，两个不同的 IRI 会违反计数。

</details>

## 自己补一半证据

按[第 7 章](07-core-owl.md#probe)准备探针，用未改动的 `study/library.ttl` 副本问下面两个问题。第一个缺上界，第二个缺名字，所以都是 UNKNOWN。

~~~sh
java -cp study/robot.jar examples/Probe.java study/library.ttl loan17 a SingleToolLoan
java -cp study/robot.jar examples/Probe.java study/library.ttl futureLoan forTool wrench
~~~

只给 `loan17` 补一个上界。第三行指定只数 Tool 类型的对象，第四行用 `maxQualifiedCardinality` 把上限设为 1。把下面这段追加到 `study/library.ttl`，再问第一题。哪条旧事实给了下界？

~~~turtle
lib:loan17 a [ a owl:Restriction ;
    owl:onProperty lib:forTool ;
    owl:onClass lib:Tool ;
    owl:maxQualifiedCardinality "1"^^xsd:nonNegativeInteger ] .
~~~

旧的 `forTool drill` 给出至少一个，现在至多一个，合起来推出 YES。删掉追加段。换个方向验证上限，另加 `lib:futureLoan lib:forTool lib:drill, lib:wrench .`。重跑第二题得到 INCONSISTENT。文件中扳手与电钻明确不同。若换成 `drill` 与 `drillFromRepair`，完整文件中两个名字的发行方和资产编号都相同，键公理已能推出它们指同一台电钻。第二题得到 NO，因为唯一名额已经给了与扳手不同的电钻。做完删去实验行。

<a name="site-count"></a>

## 两个地点编号，Agent 能把它们合并吗？

资产台账规定，这件工具当前恰好有一个存放点，提交时必须填一个地点编号。导入后出现了东区 `eastSite` 和中转库 `depot` 两个编号。Agent 建议：“推理机说它们指同一地点，我把两条主数据合并吧。”

**不用安装软件，先在纸上判断。** 假设两个编号都指向服务点，暂时没有证据证明它们相同或不同。下面两份提交都写了两行，哪份会因编号太多被退回？哪份会让推理机判定东区和中转库是同一个地方？

| 提交 | 第一行的地点 | 第二行的地点 |
| --- | --- | --- |
| 甲 | eastSite | eastSite |
| 乙 | eastSite | depot |

<details>
<summary>分别数文件里的行、图里的值和模型中的地点</summary>

- 甲重复了同一条事实。[RDF 图是三元组的集合](https://www.w3.org/TR/rdf11-concepts/#section-rdf-graph)，重复写入这条事实仍只有一个值。甲能通过计数检查。工具没有连到中转库，无法据此判断两个编号是否指同一地点。
- 乙的原始图有两个不同的 IRI，超过了提交上限。假如“恰好一个存放点”和这两条存放关系都正确，两个编号就只能指同一地点。否则这件工具就有了两个不同的存放点。

这里的“相同”依赖于你给出的前提。有可能两条记录确实是别名，也可能有人把旧的存放记录一起导入了。推理结果本身无法帮你选定原因。

</details>

### 准备两个文件

按[第 7 章](07-core-owl.md#probe)准备 Python 环境、`study/`、JDK 17 和 `study/robot.jar`。本次从仓库原始的 [library.ttl](../../../examples/owl2/library.ttl) **另存为** `study/site-count.ttl`。[上一节](08b-restrictions.md#second-site)的副本已经声明两个地点不同，从它开始会提前遇到冲突。

**文件一，业务事实和 OWL 规则。** 在 `study/site-count.ttl` 末尾另起一行追加下段。第一句登记中转库，东区在原文件里已是分站。这里的 `unlocatedTool` 就是待核对的工具。方括号里依次写出沿哪条关系数、数哪类对象、要求恰好几个。此时还没有给这件工具填入地点编号。

~~~turtle
lib:depot a owl:NamedIndividual, lib:Site .
lib:unlocatedTool a [
    a owl:Restriction ;
    owl:onProperty lib:keptAt ;
    owl:onClass lib:Site ;
    owl:qualifiedCardinality "1"^^xsd:nonNegativeInteger
] .
~~~

**文件二，提交规则。** 新建 `study/site-shape.ttl`，只粘贴下段。`sh:targetNode` 指定本次只检查这一件工具，`sh:path` 指定检查哪个字段。最小值和最大值都设为 1，还要求值是一个 IRI，且对应服务点。东区是分站，原图里声明了分站是服务点的子类，所以它能通过类型检查。

~~~turtle
@prefix lib: <https://example.org/ontology-course/library#> .
@prefix sh: <http://www.w3.org/ns/shacl#> .

lib:LocationShape a sh:NodeShape ;
    sh:targetNode lib:unlocatedTool ;
    sh:property [
        sh:path lib:keptAt ;
        sh:minCount 1 ;
        sh:maxCount 1 ;
        sh:nodeKind sh:IRI ;
        sh:class lib:Site
    ] .
~~~

### 每次改动后都问同样两个问题

在仓库根目录**逐条运行**下面两条命令。第一条用 SHACL 检查提交图，`-i none` 关闭预推理。第二条问 HermiT “两个编号是否一定指同一个地点？” 第一条报违规时仍要运行第二条。

~~~sh
python -m pyshacl -i none -s study/site-shape.ttl study/site-count.ttl
java -cp study/robot.jar examples/Probe.java study/site-count.ttl depot same eastSite
~~~

先运行一次，找到 `Conforms: False`、`MinCountConstraintComponent`、`Focus Node: lib:unlocatedTool` 和 `Result Path: lib:keptAt`。它们告诉你哪个对象的哪个字段少了值。第二条应为 `UNKNOWN`。

**既然 OWL 要求恰好一个，地点在哪里？** 趁还没填编号，额外问下面两句。

~~~sh
java -cp study/robot.jar examples/Probe.java study/site-count.ttl unlocatedTool a StoredTool
java -cp study/robot.jar examples/Probe.java study/site-count.ttl unlocatedTool keptAt eastSite
~~~

第一句得到 `YES`。这件工具至少有一个存放点，符合 `StoredTool` 的定义。第二句得到 `UNKNOWN`。存在一个地点，仍然不能指定它就是东区。Agent 不能替你填这个编号。

### 从重复记录开始，每步只改一处

以下只改 `study/site-count.ttl`。每步保存，重跑上面的 **SHACL 和 `depot same eastSite`** 两条命令。把结果写在一起。

1. 在末尾加一行 `lib:unlocatedTool lib:keptAt lib:eastSite .`。
2. 把这行原样再写一次，得到甲。
3. 只把第二行末尾的 `lib:eastSite` 换成 `lib:depot`，得到乙。
4. 在文件一追加的地点限制中，把 `owl:qualifiedCardinality` 换成 `owl:minQualifiedCardinality`，保留数字 1。现在只要求至少一个。别改原文件中借用单的限制。
5. 另起一行追加 `lib:depot owl:differentFrom lib:eastSite .`，表示已核实两个地点不同。
6. 保留不同地点的证据，把第 4 步的谓词恢复为 `owl:qualifiedCardinality`。
7. 假设已核对调拨单，确认中转库是上月的旧地点。只删掉 `lib:unlocatedTool lib:keptAt lib:depot .`，保留中转库本身和两地不同的声明。

<details>
<summary>核对八次结果，找出哪一步让“相同”消失</summary>

表中通过表示 `Conforms: True`。`MinCount` 和 `MaxCount` 分别是缺值和超限报告中的关键词。

| 文件状态 | 原图的地点值数 | SHACL | depot same eastSite |
| --- | ---: | --- | --- |
| 初始 | 0 | MinCount | UNKNOWN |
| 1 · 只填东区 | 1 | 通过 | UNKNOWN |
| 2 · 甲，重复东区 | 1 | 通过 | UNKNOWN |
| 3 · 乙，两个编号 | 2 | MaxCount | YES |
| 4 · 只留至少一个 | 2 | MaxCount | UNKNOWN |
| 5 · 确认两地不同 | 2 | MaxCount | NO |
| 6 · 恢复恰好一个 | 2 | MaxCount | INCONSISTENT |
| 7 · 移除旧关系 | 1 | 通过 | NO |

第 3 步到第 4 步，提交的两个编号都没变。SHACL 的上限仍是 1，所以两次都报超限。撤掉 OWL 的上限后，“相同”就失去了证明。第 5 步有了明确的不同证据，才从未知变为否定。

第 6 步的 `INCONSISTENT` 会让探针以异常退出。此时只有一个名额、两条存放关系、两个明确不同的地点，这些前提无法同时成立。若第 3 步就报冲突，检查是否沿用了上一节的 `owl:differentFrom`。若第 7 步仍报超限，检查是否只删了中转库的类型，留下了工具到中转库的边。

</details>

**给 Agent 的处理原则。** 第 3 步先报告两个编号和超限原因，请负责人核对别名、调拨时间以及“一处”是否指同一时点。第 7 步有了调拨单才知道该改哪条关系。实际系统还要保留历史，按权限审批更正。不能仅凭推理结果合并地点主数据。

**换个业务。** 每笔订单恰好有一个开票客户。订单同时带有 CRM 和财务系统的两个客户 IRI。两个值都属于客户类，尚无独立的身份核验记录。OWL 推出两个编号指向同一客户，原图的 `maxCount 1` 仍失败。开票 Agent 应先做什么？

<details>
<summary>核对开票前需要的证据</summary>

暂停开票，核对订单上的开票主体和经确认的跨系统客户映射。若确为别名，按已批准的映射提交一个规范编号，保留两个来源编号的对应关系。若是不同客户，核对订单和导入记录，不能任选一个编号或把两个客户合并。

</details>

[Primer §5.3](https://www.w3.org/TR/owl2-primer/#Property_Cardinality_Restrictions) · [OWL 2 直接语义，表 4](https://www.w3.org/TR/owl2-direct-semantics/#Class_Expressions) · [SHACL 基数约束](https://www.w3.org/TR/shacl/#core-components-count)

---

[← 上一节 · 8.2　“只在分站”和“至少有一个分站”](08b-restrictions.md) · [下一节 · 8.4　枚举列出了几个不同的状态？ →](08d-enumeration.md)
