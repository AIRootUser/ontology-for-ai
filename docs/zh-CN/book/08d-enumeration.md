# 8.4　枚举列出了几个不同的状态？

[English](../../en/book/08d-enumeration.md) · [学习路线](../../../README.zh-CN.md) · [术语表](reference.md) · [按主题查阅](coverage.md)

<a name="p-5-4"></a>

借用库的盘点表只提供“在架、借出、维修”三个选项。我们想让推理机知道状态范围。先看[完整案例](../../../examples/owl2/library.ttl)里这一小段。

~~~turtle
lib:InventoryState a owl:Class ;
    owl:equivalentClass [
        a owl:Class ;
        owl:oneOf ( lib:onShelf lib:checkedOut lib:underRepair )
    ] .
~~~

```mermaid
flowchart LR
    s["盘点状态"] -->|候选| a["在架"]
    s -->|候选| b["借出"]
    s -->|候选| c["维修"]
```

图中的线表示类成员，读作“这三个名字指向的对象，合起来正好是所有盘点状态”。用 Manchester 写就是 `{onShelf, checkedOut, underRepair}`。

## 归还的工具，能直接转维修吗？

一件工具已归还，库管还没检查。扫码系统送来新代码 `awaitingInspection`（待检）。维修系统只认识上面的三个状态。Agent 把“待检”翻译成“维修”，就会触发派工。**仅凭旧模型就能派工吗？**

把上面的 `owl:oneOf` 和[完整案例](../../../examples/owl2/library.ttl)末尾附近的这段放在一起读。

~~~turtle
[] a owl:AllDifferent ;
    owl:distinctMembers ( lib:onShelf lib:checkedOut lib:underRepair ) .
~~~

- `owl:oneOf` 配合等价类，规定盘点状态的全部成员。若声明待检也是盘点状态，它就必须指向名单里的某一个对象。这里的名单是封闭的，其他没写出的事实仍可以未知。
- `owl:AllDifferent` 要求 `owl:distinctMembers` 里的对象两两不同。这条保证三个旧状态互不相同。待检还没写进这个列表，单独取个新名字不能证明它独立。

<a name="task-08-d"></a>

**试一试 · 08-D**　不用安装。写下三个候选，假设待检属于盘点状态。先只知道这个事实，再排除在架、借出，最后再排除维修。每次回答两问。待检和维修一定相同吗？只收三个旧代码的表单会接受 `awaitingInspection` 吗？

<details>
<summary>提示</summary>

每次划掉已经排除的候选。第二问直接在表单的代码表里查提交的标识。推理机不会替你改写扫码记录。

</details>

<details>
<summary>对照三次判断，决定能否派工</summary>

三个候选时无法锁定维修，剩一个时必然是维修，一个都不剩时前提相互矛盾。表单三次都拒收。第二次的推断取决于“所有状态只有三种”这条旧规则。若业务其实新增了待检流程，这条规则就需要复核。没有检出故障的记录或派工授权，Agent 应保留原始代码，暂停派工。

</details>

<a name="state-migration"></a>

## 让两种检查读同一条扫码记录

按[第 7 章](07-core-owl.md#probe)准备 Python 环境、`study/`、JDK 17 和 `study/robot.jar`。只改下列两个练习文件，保留原始案例。

**盘点记录。** 把仓库里的 [library.ttl](../../../examples/owl2/library.ttl) 复制为 `study/state.ttl`。在末尾另起一行追加以下三行。第一行声明关系，第二行声明待检属于盘点状态，第三行才是工具本次提交的值。这里的 `currentState` 没有声明值域，单写第三行推不出第二行。

~~~turtle
lib:currentState a owl:ObjectProperty .
lib:awaitingInspection a owl:NamedIndividual, lib:InventoryState .
lib:drill lib:currentState lib:awaitingInspection .
~~~

**提交规则。** 新建 `study/state-shape.ttl`，只粘贴下段。针对 `drill` 的 `currentState`，最小和最大数量都设为 1。`sh:in` 逐个核对提交值是否在允许名单里。若没有值，它就没东西可查，所以必填还需要 `sh:minCount 1`。

~~~turtle
@prefix lib: <https://example.org/ontology-course/library#> .
@prefix sh: <http://www.w3.org/ns/shacl#> .

lib:StateShape a sh:NodeShape ;
    sh:targetNode lib:drill ;
    sh:property [
        sh:path lib:currentState ;
        sh:minCount 1 ;
        sh:maxCount 1 ;
        sh:in ( lib:onShelf lib:checkedOut lib:underRepair )
    ] .
~~~

在仓库根目录**逐条运行**下面两条命令。每次保存改动后都跑两条，第一条报错也要跑第二条。HermiT 问的是“待检和维修是否必定相同”。pySHACL 直接查提交图，`-i none` 关闭预推理。

~~~sh
java -cp study/robot.jar examples/Probe.java study/state.ttl awaitingInspection same underRepair
python -m pyshacl -i none -s study/state-shape.ttl study/state.ttl
~~~

第一次应看到 `UNKNOWN` 和 `Conforms: False`。顺着报告找到 `Focus Node: lib:drill`、`Result Path: lib:currentState`、`Value Node: lib:awaitingInspection`。`InConstraintComponent` 表示这个值不在名单里。若看到 `MinCountConstraintComponent`，检查第三行的工具和属性拼写。

下面两行是用来试探旧模型的假设。在 `study/state.ttl` 末尾**每次只加一行**，保存并重跑。

~~~turtle
lib:awaitingInspection owl:differentFrom lib:onShelf, lib:checkedOut .
lib:awaitingInspection owl:differentFrom lib:underRepair .
~~~

第一行后 HermiT 给 `YES`，表单仍拒收。第二行后探针以 `INCONSISTENT` 异常退出，表单仍报同一项违规。若第一行就报冲突，检查是否粘贴了两行。

## 负责人确认待检是独立的第四个状态

维修要先发现故障，待检只表示尚未检查。假定负责人已批准新状态和新代码。**先撤掉刚才两行临时假设，保留最初三行和扫码记录。** 重跑应回到 `UNKNOWN` 和拒收。留下临时假设会掩盖下面漏改名单的问题。

每次只替换指定谓词后**从左括号到右括号**的内容，保留原有的方括号、句点等标点。这是替换片段，不要单独追加到文件末尾。

~~~turtle
( lib:onShelf lib:checkedOut lib:underRepair lib:awaitingInspection )
~~~

1. 只改 `study/state.ttl` 中 `InventoryState` 的 `owl:oneOf`。重跑。现在能证明待检与维修不同吗？
2. 再改同一文件中 `owl:AllDifferent` 下的 `owl:distinctMembers`。重跑。表单会随之更新吗？
3. 最后改 `study/state-shape.ttl` 里的 `sh:in`。重跑。检查推理答案是否发生变化。

<details>
<summary>核对三次改动，定位漏改的是哪一处</summary>

| 已改到哪一步 | 待检和维修相同吗？ | 表单 |
| --- | --- | --- |
| 1 · 允许第四个名字 | UNKNOWN | 拒收，InConstraintComponent |
| 2 · 要求四者互不相同 | NO | 拒收，InConstraintComponent |
| 3 · 表单也接受新代码 | NO | 通过，Conforms: True |

第 1 步允许待检单独存在，也允许它是维修的别名。第 2 步才排除了别名。第 3 步只改变接收方允许的标识。这里 `NO` 是成功结果，因为我们问的是“相同吗”。

</details>

**反例。** 表单通过能证明模型也正确吗？在完成第 3 步的 `study/state.ttl` 末尾临时加回旧定义，模拟有人只追加新版本、没移除旧版本。先预测，再跑两条命令。

~~~turtle
lib:InventoryState owl:equivalentClass [
    a owl:Class ;
    owl:oneOf ( lib:onShelf lib:checkedOut lib:underRepair )
] .
~~~

<details>
<summary>核对冲突并恢复</summary>

表单仍通过，HermiT 报 `INCONSISTENT`。两条等价定义同时生效，旧定义把候选限制到三个，新定义连同四者互异的声明要求四个。文件顺序不能覆盖旧规则。删掉刚才追加的整段，再确认 `NO` 和 `Conforms: True`。

再只改扫码记录这一行，把最后的 `lib:awaitingInspection` 换成旧值 `lib:underRepair` 应通过，换成拼错的 `lib:awaitingInspectoin` 应拒收。删掉整条扫码记录应报 `MinCountConstraintComponent`。这三次身份问题一直是 `NO`，因为问题中的两个对象没变。最后恢复原记录。

</details>

## 换到退款业务

退款系统只认“已提交、已通过、已拒绝”。新渠道传来“人工复核中”，明确尚未通过或拒绝。旧模型把它推成“已提交”。Agent 能直接重新提交退款吗？若复核有独立队列和超时规则，该怎样验收新状态？

<details>
<summary>核对业务决定和技术证据</summary>

先查原退款单、渠道代码映射和流程负责人的定义，避免重复提交。若只是别名，按已批准的映射转换并保留来源值。若是独立阶段，更新完整枚举、互异声明和提交名单。分别验证它与三个旧状态都不同，新旧代码均可提交，错误代码仍被拒收。通过这些检查也没有授予 Agent 退款权限。

</details>

[Primer §5.4](https://www.w3.org/TR/owl2-primer/#Enumeration_of_Individuals) · [OWL 枚举](https://www.w3.org/TR/owl2-direct-semantics/#Class_Expressions) · [个体互异](https://www.w3.org/TR/owl2-direct-semantics/#Assertions) · [SHACL 允许值](https://www.w3.org/TR/shacl/#InConstraintComponent)

---

[← 上一节 · 8.3　一条记录能证明恰好一个吗？](08c-cardinality.md) · [下一节 · 第九章　让属性自己参与推理 →](09-property-rules.md)
