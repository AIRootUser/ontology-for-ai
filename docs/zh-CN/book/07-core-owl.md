# 第七章　建立类层级，连接事实，辨认身份

[English](../../en/book/07-core-owl.md) · [学习路线](../../../README.zh-CN.md) · [术语表](reference.md) · [按主题查阅](coverage.md)

建议把 [library.ttl](../../../examples/owl2/library.ttl) 保持在旁边。这一阶段的 Turtle 片段使用该文件的前缀。例子里“工具”“资产”和“服务点”的区别都来自公理或断言，光看标识符不会得到任何类型信息。

<a name="p-4-2"></a>

## 子类、等价与互斥

~~~turtle
lib:Tool rdfs:subClassOf lib:Asset ;
    owl:disjointWith lib:Site .
lib:PowerTool rdfs:subClassOf lib:Tool .
lib:drill a lib:PowerTool .
~~~

沿着类型与子类关系走两次，电钻成为工具，也成为资产。从反方向走不通，资产可能是一台路由器。两个类若确实覆盖同样的成员，可用 `owl:equivalentClass` 表达双向包含。相同的显示名称不足以建立这个公理，尤其是跨机构时。

<a name="p-4-3"></a>

互斥约束是一个反例检查：电钻被声明为服务点后，公理推出它同时属于两个不允许重叠的类，这些前提无法共存。互斥公理本身不会给每个对象自动选类。某些业务允许多重类型，所以只有团队明确排除交集时才加它。

<a name="p-4-5"></a>

## 对象属性、子属性和逆属性

```mermaid
flowchart LR
    x["drill"] -->|normallyKeptAt| e["eastSite"]
    x -.->|keptAt| e
    e -.->|stores| x
```

实线表示输入。两条虚线表示推理结果。先用手盖住虚线，再根据下面两条公理补画。

~~~turtle
lib:normallyKeptAt rdfs:subPropertyOf lib:keptAt .
lib:keptAt owl:inverseOf lib:stores .
lib:drill lib:normallyKeptAt lib:eastSite .
~~~

先走子属性，推出 `lib:drill lib:keptAt lib:eastSite`。再走逆属性，推出 `lib:eastSite lib:stores lib:drill`。**子属性**保留方向，从更具体的关系推出一般关系。**逆属性**交换两端。你不能从“曾在图中写过存放于”反推它就是常设存放点。若要让两个名字表达完全一样的关系，用 `owl:equivalentProperty` 表达双向包含。数据属性也可以有子属性与等价属性。

<a name="p-4-6"></a>

## 定义域、值域会帮你补类型

为 `keptAt` 写 `rdfs:domain lib:Tool` 和 `rdfs:range lib:Site`。录入“从未分过类的对象 Q 存放于地点 P”时，推理机就能将 Q 归为工具、P 归为服务点。录错后可能只是多出一个类型。若原来已有互斥类型，才会暴露成逻辑冲突。

两条 domain 公理的语义是**同时属于两类**。如果你给“登记于”分别声明定义域 Tool 和 Loan，就要求主语既是 Tool 又是 Loan。想允许其中之一，应明确建一个并集范围或拆开属性，按你需要表达的含义选择。值域同理。提交时若要验证对象已经有正确类型，应针对数据写 SHACL，并约定是否在校验前推理。

<a name="p-4-7"></a>

## 正断言、负断言和身份

正断言包括“电钻是电动工具”“电钻放在东区”“编号是 T-101”。没有找到这样的边属于未确定。需要明确说“第 17 笔借用的工具不是扳手”，可用对象属性负断言。它只排除指定的主语、关系、宾语组合。以下是 RDF 写法，案例文件含有该条断言。

~~~turtle
[] a owl:NegativePropertyAssertion ;
    owl:sourceIndividual lib:loan17 ;
    owl:assertionProperty lib:forTool ;
    owl:targetIndividual lib:wrench .
~~~

数据属性负断言使用 `owl:targetValue`，例如明确排除某个编号。若对同一组合又写正断言，整个本体不一致。若两个名字指同一实物，`owl:sameAs` 让二者的身份统一，类型和属性事实也随之适用。若你只知道它们同型号，用对象属性连到同一个型号即可。明确两个个体不同用 `owl:differentFrom`。三个或更多状态需要两两不同，可以用 `owl:AllDifferent` 与 `owl:distinctMembers`。

<a name="p-4-8"></a>

## 字面量的写法会改变含义

`"001"` 的前导零作为资产编号的一部分。整数字面量 `1` 表达数值。数据属性的值域可以是 `xsd:string`、`xsd:integer`、`xsd:decimal` 等数据范围。它规定属性值的允许取值域，不能替代入站文本解析。显式类型字面量的写法如 `"12"^^xsd:integer`。标签的 `@zh` 属于语言标记写法。

**练习。** 如果有人给未知类型的 `lib:spare` 添加“存放于东区”，能自动推出它属于什么？如果 `lib:spare` 已被声明是服务点，又会怎样？

<details>
<summary>需要一点提示</summary>

找 `keptAt` 的定义域，再找 Tool 与 Site 之间的关系。

</details>

<details>
<summary>核对判断与理由</summary>

定义域推出它是工具，仍没有证据将它归为电动工具。已知它同时是服务点时，工具与服务点的互斥条件导致不一致。

</details>

<a name="probe"></a>

## 拿自己的文件问推理机

纸上推理可以继续做。要实际检验，从[第 6 章](06-rdf-to-owl.md#desk)建好 `study/`，安装 [JDK 17](https://adoptium.net/temurin/releases/?version=17)，从 [ROBOT 1.9.11](https://github.com/ontodev/robot/releases/tag/v1.9.11) 的 Assets 下载 `robot.jar` 放成 `study/robot.jar`。这是本书自动测试用的版本。重开终端后激活 Python 环境。分别检查 Java、编译器和下载内容。最后一行应为 `True`。若为 `False`，核对版本和文件后再运行 Java 实验。

~~~sh
java -version
javac -version
python -c "import hashlib; print(hashlib.file_digest(open('study/robot.jar','rb'),'sha256').hexdigest() == '53cd275c8e4c0dad1fc2c1c34174876795cd7d6b6926e1444adcbb0cb3c7ab26')"
~~~

以下三条命令让探针读取完整案例的副本 `study/library.ttl`。以下命令最后三个词分别是主语、问题、对象。`a` 问类型，`same` 问是否同一对象，其他词问对象关系。名字区分大小写，不用写 `lib:`。

~~~sh
java -cp study/robot.jar examples/Probe.java study/library.ttl drill a Tool
java -cp study/robot.jar examples/Probe.java study/library.ttl loan17 forTool wrench
java -cp study/robot.jar examples/Probe.java study/library.ttl futureLoan forTool wrench
~~~

三次依次是 `YES`、`NO`、`UNKNOWN`。第二个问题有明确的否定断言，第三个问题换了一笔借用，两边都缺证明。[探针](../../../examples/Probe.java)先检查 OWL 2 DL 结构和一致性，再分别问正面和反面。`INCONSISTENT` 时先撤回冲突的改动。拼写错误会单独报错，不计作未知。遇到找不到 Java 源文件，请回到仓库根目录。若找不到 OWLAPI 包，检查 jar 的实际文件名和所在目录。

### 结论答对了，理由也对吗？

Agent 答：“电钻是工具，因为电动工具是工具的子类。”探针给出 `YES`。现在同事误删了这条子类公理。**如果自动测试只问“电钻是工具吗”，它能发现这次误删吗？**

先在纸上试。只看本章第一个片段，遮住 `lib:PowerTool rdfs:subClassOf lib:Tool .`。电钻仍是电动工具，但这个片段里已经没有通向工具的依据。换成[完整文件](../../../examples/owl2/library.ttl)，还有哪些路可走？在纸上圈出每行中**被归为工具的那个对象**。

| 路径 | 从哪条事实开始 | 用哪条公理，结论落在哪一端 |
| --- | --- | --- |
| 子类 | `drill a PowerTool` | `PowerTool` 是 `Tool` 的子类，原来那个个体也是工具 |
| 定义域 | `drill normallyKeptAt eastSite` | 子属性先推出 `drill keptAt eastSite`。`keptAt` 的定义域是 `Tool`，所以看主语 |
| 值域 | `loan17 forTool drill` | `forTool` 的值域是 `Tool`，所以看宾语。主语是那笔借用 |

先预测三种情况。去掉子类公理会怎样？三条路都断开呢？从全部断开的状态出发，每次只恢复其中一条，分别够不够？

#### 一次核对六种情况

按上面的步骤准备好 JDK 和 jar 后，在仓库根目录运行下面一行。它读取仓库的原始案例，在内存中建立独立副本。你的 `study/library.ttl` 不参与这次核对，也不会被改写。

~~~sh
java -cp study/robot.jar examples/owl2/CheckLibrary.java examples/owl2/library.ttl
~~~

<details>
<summary>找到六行 drill a Tool，核对预测</summary>

~~~text
PASS drill a Tool | full graph | YES
PASS drill a Tool | without subclass | YES
PASS drill a Tool | none of the three | UNKNOWN
PASS drill a Tool | subclass only | YES
PASS drill a Tool | domain only | YES
PASS drill a Tool | range only | YES
~~~

`PASS` 说明实测符合预期，最右列才是推理结果。第二行和第一行一样，因为存放和借用各自都足以证明结论。第三行还保留着资产编号等事实，但无法证明它是工具，也无法证明它一定不是工具，所以是 `UNKNOWN`。最后三行每次只保留表中的一条路径，分别验证它能独立起作用。

如果误删子类公理，第一行仍会通过，`subclass only` 才会报 `expected YES, got UNKNOWN`。如果有人直接填入 `drill a Tool`，第三行又会意外得到 `YES`。这就是为什么既要单独保留每条路径，也要试着全部断开。

</details>

#### 自己动手查证

用编辑器把 [examples/owl2/library.ttl](../../../examples/owl2/library.ttl) 另存为 `study/paths.ttl`。下列改动逐步累积，每一步都保存，再运行同一条命令。先确认未改的副本给出 `YES`。

~~~sh
java -cp study/robot.jar examples/Probe.java study/paths.ttl drill a Tool
~~~

1. 在 `lib:PowerTool a owl:Class ;` 下只删紧跟着的 `rdfs:subClassOf lib:Tool ;` 一行，保留标签和 `HandTool` 下的同名行。同时删除文件末尾从 `[] a owl:Axiom ;` 到 `lib:sourceNote` 行末句点的整段。这是[这条公理的标注](https://www.w3.org/TR/owl2-mapping-to-rdf/#Translation_of_Axioms_with_Annotations)。
2. 在 `lib:drill` 下删掉 `lib:normallyKeptAt lib:eastSite ;`。先指出剩下的证据，再看结果。
3. 在 `lib:loan17` 下删掉 `lib:forTool lib:drill ;`。保留时长和针对扳手的否定断言。

<details>
<summary>排查最后一步仍然得到 YES 的情况</summary>

三次改动后依次应为 `YES → YES → UNKNOWN`。第二次仍有借用记录。第三次删掉它后，“借的不是扳手”也不能证明“借的是电钻”。

先确认命令读的是 `study/paths.ttl`。再搜 `owl:annotatedSource lib:PowerTool`。实测在本课 ROBOT 1.9.11 中，若删了三行却留下末尾的公理标注块，加载后仍得到 `YES`。清掉那一整块再试。这里要区分文件如何被读取与[注释本身的含义](10-datatypes-metadata.md)。写一条来源说明不会给电钻增加类型。

最后只恢复第 2 步的存放关系，应该又得到 `YES`。这时 Agent 可以引用存放记录和定义域来解释答案。电钻存放在东区，而存放关系的主语属于工具。此时若沿用最初的子类解释，结论仍然正确，理由却已经失去依据。

</details>

[Primer §4.2](https://www.w3.org/TR/owl2-primer/#Class_Hierarchies) · [Primer §4.3](https://www.w3.org/TR/owl2-primer/#Class_Disjointness) · [Primer §4.5](https://www.w3.org/TR/owl2-primer/#Property_Hierarchies) · [Primer §4.6](https://www.w3.org/TR/owl2-primer/#Domain_and_Range_Restrictions) · [Primer §4.7](https://www.w3.org/TR/owl2-primer/#Equality_and_Inequality_of_Individuals) · [Primer §4.8](https://www.w3.org/TR/owl2-primer/#Datatypes) · [OWL 2 Structural Specification](https://www.w3.org/TR/owl2-syntax/)

---

[← 上一节 · 6.2　同叫“电钻”，为什么不能合并？](06b-catalogs.md) · [下一节 · 第八章 · 8.1　组合条件，哪些工具符合要求？ →](08-class-expressions.md)
