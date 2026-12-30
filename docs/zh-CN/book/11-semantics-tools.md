# 第十一章　选择语义、语言子集和工具

[English](../../en/book/11-semantics-tools.md) · [学习路线](../../../README.zh-CN.md) · [术语表](reference.md) · [按主题查阅](coverage.md)

你拿到一个 Turtle 文件，RDF 解析成功。接下来要问两件事：它表达的本体符合哪些结构要求，以及你选的工具能回答哪些推理问题。文件保存成 `.owl` 或 `.ttl` 不会替你做这个判断。

**带着一个问题读本章。** 两套模型都能找出要复核的订单，为什么只有一套能解释原因？可以先做[订单复核实验](#review-queue)的纸上预测，再回来选择工具。

<a name="p-9"></a>

## 直接语义和基于 RDF 的语义

**OWL 2 DL** 对本体的语法结构提出全局限制。满足这些限制时，可以用**直接语义**理解本体。它以个体、集合和关系解释各种公理，支持可判定的标准推理任务。例如，在理论上可以判断一个本体是否一致，或一个类是否可满足，实际成本随模型和数据增长。

**基于 RDF 的语义**从 RDF 图出发给 OWL 词汇赋予含义，允许更自由的元建模。通常说的 **OWL 2 Full** 对应在这一语义下解释的 OWL，没有 DL 的结构限制，对完整语言不存在通用的可判定推理过程。符合 DL 结构的本体也可以从 RDF 的角度看。要精确比较某条结论，先说清采用的语义。

举一个常见的设计问题。你想把“电动工具”既作为资产分类中的一个类，又作为“由编辑员负责维护的目录条目”这个对象。在 DL 中，有些类型组合可以使用同一个 IRI，称为 **punning**。类和个体按不同角色解释。给目录条目加“维护人 Jo”，不会把 Jo 变成所有电动工具的维护人。若两种角色要显式关联，实践中也可分别命名，并加带清楚含义的连接。DL 不允许同一个 IRI 在对象属性、数据属性、注释属性这三种角色中混用，也不允许把它同时当作类和数据类型。

## 按实际工作负载选 Profile

```mermaid
flowchart LR
    w["最费力的工作"] -->|概念分类| a["先评估 EL"]
    w -->|重写关系库查询| b["先评估 QL"]
    w -->|规则补全图| c["先评估 RL"]
    a --> d["检查实际公理和预期结论"]
    b --> d
    c --> d
```

<a name="p-10-1"></a>

**EL**　要给几十万种设备整理父类，先拿交集和存在限制的定义试分类。若某定义要求恰好一个部件，必须再检查表达能力。

<a name="p-10-2"></a>

**QL**　历史借用数据还在关系库，希望从“电动工具”查到它的子类实例。尝试把类型层级纳入查询重写，再核对返回的记录。

<a name="p-10-3"></a>

**RL**　每夜在 RDF 图上按规则补齐逆向关系，再用普通查询读结果。第 12 章演示这种流程。检查规则结果与检查文件是否符合语言子集是两项工作。

| 语言子集 | 常见工作负载 | 先检查什么 |
| --- | --- | --- |
| EL | 庞大的概念层级，需要频繁做分类。常见的是大量交集和存在限制 | 如果需要任意并集、补集或基数等构造，已有的表达式可能无法留在 EL |
| QL | 实例主要在关系库，靠查询重写在原数据上回答问题 | 先明确需要回答的查询。不能把 DL 的任意公理都交给重写引擎 |
| RL | RDF 图上的规则推理与可物化事实 | 分清“执行了 RL 规则”与“本体通过 RL 结构检查” |

可以先用小数据集验证推理答案，再看实际规模下的时延。选 Profile 时，收集你已经用到的构造和真正需要的能力问题，再跑 Profile 检查。当前完整案例用到了功能性、链、等价中的存在限制以及限定基数，使用的是经检查的 OWL 2 DL。原来的命令行快速实验只展示 RL 规则能推出的结果。规则执行成功不证明该文件符合 RL，也不代表已完成 DL 级别的完整一致性检查。

<a name="p-11"></a>

## 选择正确的工具观察正确的事

| 你要解决的问题 | 工具与验收方式 |
| --- | --- |
| 查看某个类的定义和个体类型 | 第一次用 Protégé，先跟[小模型图解](14-protege.md#gui)走到“查实例”。再单独打开本章的[完整案例](../../../examples/owl2/library.ttl)，在同一窗口比较 `drill` 启动 HermiT 前后的类型 |
| 判断模型是否属于某 Profile | 用 OWLAPI 的 Profile 检查或 ROBOT `validate-profile`，读取违规公理 |
| 分类、检查一致性或验证具体蕴涵 | 用支持所需构造的推理机，例如 HermiT。对照[实测案例](../../../examples/owl2/README.md) |
| 在 RDF 图里找匹配行 | 用 SPARQL，并明确查询的是原图、推理后的图还是支持蕴涵的查询服务 |
| 验证用于交换的图 | 用 pySHACL 或支持所需 SHACL 功能的验证器，读取焦点节点和违规属性 |

## 第一次排错按什么顺序做

1. **能否加载。** 查语法、前缀展开后的 IRI、导入文件是否真正载入。
2. **是否支持。** 查 Profile、工具支持的构造和数据类型。能打开文件不代表推理机支持所有构造。
3. **是否一致。** 在不一致模型里先找矛盾公理。类为空时，看是不可满足的类，还是已经有个体把这个冲突带到全局。
4. **该不该推出。** 用两三条前提手算预期，想一个反例。尤其检查箭头方向、等价和子类、同一与不同。
5. **是否查得出来。** 确认 SPARQL 数据集中有推理结果，或使用对应蕴涵机制。推理机能证明的结论未必被保存成三元组。提交报错时单独看 SHACL 结果。

**自测。** 在 Protégé 中看到了电钻属于 StoredTool，但用普通 RDFLib 查询源 Turtle 得到零条。先改类定义，还是先检查数据集？

<details>
<summary>需要一点提示</summary>

列出两种工具各自读取的输入，找出哪一份实际包含推断后的类型。

</details>

<details>
<summary>核对判断与理由</summary>

先检查是否查询了包含推理事实的图，查询模式有没有使用相同的命名空间和属性方向。这里完全可能没有本体定义上的问题。

</details>

## 用一份文件区分三种“没找到”

按[第 7 章](07-core-owl.md#probe)准备 Python 环境、JDK 17 和 `study/robot.jar`。若改过 `study/library.ttl`，先备份，再从 `examples/owl2/library.ttl` 复制原版到这个位置。`init` 会保留旧文件。把下面的查询存为 `study/stored.rq`。

~~~sparql
PREFIX lib: <https://example.org/ontology-course/library#>
SELECT ?tool WHERE { ?tool a lib:StoredTool }
ORDER BY ?tool
~~~

~~~sh
java -jar study/robot.jar validate-profile --profile DL --input study/library.ttl
python examples/practice.py query study/library.ttl study/stored.rq
python examples/practice.py query study/library.ttl study/stored.rq --rl
java -cp study/robot.jar examples/Probe.java study/library.ttl drill a StoredTool
java -cp study/robot.jar examples/Probe.java study/library.ttl unlocatedTool a StoredTool
~~~

- `validate-profile` 检查结构能否按 OWL 2 DL 处理。原版通过，依然没有回答谁是已存放工具。把两个已知不同的常设点同时给电钻，结构仍可以合规，逻辑却冲突。
- 第一次查询 0 行。原文没有把任何个体直接写成 StoredTool。启用规则后得到三行，drill、drillFromRepair 和 wrench。其中两行是同一台电钻的两个名字。若你要数实物，先回看第 9 章的身份规则。能在这道题上补出事实，无法保证规则覆盖整份本体的全部构造。
- 两次探针分别得到 YES 和 UNKNOWN。若目标是确定“某工具肯定没有存放点”，只靠结果表里没有它就下结论，会在第二个个体上出错。选工具前先写好你要哪种证据。

如果第一步通过而规则查询为空，逐字比较前缀，再查数据和定义是否在同一张图。若结构检查失败，先定位违规公理，再讨论推理结果。

<a name="review-queue"></a>

## 名单一样，Agent 能写出一样的复核原因吗？

运营给了两条规则。地址冲突的订单要复核，付款被冻结的订单也要复核。A 有地址冲突。B 已经在复核名单上，支付系统明确确认 B 没有付款冻结。

**先在纸上判断。** A 和 B 谁该进名单？Agent 能给 B 填上“地址冲突”吗？再加一句“所有进入名单的订单都至少符合上述一种情况”，哪一个答案会变？

<details>
<summary>先用一个反例检查自己的推理</summary>

两次都是 A 和 B。第一次，B 也可能只因超出信用额度而进入名单。这个解释满足原先的两条规则，所以不能确定 B 有地址冲突。加上最后一句后，这个解释就行不通了。B 至少满足两项之一，又明确排除了付款冻结，因此可以推出地址冲突。

先向业务方核实这两个条件是否覆盖全部复核订单。自动填错原因，可能把本应由信用团队核查的订单转给了地址审核员。

</details>

### 先看现有样例为什么会让人误判

加上 `--rl` 后，程序对图执行一组规则，查到了三行。能据此宣布 `library.ttl` 符合 OWL 2 RL 吗？在仓库根目录单独运行这条检查。这里**预期返回非零退出码**。

~~~sh
java -jar study/robot.jar validate-profile --profile RL --input study/library.ttl
~~~

找到报告中的 `OWL 2 RL` 和 `NOT in profile`。在多条违规里搜索 `ObjectUnionOf` 和 `BorrowableToolKind`，再对照 [library.ttl](../../../examples/owl2/library.ttl) 中的 `owl:unionOf` 和 `owl:equivalentClass`。这条定义要求一个类**恰好等于**另两个类的并集。要弄清违规的是哪部分，先用两个订单把这一处结构单独拿出来。原文件还有其他违规，保留它不动。

### 只改变一条公理的方向

把下面的独立模型存为 `study/review.ttl`。它沿用探针要求的 `lib:` 命名空间，订单都是同一时刻的合成快照。`NoPaymentHold` 与 `PaymentHold` 互斥，B 的最后一个类型给出了明确的排除证据。

~~~turtle
@prefix lib: <https://example.org/ontology-course/library#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .

lib:AddressConflict a owl:Class .
lib:PaymentHold a owl:Class .
lib:NoPaymentHold a owl:Class ; owl:disjointWith lib:PaymentHold .
lib:ManualReview a owl:Class .

[ a owl:Class ; owl:unionOf ( lib:AddressConflict lib:PaymentHold ) ]
    rdfs:subClassOf lib:ManualReview .

lib:orderA a owl:NamedIndividual, lib:AddressConflict .
lib:orderB a owl:NamedIndividual, lib:ManualReview, lib:NoPaymentHold .
~~~

方括号里的类是“地址冲突或付款冻结”的并集，两个条件也可以同时成立。它在 `rdfs:subClassOf` 左边，读作“满足任一条件就要复核”。把名单查询存为 `study/review.rq`。

~~~sparql
PREFIX lib: <https://example.org/ontology-course/library#>
SELECT ?order WHERE { ?order a lib:ManualReview }
ORDER BY ?order
~~~

逐行运行下面五条命令。前两条分别查原图和规则补全后的图。第三条用 HermiT 追问 B 的具体原因。最后两条只检查模型的结构，分别按 DL 和 RL 的要求检查。

~~~sh
python examples/practice.py query study/review.ttl study/review.rq
python examples/practice.py query study/review.ttl study/review.rq --rl
java -cp study/robot.jar examples/Probe.java study/review.ttl orderB a AddressConflict
java -jar study/robot.jar validate-profile --profile DL --input study/review.ttl
java -jar study/robot.jar validate-profile --profile RL --input study/review.ttl
~~~

1. **原样运行。** 原图只写了 B 在名单里。启用规则后，A 也出现。探针返回 `UNKNOWN`，两个结构检查都通过。
2. **改一个词。** 只在 `review.ttl` 里把 `rdfs:subClassOf` 改成 `owl:equivalentClass`，保留并集的位置和两笔订单。复核名单现在也能反向推出“至少有一项原因成立”。重跑五条命令。最后一条应报告违规。
3. **撤回一项证据。** 保留等价定义，只从 B 那一行删去 `, lib:NoPaymentHold`，保留句点和上面的类声明。重跑。没有写付款冻结，能代替明确排除冻结吗？

<details>
<summary>逐列核对三次运行，读懂最后一条命令的报错</summary>

| 模型 | 原图名单 | `--rl` 名单 | HermiT 能推出 B 有地址冲突吗？ | DL 检查 | RL 检查 |
| --- | --- | --- | --- | --- | --- |
| 只给出触发条件 | B | A、B | `UNKNOWN` | 通过 | 通过 |
| 两项覆盖全部，已排除冻结 | B | A、B | `YES` | 通过 | 失败 |
| 两项覆盖全部，冻结情况未知 | B | A、B | `UNKNOWN` | 通过 | 失败 |

第三次，B 也可能仅因付款冻结进入名单。`UNKNOWN` 意味着还不能确认或排除地址冲突。第二次和第三次的公理形式相同，结构检查结果也相同。

后两次用本书的 ROBOT 1.9.11 会看到 `NOT in profile`，退出码为 1。顺着 `EquivalentClasses` 找到 `ObjectUnionOf`。RL 允许这里的并集出现在子类公理的左边，却不允许它直接用在等价类公理里。可对照 [W3C 的类表达式规则](https://www.w3.org/TR/owl2-profiles/#Class_Expressions_3)和[公理规则](https://www.w3.org/TR/owl2-profiles/#Axioms_3)。若报 `Unable to access jarfile`，检查文件路径，此时还没得到模型检查结论。

</details>

**再追一层证据。** 恢复第二次的模型，只把 `review.rq` 里的 `lib:ManualReview` 换成 `lib:AddressConflict`。重跑带 `--rl` 的查询和探针。本书的规则实现只列 A，HermiT 对 B 仍返回 `YES`。这个结论要结合“二选一或两者都有”和“已排除其一”才能得到。本例的规则没有补出这一步，不能用缺行来否定 B 的地址冲突。做完把查询和模型恢复到第一版。

**交给 Agent 前做决定。** 如果业务只承诺两种情况都要复核，保留单向规则，B 的原因待核实。即使查询结果满足了名单需求，也要单独测试原因。如果业务确认覆盖全部，又要求自动解释 B，就要保留反向含义，使用能证明它的推理流程。为通过 RL 检查而删掉这个方向，会改变业务答案。推断出一个原因也没有授予 Agent 改单或解除冻结的权限。

[Primer §9](https://www.w3.org/TR/owl2-primer/#OWL_2_DL_and_OWL_2_Full) · [Primer §10.1](https://www.w3.org/TR/owl2-primer/#OWL_2_EL) · [Primer §10.2](https://www.w3.org/TR/owl2-primer/#OWL_2_QL) · [Primer §10.3](https://www.w3.org/TR/owl2-primer/#OWL_2_RL) · [Primer §11](https://www.w3.org/TR/owl2-primer/#OWL_Tools) · [OWL 2 Profiles](https://www.w3.org/TR/owl2-profiles/) · [RDF-Based Semantics](https://www.w3.org/TR/owl2-rdf-based-semantics/) · [ROBOT Profile 检查](https://robot.obolibrary.org/validate-profile.html)

---

[← 上一节 · 10.2　从真实本体借用观测模型](10b-observations.md) · [下一节 · 第二阶段过关　修好一份能打开的错误本体 →](11b-repair.md)
