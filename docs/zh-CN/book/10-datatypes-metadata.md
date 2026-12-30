# 第十章　数据类型、注释和本体版本

[English](../../en/book/10-datatypes-metadata.md) · [学习路线](../../../README.zh-CN.md) · [术语表](reference.md) · [按主题查阅](coverage.md)

借用库想把“计划借用时长为 1 至 24 个完整小时”的借用归为短期借用。这个条件有三个需要明确的问题：谁提供时长、单位是否统一、边界是否包含 24。OWL 可以用已归一化的值做分类。计算借出和归还时间相差几小时，应由源系统或准备数据的管道完成。

<a name="p-7"></a>

## 值、数据范围和对个体的限制

```mermaid
flowchart LR
    h["计划时长"] --> a["12 小时"]
    h --> b["25 小时"]
    a --> c["存在区间内的值"]
    b --> d["这个值在区间外"]
    c --> e["推出短期"]
    d --> f["是否还有合格值？"]
```

数据**类型**给出一类值，例如整数。用约束面（facet）可以从类型中挑一个范围。比如 `minInclusive 1` 与 `maxInclusive 24` 同时限制整数。使用 `minExclusive` 或 `maxExclusive` 时，对应端点被排除。

~~~turtle
lib:ShortDurationHours a rdfs:Datatype ;
    owl:equivalentClass [
        a rdfs:Datatype ;
        owl:onDatatype xsd:integer ;
        owl:withRestrictions ( [ xsd:minInclusive 1 ] [ xsd:maxInclusive 24 ] )
    ] .
~~~

这段定义的成员是整数值。ShortLoan 的成员则是借用事件个体。完整案例把它声明成 `Loan and (durationHours some ShortDurationHours)`。12 小时落在数据范围内，`loan17` 归为 ShortLoan。25 小时这个值不在范围内，无法凭该条记录归类。由于 `durationHours` 暂时没有功能性约束，OWL 仍允许这一笔同时有一个未记录的合格值，所以这条 25 小时的断言本身也不能推出它一定不是 ShortLoan。

| 需求 | 对应方式 |
| --- | --- |
| 时长在区间内 | 数据类型限制，约束面必须受所选类型支持 |
| 状态编号只能取三个字面值 | 值的枚举 `DataOneOf`，区别于列举个体的 `ObjectOneOf` |
| 所有值都符合区间 | 数据属性上的 `only` 条件，仍要另行要求存在 |
| 至少有一个具体值 24 | 数据属性上的 `value` 条件 |
| 每个事件最多一个时长值 | 功能数据属性，比较的是数据值而非文本拼写 |
| 提交的小时数必填且在 1 至 24 之间 | SHACL 的存在、数据类型和边界约束，或业务表单校验 |

数据范围也能用交集、并集和补集组合。比如“允许 1 至 24 或 48 至 72”是两个数据范围的并集。确认工具支持你用到的数据类型和 facet。用范围推理前，顺便检查记录有没有把小时和分钟混填或把 `"12"` 当整数。

<a name="short-form"></a>

## 同一笔借用，为什么被归为短期，表单却拒收？

**先在纸上判断。** 借用库依照申请时的计划时长确定费率，归还后结算。柜台记录了 25 小时的计划。后来另一个系统又送来一个数字 1。导入程序把两个数都写进了 `durationHours`。结算 Agent 准备用短期费率。请先分别回答两问。

| 谁在问 | 需要什么证据？ |
| --- | --- |
| OWL 推理机 | 已知这是一笔借用，能否确定它至少有一个落在 1 至 24 之间的整数时长？ |
| 短期申请表 | 提交的计划时长是否恰好有一个值，而且是 1 至 24 之间的整数？ |

<details>
<summary>先决定 Agent 该怎么做</summary>

数值 1 满足 `some`，所以能推出 `ShortLoan`。表单有两处问题，计划时长栏里有两个不同的值，且 25 超出上限。Agent 应保留两条来源记录，暂停提交，查清两个数字各自表示什么。不能挑较小值、取平均或用后到的记录覆盖前一条。

</details>

### 让两种检查读取同一个文件

按[第 7 章](07-core-owl.md#probe)准备 Python 环境、`study/`、JDK 17 和 `study/robot.jar`。把仓库原始的 [library.ttl](../../../examples/owl2/library.ttl) 另存为 `study/hours.ttl`。找到已有的两行，**先不要改**。

~~~turtle
lib:loan18 a owl:NamedIndividual, lib:Loan ;
    lib:durationHours 25 .
~~~

新建 `study/short-form.ttl`，只粘贴下段。`sh:targetNode` 让这张表只检查 `loan18`，即使时长缺失也能找到它。`sh:path` 指定计划时长。把最小数量和最大数量都设为 1，要求恰好一个值。后三项检查类型和上下界。**这张表只用于短期通道。** 普通借用可以计划 25 小时。

~~~turtle
@prefix lib: <https://example.org/ontology-course/library#> .
@prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

lib:ShortForm a sh:NodeShape ;
    sh:targetNode lib:loan18 ;
    sh:property [
        sh:path lib:durationHours ;
        sh:minCount 1 ;
        sh:maxCount 1 ;
        sh:datatype xsd:integer ;
        sh:minInclusive 1 ;
        sh:maxInclusive 24
    ] .
~~~

在仓库根目录**逐条运行**下面两条命令。每次只改 `study/hours.ttl`，保存后重跑两条。第一条用 HermiT 判断分类，第二条用 pySHACL 检查提交图，`-i none` 关闭预推理。违规会使第二条命令以非零状态退出，仍可读报告。

~~~sh
java -cp study/robot.jar examples/Probe.java study/hours.ttl loan18 a ShortLoan
python -m pyshacl -i none -s study/short-form.ttl study/hours.ttl
~~~

初始应看到 `UNKNOWN` 和 `Conforms: False`。在报告里找到 `Focus Node: lib:loan18`、`Result Path: lib:durationHours`、`MaxInclusiveConstraintComponent` 和值 25。一个不合格值足以让这张表拒收。原模型仍允许另一个合格值存在，所以还不能推出“肯定不属于短期”。

### 核实第二个值的来源

1. **保留 25。** 在 `hours.ttl` 末尾另起一行追加下段。保存并重跑。看清 `Results (2)` 里的两个原因，报告顺序可能不同。

~~~turtle
lib:loan18 lib:durationHours 1 .
~~~

2. 假设已经核对原始单据，25 是计划小时数，1 是归还时记录的实际小时数。**只把刚追加的那一行替换为下面两行**，保留原计划。重跑两条命令。哪一项违规消失了？

~~~turtle
lib:actualHours a owl:DatatypeProperty .
lib:loan18 lib:actualHours 1 .
~~~

<details>
<summary>核对修复前后，决定是否可以提交</summary>

第一步是 `YES`，表单同时报 `MaxCountConstraintComponent` 和 `MaxInclusiveConstraintComponent`。第二步回到 `UNKNOWN`，只剩上限违规。`actualHours` 没有参与短期定义，表单也只数 `durationHours`。若仍有两个违规，检查原来的 `durationHours 1` 是否还在。

字段已经分清，计划仍是 25 小时。应按普通借用流程核对，不能为了让短期表单通过而改成 24。实际系统还需保留来源、单位和时间。

</details>

### 只改一个条件，区分未知、否定和矛盾

撤掉刚才的两行 `actualHours`，回到原始的 25 小时。若业务确认每笔借用最多只有一个计划时长，试着在末尾追加下面的公理。它对**所有**使用这个属性的记录生效。

~~~turtle
lib:durationHours a owl:FunctionalProperty .
~~~

先重跑一次，再保留这条公理，追加前面的 `lib:loan18 lib:durationHours 1 .`。即使第一条命令报异常，也要单独跑表单检查。

<details>
<summary>为什么一次得到 NO，另一次直接报错？</summary>

只有 25 时得到 `NO`。功能性排除了其他不同的计划时长，唯一可能的值又在范围外。表单仍只报上限违规。

同时给出 25 和 1 时，两个不同的整数不能同时是唯一值。探针以 `INCONSISTENT` 异常退出，此时不能采信分类。表单仍能独立指出数量超限和数值越界。功能性不会替你选择哪个数才是真的，也不要求字段必填。

</details>

### 自测边界和引号

重新从原始案例复制出 `study/hours.ttl`，不要保留功能性或第二个值。每次只替换 `loan18` 记录中 `durationHours` 后的 `25`，分别试 `0`、`1`、`24` 和 `"24"`。最后试留空，把整段 `loan18` 改为一行 `lib:loan18 a owl:NamedIndividual, lib:Loan .`，注意末尾的句点。每次都运行两条命令。

<details>
<summary>对照五次输出，找出应该先修的字段</summary>

| 填入的值 | HermiT | 表单报告关键词 |
| --- | --- | --- |
| `0` | UNKNOWN | MinInclusive |
| `1` | YES | 通过 |
| `24` | YES | 通过 |
| `"24"` | INCONSISTENT | Datatype、MinInclusive、MaxInclusive |
| 缺失 | UNKNOWN | MinCount |

Turtle 中 `24` 是整数，`"24"` 是字符串。完整模型给 `durationHours` 定了整数值域。字符串与它冲突。随书的 pySHACL 还会报告两个边界比较失败，因为它无法拿字符串和整数做这种比较。先查导入类型，再检查数值。不要把三条报告误读成三个独立的数据错误。

</details>

**换到配送业务。** 加急通道接受 1 至 24 个整小时的承诺时长。已完成的配送单里有 `promised_minutes = 1500` 和 `actual_minutes = 60`。Agent 能把第二个数换算成 1 小时，据此核销加急费吗？若承诺改为 1,440 分钟呢？

<details>
<summary>核对字段、单位和审批边界</summary>

先按字段分开，再换算单位。承诺 1,500 分钟是 25 小时，实际 60 分钟是 1 小时。只能用承诺值检查加急条件。1,440 分钟正好是 24 小时，满足时长条件。若分钟数除不尽 60，先确认业务如何处理非整小时。通过时长检查也不能替代审批。

</details>

[OWL 数据属性公理](https://www.w3.org/TR/owl2-direct-semantics/#Data_Property_Expression_Axioms) · [SHACL 数量](https://www.w3.org/TR/shacl/#core-components-count) · [SHACL 边界](https://www.w3.org/TR/shacl/#core-components-range)

<a name="p-8-1"></a>

## 三种注释分别给谁看

| 注释对象 | 适合记录什么 |
| --- | --- |
| 实体 | 名称、同义词或供人判断的定义，如 Tool 的双语标签 |
| 公理 | 为什么说电动工具是工具，哪个规范或会议确认了它 |
| 本体文档 | 标题、维护者、版本描述和变更声明 |

[案例](../../../examples/owl2/library.ttl) 用 `owl:Axiom` 节点引用被注释的三元组，分别指明源、属性、目标，再记录 `sourceNote`。原来的子类三元组仍然在模型中。直接语义下，删掉来源注释不会改变子类推理；这提醒你另写清楚“把供应商字段认作电动工具”到底依赖审校政策，还是已经表达成了正式公理。

<a name="p-8-3"></a>

## 声明、标识与导入要分开

- **实体声明**说明一个 IRI 是类、命名个体、对象属性、数据属性、注释属性或数据类型。声明一个类不等于断言某个成员。把实体种类写清楚也让编辑器能按正确的语法解析。
- **本体 IRI**用来标识一套本体。**版本 IRI**标识其中一个版本。把文件从 `ontology.ttl` 改名并不等于更换本体 IRI。案例里 `owl:versionInfo "1.0"` 供人阅读，具体版本由 `owl:versionIRI` 标识。
- **前缀**是本文件的缩写。写了外部的前缀或引用了别人的 IRI，单凭这些还没有导入外部公理。
- **`owl:imports`** 才把依赖本体纳入推理范围，包含其传递导入。需要可复现时，固定依赖版本，并用本地 catalog 把版本 IRI 映射到受控文件。检查载入的闭包，防止上游升级悄悄改变推论。
- **兼容性信息**可以记录 `owl:priorVersion`、`owl:backwardCompatibleWith`、`owl:incompatibleWith`。把这些当成维护方的版本说明，实际兼容性要用下游查询与推理回归验证。

**练习。** 维护方把旧版本里互斥的 Tool 和 Site 改成允许重叠，并贴上“向后兼容”的说明。你用什么测试来审查？

<details>
<summary>需要一点提示</summary>

把同一个对象放进原先不能重叠的两个类，分别在两个版本中试一次。

</details>

<details>
<summary>核对判断与理由</summary>

在旧版里把同一个体声明为 Tool 和 Site 会造成不一致。新版可能让原来应报错的情况变成一致。用这条反例检查语义行为，并测试下游的校验和查询是否依赖这条互斥公理。

</details>

<a name="p-8-2"></a>

### 换了文件名，依赖跟着换吗？

一组人用 `tools:` 缩写词汇，另一组用 `lib:`。如果展开后的 IRI 相同，两组仍然在说同一个名字。反过来，即使文件名和前缀都不变，换掉导入版本也可能引入一条新的互斥公理。排查时记录本体 IRI、版本 IRI、实际载入的文件，再用本章的重叠反例比较结果。

[Primer §7](https://www.w3.org/TR/owl2-primer/#Advanced_Use_of_Datatypes) · [Primer §8.1](https://www.w3.org/TR/owl2-primer/#Annotating_Axioms_and_Entities) · [Primer §8.2](https://www.w3.org/TR/owl2-primer/#Ontology_Management) · [Primer §8.3](https://www.w3.org/TR/owl2-primer/#Entity_Declarations) · [OWL 2 Structural Specification](https://www.w3.org/TR/owl2-syntax/)

---

[← 上一节 · 第九章　让属性自己参与推理](09-property-rules.md) · [下一节 · 10.2　从真实本体借用观测模型 →](10b-observations.md)
