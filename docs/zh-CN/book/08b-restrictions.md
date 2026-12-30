# 8.2　“只在分站”和“至少有一个分站”

[English](../../en/book/08b-restrictions.md) · [学习路线](../../../README.zh-CN.md) · [术语表](reference.md) · [按主题查阅](coverage.md)

<a name="p-5-2"></a>

管理员写道，“这件工具若有存放点，所有存放点都必须是分站。”能断定已经有分站存放它吗？先分别试着安排下面两种情况。

## 两个都守规矩的世界

```mermaid
flowchart LR
    r["只允许分站"] --> a["甲 · 尚无存放点"]
    r --> b["乙 · 已存放于东区分站"]
    a --> c["没有违规地点"]
    b --> c
```

甲确实没有存放点，因此找不出一个违规地点。乙有存放点，每个都合格。两种情况都满足 `only`。加上 `some` 才会排除甲。如果只是表里没填地点，就连甲和乙也分不清。

还可以问相反的问题。已知东区分站存放它，能证明所有地点都是分站吗？设想它还存放在一处明确不属于分站的服务点，就有了反例。只要没有其他公理排除这种可能，就不能得到这个全称结论。

## 向关系的另一端提问

| 限制 | 读成一句话 | 成立时能确定什么 |
| --- | --- | --- |
| `keptAt some Site` | 至少有一条关系通向 Site | 仅凭记录缺失，不能得出是否满足。若已断言该限制成立，仍可能不知道具体站点 |
| `keptAt only BranchSite` | 每一条这种关系的终点都属于 BranchSite | 若实际没有任何关系，这个条件也可以成立 |
| `keptAt value eastSite` | 至少有一条关系通向指定个体 eastSite | 一定有这个站点关系，也可能同时有别的 |
| `nextStep Self` | 对象与它自己存在这条边 | 只描述具有自环的成员，不能让所有对象都自动有此边 |

`only` 可以用于局部约束。假设你知道某工具唯一允许的目标是东区，把值域局部收紧为 `keptAt only {eastSite}`。这仍允许没有任何地点，需要 `some` 或 `value` 才要求存在。反过来，只告诉推理机“目前看见的地点都是东区”一般不足以自动推出这个 `only` 限制，因为之后可能还有其他地点。

把定义写在 RDF 中：

~~~turtle
lib:StoredTool owl:equivalentClass [
    a owl:Class ;
    owl:intersectionOf (
        lib:Tool
        [ a owl:Restriction ;
          owl:onProperty lib:keptAt ;
          owl:someValuesFrom lib:Site ]
    )
] .
~~~

对照第七章的电钻事实。常设存放点通过子属性推出存放关系。又知道东区是服务点，因此满足存在限制。最后由等价类的定义推到电钻是 StoredTool。如果把等价改成 `rdfs:subClassOf`，这个反推方向会消失。

<a name="task-08-b"></a>

**试一试 · 08-B**　只知道 `unlocatedTool` 是工具。完整案例能否推出它的存放点全是 `Site`？全是 `BranchSite` 呢？

<details>
<summary>需要一点提示</summary>

看第 7 章 `keptAt` 的值域，再看分站与服务点的子类方向。

</details>

<details>
<summary>核对判断与理由</summary>

所有地点都是服务点，能推出。因为值域适用于每一条 `keptAt` 边。是否全是分站仍未知，普通服务点可能存在。两者都不能证明一定有存放点。

</details>

### 自己换条件

下载 [restrictions.html](../../../examples/owl2/restrictions.html)（GitHub 文件页右上角的 Download raw file），用浏览器打开即可离线操作。先只选 `only`，再加 `some`，最后勾选“零个存放点”。每次先写预测，再看解释。不能下载时，下面也能练习。

<details>
<summary>纸上实验的结果</summary>

只选 `only` 时，存在性未知。再加 `some` 就能确定存在，但仍不知具体是哪一站。两者再与“零个存放点”并用会不一致。单独断言“零个存放点”时，`only` 成立而 `some` 的否定成立。

</details>

## 把一句话翻成限制，再反过来读

柜台说“这种工具只放分站”。先划出**从谁出发**、**沿哪条边**、**终点必须是什么**。按[第 7 章的探针说明](07-core-owl.md#probe)准备环境和未改动的副本，在 `study/library.ttl` 末尾追加下段。方括号描述一个条件。`a` 把条件施加在一个工具上，没有改变整个 `keptAt` 属性的值域。

~~~turtle
lib:unlocatedTool a [
    a owl:Restriction ;
    owl:onProperty lib:keptAt ;
    owl:allValuesFrom lib:BranchSite
] .
~~~

~~~sh
java -cp study/robot.jar examples/Probe.java study/library.ttl unlocatedTool a StoredTool
~~~

| 依次改动副本，每步都运行上面的命令 | 结果 | 用哪种情况解释 |
| --- | --- | --- |
| 只加上面的限制 | UNKNOWN | 完全没放也守规矩，放在东区也守规矩 |
| 只将 `allValuesFrom` 改为 `someValuesFrom` | YES | 至少有一个分站，分站又是 Site |
| 保持 some，只将 StoredTool 定义处的 `owl:equivalentClass` 改为 `rdfs:subClassOf` | UNKNOWN | 满足条件的工具可以留在 StoredTool 类外 |

回到表格第二步，恢复 `owl:equivalentClass` 并保留 `someValuesFrom`。此时能确认存在地点，仍不能点名东区。用下条命令验证 UNKNOWN，随后删去追加段。如果题目要求“至少一处，而且每处都是分站”，两种限制需要一起用。

~~~sh
java -cp study/robot.jar examples/Probe.java study/library.ttl unlocatedTool keptAt eastSite
~~~

<a name="second-site"></a>

## 台账只列出一个分站，为什么推理机认出了两个？

**“这件工具的哪些存放点在台账里明确登记为分站？”** 调度员把这个问题交给了 Agent。工具有两个不同的存放点。东区 `eastSite` 已登记为分站。中转库 `depot` 只登记为服务点。所有分站都是服务点。这里把文件里的显式类型当作台账记录。

**不用安装，先预测。** 先有人说“至少有一个存放点是分站”（`some`），后来改口说“每个存放点都是分站”（`only`）。如果台账又明确写了“中转库不属于分站”呢？每一步都回答下面两个问题。

1. 直接读台账能列出哪些分站？
2. 推理机能否断定中转库是分站？

<details>
<summary>沿着两条存放关系核对推理</summary>

- `some` 要求至少有一个符合条件的地点。东区已经满足要求。中转库是不是分站仍然未知。
- `only` 约束这件工具的**每一个**存放点。把“所有存放点都是分站”和“它存放在中转库”连起来，就能推出中转库也是分站。台账里的 `Site` 和 `BranchSite` 可以同时成立，原文件没有因此多出一条记录。
- 明确写入“中转库不属于分站”后，`only` 仍会推出它是分站。两个结论冲突，推理机报告本体不一致。若实际规则是 `some`，东区仍满足要求，能明确排除中转库是分站。

这几次直接查台账都只列出东区。两个问题的答案可以不同。下面亲手找出差别。

</details>

### 保持两条存放关系不变，每次只改一个条件

从首页跳到这里的读者，先按[第 7 章](07-core-owl.md#probe)准备 Python 环境、`study/`、JDK 17 和 `study/robot.jar`。用编辑器打开仓库原始的 [library.ttl](../../../examples/owl2/library.ttl)，**另存为** `study/two-sites.ttl`，在末尾另起一行追加下段。这里借用原案例中的 `unlocatedTool` 这个标识。给它补上地点后，名字不用改。

~~~turtle
lib:depot a owl:NamedIndividual, lib:Site ;
    owl:differentFrom lib:eastSite .
lib:unlocatedTool lib:keptAt lib:eastSite, lib:depot .
~~~

逗号让同一件工具连到两个地点。`owl:differentFrom` 明确说它们是两个地方。新建 `study/listed.rq`，粘贴下列查询。第一行条件找这件工具的存放点，第二行只保留在输入图中写有分站类型的地点。

~~~sparql
PREFIX lib: <https://example.org/ontology-course/library#>
SELECT ?place WHERE {
  lib:unlocatedTool lib:keptAt ?place .
  ?place a lib:BranchSite .
}
ORDER BY ?place
~~~

在仓库根目录运行下面两条命令，之后每一步都保存文件并重跑这两条。第一条不加 `--rl`，直接查原始图。第二条用 HermiT 问中转库的类型。先记下初始结果。

~~~sh
python examples/practice.py query study/two-sites.ttl study/listed.rq
java -cp study/robot.jar examples/Probe.java study/two-sites.ttl depot a BranchSite
~~~

**第一步，增加 `some`。** 在 `study/two-sites.ttl` 末尾追加这一段。

~~~turtle
lib:unlocatedTool a [
    a owl:Restriction ;
    owl:onProperty lib:keptAt ;
    owl:someValuesFrom lib:BranchSite
] .
~~~

**第二步，换成 `only`。** 仅在刚加的段落中把 `owl:someValuesFrom` 换成 `owl:allValuesFrom`。不要改文件前面的 `StoredTool` 定义。比较两条命令，哪条的结果变了？

**只改查询方式。** 保持第二步的文件不变，在查询命令末尾加上 `--rl` 试一次。

~~~sh
python examples/practice.py query study/two-sites.ttl study/listed.rq --rl
~~~

这次应有两行。程序先在内存中用 OWL RL 规则补入可推出的事实，再执行同一条查询。去掉 `--rl` 重跑，又只剩东区。文件没变。后续步骤都用最初的两条命令。

**第三步，明确否定。** 保留 `only`，另起一行追加下面这句。[上一节的补集](08-class-expressions.md#complement-scope)在这里表示已知中转库不属于分站。

~~~turtle
lib:depot a [ a owl:Class ; owl:complementOf lib:BranchSite ] .
~~~

**第四步，定位冲突。** 保留否定，只把第二步的 `allValuesFrom` 改回 `someValuesFrom`。这一步用来检验哪些陈述合在一起会冲突。实际业务中应核对制度和原始记录，不能为了让检查通过就放宽制度。

**第五步，对照真正的登记。** 保留 `some`，删除第三步那一整行并重跑。然后模拟收到已核实的分站登记，在末尾添加下句，再跑一次。

~~~turtle
lib:depot a lib:BranchSite .
~~~

<details>
<summary>逐行核对七次运行，解释两次 YES 的区别</summary>

查询会显示完整地址，表中只写 `#` 后面的名字。

| 副本的状态 | 直接查到的分站 | 中转库是分站吗？ |
| --- | --- | --- |
| 初始 | eastSite | UNKNOWN |
| 加 some | eastSite | UNKNOWN |
| 换成 only | eastSite | YES |
| only 加明确否定 | eastSite | INCONSISTENT |
| 换回 some，保留否定 | eastSite | NO |
| 删去否定 | eastSite | UNKNOWN |
| 加入分站登记 | depot、eastSite | YES |

两次 `YES` 的依据不同。第一次可以追溯到工具上的 `only` 和存放关系，最后一次可以直接指出台账里的分站类型。若第二步直接查询就列出两个地点，检查是否误加了 `--rl` 或提前写入了分站登记。

看到 `INCONSISTENT` 时，探针会以异常退出。此时直接查询仍能读到原始记录。先停下业务判断，找出冲突的陈述。若最后一步仍报冲突，检查是否留下了第三步的否定。

</details>

**让 Agent 回答第二步的调度问题。** 如果派单要求明确登记，Agent 应该把证据说清楚。

> 台账只把东区明确登记为分站。根据这件工具只能存放在分站的规则，可以推断中转库也是分站。向中转库派单前，还需核实它的登记记录。

**换到内容发布。** 一篇稿件有两名审稿人，甲已登记为编辑，乙只登记为员工。“至少一名审稿人是编辑”和“所有审稿人都是编辑”，哪条能推出乙是编辑？若人事系统明确说乙不是编辑呢？

<details>
<summary>核对新业务里的证据</summary>

甲已经满足“至少一名”。只凭这一条，乙的编辑身份未知。“所有”可以推出乙是编辑，但不能证明人事系统已经登记。明确否定后，“至少一名”仍成立，“所有”与事实冲突。若发布必须核验任职记录，下一步应查询人事系统。

</details>

[Primer §5.2](https://www.w3.org/TR/owl2-primer/#Property_Restrictions) · [OWL 2 直接语义，表 4 的存在限制和全称限制](https://www.w3.org/TR/owl2-direct-semantics/#Class_Expressions) · [OWL 2 Manchester Syntax](https://www.w3.org/TR/owl2-manchester-syntax/)

---

[← 上一节 · 第八章 · 8.1　组合条件，哪些工具符合要求？](08-class-expressions.md) · [下一节 · 8.3　一条记录能证明恰好一个吗？ →](08c-cardinality.md)
