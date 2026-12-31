# 第十五章　结课项目 · 为北区建模并验收

[English](../../en/book/15-north-site.md) · [学习路线](../../../README.zh-CN.md) · [术语表](reference.md) · [按主题查阅](coverage.md)

**只想试试换个行业建模？** 直接做[选课练习](#course-registration)。先用纸笔预测，验证时按[首页](../../../README.zh-CN.md#跑一次实验)准备 Python 环境即可，无需 Java 或 Protégé。

<a name="p-13"></a>

这是一次从已知事实出发的独立建模。请交付 `north.ttl`、查询、校验形状和一张实际结果表。先读五个能力问题，试着只写输入，完成后再展开参考答案。

## 第一步　确认材料与环境

使用 [OWL 2 DL 案例](../../../examples/owl2/library.ttl)。不要混入西区练习副本。先按[第 14 章的命令行路线](14-protege.md#cli)准备 JDK 17 和 ROBOT，再激活[第 12 章的 Python 环境](12-capstone.md)。想用 Protégé 对照，请先完成第三步的事实录入，再看[图形界面复核](#gui-north)。

```mermaid
flowchart LR
    a["amina"] -->|managesSite| n["northSite"]
    s["saw"] -->|normallyKeptAt| n
    l["loanNorth"] -->|forTool| s
    l -->|durationHours| h["6"]
    a -.->|coversTool| s
```

实线由你录入。虚线必须由公理导出。北区与东区不同，北区资产由 `north` 发行，电锯编号是 `T-301`。

## 第二步　写预期，不急于写公理

| 能力问题 | 已知输入 | 正确结果 |
| --- | --- | --- |
| 北区负责人阿米娜覆盖哪些新设备？ | 阿米娜管理北区，电锯平时存放在北区 | 推出阿米娜覆盖电锯 |
| 电锯是不是已存放工具？ | 电锯是电动工具，平时存放在北区，北区是服务点 | 推出电锯属于 StoredTool |
| 计划 6 小时的一笔电锯借用是不是短期借用？ | 给出借用对象和已经归一化的小时数 | 推出该借用属于 ShortLoan |
| 未填写存放点的工具是否处于未存放状态？ | 只知道它是 Tool | 正反两面都不确定 |
| 同一电锯是否可以有两个互不相同的常设存放点？ | 加入北区与东区彼此不同的断言，录入两个常设存放点 | 扩展本体不一致 |

建模时问自己“我是不是因为希望结果正确，又把结果抄进了输入？”这里只提交已确认的原始事实，让推理机自己计算衍生结论。若把所有派生类型和关系都手工写进输入，就无法验证公理真的足够。

<details>
<summary>需要一点提示</summary>

先列出分站、负责人、电锯和借用四个名字。检查原文件中的定义域、子属性和属性链，把能推出来的结论留给推理机。

</details>

## 第三步　运行、追踪、修改

按[第 6 章](06-rdf-to-owl.md#desk)执行过 `python examples/practice.py init` 后，打开它准备的独立副本 `study/north.ttl`。根据上表追加北区事实，保留文件开头的前缀声明。想直接核对结果，可以先复制本章“参考建模与核对”里的 Turtle 片段，追加到文件末尾。下面所有命令从仓库根目录执行，`study/` 是练习目录。

先检查一致性并分类，再用 SPARQL 匹配 `lib:amina lib:coversTool ?tool`。如果环境不提供 SPARQL 蕴涵，就在包含推理结果的图上查询。保留原始事实可以让你在修改公理后重新计算结果。

用[同一版 ROBOT](../../../examples/owl2/README.md#简体中文)把推理结果写到新文件。按[第 7 章](07-core-owl.md#probe)放好 `study/robot.jar`。把以下查询保存为 `study/north.rq`。先查原图，再导出推理图和结果。

~~~sparql
PREFIX lib: <https://example.org/ontology-course/library#>
SELECT ?tool WHERE { lib:amina lib:coversTool ?tool . }
~~~

~~~sh
python examples/practice.py query study/north.ttl study/north.rq
java -jar study/robot.jar reason --reasoner hermit --input study/north.ttl --axiom-generators "ClassAssertion PropertyAssertion" --include-indirect true --output study/north-inferred.ttl query --query study/north.rq study/north.csv
~~~

`north.csv` 应得到一行 `https://example.org/ontology-course/library#saw`。如果对未推理的 `north.ttl` 直接运行这条查询，就没有匹配行。

### 复核另外两项分类

在引入冲突之前，把下面的内容保存为 `study/types.rq`。用下一组命令的第一行查询刚才生成的结果图。应返回两行。它们说明电锯满足已存放工具定义，借用满足短期定义。

~~~sparql
PREFIX lib: <https://example.org/ontology-course/library#>
SELECT ?item ?type WHERE {
    VALUES (?item ?type) {
        (lib:saw lib:StoredTool)
        (lib:loanNorth lib:ShortLoan)
    }
    ?item a ?type .
}
~~~

~~~sh
java -jar study/robot.jar query --input study/north-inferred.ttl --query study/types.rq study/types.csv
java -cp study/robot.jar examples/Probe.java study/north.ttl unlocatedTool a StoredTool
~~~

`VALUES` 只列出要检查的两对候选。最后的 `?item a ?type` 才逐对向图取证。删掉这一行，两对会无条件返回，原图上也会冒出假阳性。第 4 问用第二行直接复核原文件中的 `unlocatedTool`，应得到 UNKNOWN。

<a name="gui-north"></a>

### 用 Protégé 追查电锯为什么归阿米娜负责

在引入第二个常设点之前，用 **File → Open…** 打开已经追加北区事实的 **`study/north.ttl`**。标题栏中的本体名仍是 `library`，看路径末尾的文件名。原版 `library.ttl` 没有北区事实，导出的 `north-inferred.ttl` 又已经写入了结论。按[第 14 章](14-protege.md#gui)切到短名显示，启动 HermiT 并勾选 **Show Inferences**。

进 **Entities → Individuals**，点 `amina`。右下方有两条不同来历的关系。你只填了 `managesSite northSite`，推理机补出了 `coversTool saw`。这也解释了为什么在原始文件中直接匹配第二条关系会得到零行。

![amina 的原始管理关系和推理出的 coversTool saw 同时显示](../../../examples/protege/amina.png)

点 **coversTool saw** 那行的 **?**。把解释窗口中的五行按箭头顺序重排一遍。先从 `saw normallyKeptAt northSite` 出发，用子属性公理得到 `saw keptAt northSite`。用逆属性把方向翻过来，得到 `northSite stores saw`。这时才能从 `amina managesSite northSite` 接着往前走，经由属性链得到 `amina coversTool saw`。若只看见两个箭头都指向北区，先检查这一步翻转。

![推理解释列出两条事实、子属性、逆属性和属性链公理](../../../examples/protege/chain.png)

<details>
<summary>继续在同一窗口复核电锯、借用单和未知地点</summary>

关闭解释框。点 `saw`，比较右边的常设关系和一般关系，以及左边的 `PowerTool` 和 `StoredTool`。再点 `loanNorth`，确认数字 6 在借用单的 **Data property assertions** 下，`ShortLoan` 也出现在借用单上。不要在电锯上找借用时长。

![电锯从常设存放点推得 keptAt 和 StoredTool](../../../examples/protege/saw.png)

![loanNorth 指向电锯，时长 6 小时，推理类型是 ShortLoan](../../../examples/protege/loan.png)

最后点 `unlocatedTool`。这里只列出 `Tool`，没有列出 `StoredTool`。面板留白不能证明否定，回到上面的探针核对 `UNKNOWN`。界面可以帮你定位推导，提交用的 CSV 仍须按第三步导出。

</details>

## 第四步　分别制造一个逻辑冲突和一次校验失败

先追加 `lib:saw lib:normallyKeptAt lib:eastSite .`，重新执行第三步里读取 `north.ttl` 的 `reason --reasoner hermit` 命令。旧的 `north-inferred.ttl` 不会随输入自动刷新。预期推理机报告本体不一致。对照第九章解释是哪三个前提同时造成冲突，然后撤掉刚才添加的三元组。

再打开[快速实验形状](../../../examples/tool-library/shapes.ttl)的独立副本 `study/north-shapes.ttl`，把第一行改成 `@prefix lib: <https://example.org/ontology-course/library#> .`，把 `sh:targetClass lib:Tool ;` 改成 `sh:targetNode lib:saw ;`。删除 `sh:targetSubjectsOf` 和 `sh:targetObjectsOf` 两行，保留 `sh:property` 及其约束。这样只检查电锯。若保留[第 12 章的存放目标](12-capstone.md#storage-targets)，还会检查其他工具。使用快速实验的 Python 环境运行下面的命令，确认得到 `Conforms: True`。

~~~sh
pyshacl -s study/north-shapes.ttl study/north.ttl
~~~

把电锯记录末尾的 `lib:issuerCode "north" ;` 改为 `lib:issuerCode "north" .`，再删除下一行资产编号。这样 Turtle 语法仍然正确。分别重跑 ROBOT 和 pySHACL，看看哪一个能指出缺少编号。

<details>
<summary>参考建模与核对</summary>

把下面的原始事实追加到扩展案例副本。

~~~turtle
lib:northSite a owl:NamedIndividual, lib:BranchSite ;
    owl:differentFrom lib:eastSite .
lib:amina a owl:NamedIndividual ;
    lib:managesSite lib:northSite .
lib:saw a owl:NamedIndividual, lib:PowerTool ;
    lib:normallyKeptAt lib:northSite ;
    lib:issuerCode "north" ;
    lib:assetCode "T-301" .
lib:loanNorth a owl:NamedIndividual ;
    lib:forTool lib:saw ;
    lib:durationHours 6 .
~~~

1. `normallyKeptAt` 传递到其上位属性 `keptAt`，再由逆关系推出北区存放电锯。沿 `managesSite` 与 `stores` 的链得到 `coversTool`。
2. 电锯是 Tool，北区是 Site，符合 StoredTool 定义。
3. `forTool` 的定义域推出 `loanNorth` 是 Loan，6 位于闭区间 1 至 24，符合 ShortLoan 定义。
4. 添加 `lib:saw lib:normallyKeptAt lib:eastSite .` 后，功能性要求北区和东区相同，显式差异要求它们不同，一致性检查失败。
5. 删去第二条地点后再删掉编号，模型依旧可以一致。键没有要求编号存在，提交用的 SHACL 形状才会报告缺少编号。

</details>

## 第五步　交给别人复算

恢复电锯的编号和分号，确认只剩一个常设点。把两条导出命令再跑一遍，留下干净的 CSV。下方命令另起临时目录，从**本次提交的事实**重新推理并执行你写的查询，不读取旧 CSV。输入为 `study/north.ttl`、`study/north.rq`、`study/types.rq`、`study/north-shapes.ttl` 和 `study/robot.jar`。最后应出现 `PASS North`。

~~~sh
python examples/practice.py north
~~~

| 要保留的证据 | 预期 | 偏离时首先检查 |
| --- | --- | --- |
| 直接查两条查询 | 都是 0 行 | 是否把答案写回原图或读了旧推理文件 |
| 推理再查 | saw 一行，分类两行 | 沿 amina → northSite ← saw 逐个核对完整 IRI，再检查时长是否为整数 |
| 把管理关系拿掉 | 覆盖结果消失，分类仍两行 | 若还有结果，检查查询是否真正匹配负责关系 |
| 单独把 6 改为 25 | 覆盖仍在，只查到 StoredTool | ShortLoan 未命中，在开放世界下仍不能推出它的否定 |
| 分别缺号、多号、错类型 | saw 的 assetCode 分别触发 MinCount、MaxCount、Datatype | 若全部通过，先检查形状的命名空间与目标 |
| 加第二个不同常设点，随后撤回 | 先不一致，再恢复 | 这是第四步的手动冲突实验，要另存记录 |

验收器按本题给定的名字、列名和原始事实核对。若要接入第三家分站，先替换问题里的负责人、站点、物品和发行方，重画新的预期表，尤其确认跨站重号是否允许。只有这些决定做完，才值得把同一套方法搬到[下一阶段的企业数据](16-business.md)。

**选做，检查练习环境。** 若想判断是自己的作业还是环境有问题，可在仓库根目录运行 `python examples/test_practice.py`。[八项回归测试](../../../examples/test_practice.py)会在临时目录用书中的代码块重建样例，覆盖第一张图、维修单改派、西区可选列、并列周报、规则扩展、推理探针、北区验收及选课迁移题。没有 `study/robot.jar` 时两项 Java 相关测试会标记为跳过。看到 `skipped` 就不能当作全套通过。

<a name="course-registration"></a>

## 迁移题　同一门课同一学期，谁教 Mia？

教务助手要按报名单 R7 给 Mia 指出任课教师。教务处有以下三条开课记录，开课号在本系统中唯一。R7 是你能看到的唯一一条报名记录，写着 Mia 选了 SP1。你拿到的是名单节选。

| 开课号 | 课程 | 学期 | 教师 |
| --- | --- | --- | --- |
| SP1 | AI101 | 2026 春 | Lin |
| SP2 | AI101 | 2026 春 | Kim |
| FA1 | AI101 | 2026 秋 | Rao |

**先交一版自己的设计。** 只用上面的事实画图，写一条查询和一项提交检查。先预测下面三个结果，再展开答案。

1. 查 R7 应该返回哪一行？如果只把报名改到 SP2，哪一列必须跟着变？
2. 学校要求每个开课记录至少有一位教师的标识。如果原始 SP1 漏填教师，能否保留 Mia 的报名并指出缺失？
3. 名单里没看到 Bo，助手能否断言 Bo 没报名？

<details>
<summary>卡住时只看这个提示</summary>

先遮住 SP2。用课程和学期一起找老师，答案看起来对吗？再放回 SP2。找一个能区分这两行、也能从 R7 找到的标识。

</details>

<details>
<summary>跑一个最小模型，亲自让错误关联暴露出来</summary>

课程 AI101 可以开多次，班级 SP1 可以接收多条报名。把教师连到某次开课，把学生和那次开课连到同一条报名。这样转班只需改 R7 的一个指向。

沿用已装好依赖的 Python 环境，在仓库根目录操作。若还没有 `study/`，运行 `python examples/practice.py init`。本题只需 Python 路线。以下三个文件与北区项目分开，已有同名作业时先保留副本。

**事实**保存为 `study/campus.ttl`。S 代表春季，F 代表秋季。

~~~turtle
@prefix : <https://example.org/campus#> .

:SP1 a :Offering ; :course :AI101 ; :term "2026-S" ; :teacher :Lin .
:SP2 a :Offering ; :course :AI101 ; :term "2026-S" ; :teacher :Kim .
:FA1 a :Offering ; :course :AI101 ; :term "2026-F" ; :teacher :Rao .
:R7 a :Registration ; :student :Mia ; :offering :SP1 .
~~~

**查询**保存为 `study/teacher.rq`。第一行图模式把 `?section` 绑定到 SP1，后面继续用同一个变量。教师字段即使缺失，`OPTIONAL` 也保留已查到的报名和班级。

~~~sparql
PREFIX : <https://example.org/campus#>
SELECT ?student ?section ?teacher WHERE {
    :R7 :student ?student ; :offering ?section .
    ?section :course ?course ; :term ?term .
    OPTIONAL { ?section :teacher ?teacher }
}
~~~

**提交要求**保存为 `study/staffing.ttl`。学校要求的是记录里有教师标识，用 SHACL 检查具体的边和值。即使 OWL 公理要求每个班都存在教师，也不保证提交文件给出了那位教师的 IRI。

~~~turtle
@prefix : <https://example.org/campus#> .
@prefix sh: <http://www.w3.org/ns/shacl#> .

:Staffing a sh:NodeShape ;
    sh:targetClass :Offering ;
    sh:property [ sh:path :teacher ; sh:minCount 1 ; sh:nodeKind sh:IRI ] .
~~~

~~~sh
python examples/practice.py query study/campus.ttl study/teacher.rq
pyshacl -s study/staffing.ttl study/campus.ttl
~~~

第一次应得到一行。程序显示完整 IRI，读每个 `#` 后的名字就是 `Mia | SP1 | Lin`。校验报告应有 `Conforms: True`。每次只改一处，重跑这两行后恢复原文件。

| 实验 | 应该看到什么 | 解释 |
| --- | --- | --- |
| 只把 R7 末尾的 `:SP1` 改成 `:SP2` | 一行 `Mia \| SP2 \| Kim`，校验通过 | 转班没有改变课程和学期。若仍返回 Lin，检查是否把教师写死在课程上。 |
| 只删 SP1 行的 `; :teacher :Lin`，保留句点 | 一行 `Mia \| SP1 \| —`，校验报 SP1 的 `MinCountConstraintComponent` | 报名仍有依据，教师字段缺失。不能断言无人授课。 |

**再试一个会通过校验的错误。** 恢复数据，把查询中的整个 `OPTIONAL` 行替换为 `OPTIONAL { ?other :course ?course ; :term ?term ; :teacher ?teacher }`。输出里 SP1 会同时配到 Lin 和 Kim，校验仍通过。新变量 `?other` 可以匹配同课程同学期的任一班。两行教师不同，`DISTINCT` 也救不了这个关联。恢复原查询后应只剩 Lin。

Bo 的报名情况仍未知。增加一条 Bo 的报名也符合你已经看到的记录。要回答“没有报名”，还需要明确核对范围和时点，并拿到覆盖该范围的完整名单或明确的否定证据。

</details>

**再做一次预测。** 保留三条开课记录和原查询，只把 R7 末尾的 `:SP1` 改成 `:SP3`。重新运行查询和校验。零行能说明 Mia 没有报名吗？

<details>
<summary>追踪一条还在文件里、却从答案中消失的报名</summary>

先看 `campus.ttl` 最后一行。R7 仍然把 Mia 连到 SP3。查询第一行图模式能找到它，第二行却要求 SP3 同时有课程和学期。节选里没有 SP3 的开课记录，匹配在到达可选的教师字段之前就中断了。

这时会同时看到 `行数 = 0` 和 `Conforms: True`。原形状从标为 `:Offering` 的三个班出发，它们都有教师。要发现报名指向了缺失的班级，还得从报名出发检查一次。

把下面几行追加到 `study/staffing.ttl`，保留原文件和前缀。这里约定每条报名都应指向本次提交中标为开课记录的节点。

~~~turtle
:RegistrationCheck a sh:NodeShape ;
    sh:targetClass :Registration ;
    sh:property [ sh:path :offering ; sh:minCount 1 ; sh:class :Offering ] .
~~~

再运行 `pyshacl -s study/staffing.ttl study/campus.ttl`。报告应有 `ClassConstraintComponent`，焦点是 R7，路径是 `:offering`，值是 SP3。把 R7 改回 SP1，再跑原来的两条命令，应只查到 Lin 且校验通过。

给教务员的答复应是“能查到 Mia 的报名，但这份导出缺少 SP3 的开课记录，请核对开课号或补齐数据”。这项检查只确认目标的类型。若还要保证课程与学期齐全，需分别为这两个属性增加必填检查。

</details>

<details>
<summary>交付自查</summary>

- **完成**　北区查询一行，分类查询两行，保留原始输入和两份输出。
- **能解释**　分别重现两地点冲突与缺编号违规，解释为何前者由推理机发现，后者由形状发现。
- **能迁移**　用课程例子写一个新的反例。若只能复述电钻例子，回到第 5 章重画事件。

</details>

[Primer §13](https://www.w3.org/TR/owl2-primer/#Appendix:_The_Complete_Sample_Ontology)

**第三阶段过关**　把[周报的两次故障记录](14b-regression.md)和北区的交付放在一起。任选一处错误，说清它改变的是逻辑结论、查询行还是提交资格。再从[开源项目精读](field-guide.md)中选择一个新领域重做一次。

---

[← 上一节 · 14.2　一次改动会让哪些答案失效？](14b-regression.md) · [结课复习 · 逐项自测](coverage.md) · [下一节 · 企业备件履约 →](16-business.md)
