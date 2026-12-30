# 第八章 · 8.1　组合条件，哪些工具符合要求？

[English](../../en/book/08-class-expressions.md) · [学习路线](../../../README.zh-CN.md) · [术语表](reference.md) · [按主题查阅](coverage.md)

<a name="p-5-1"></a>

维修员要列一份装箱清单，只收确定属于非电动工具的物品。系统只告诉你扳手是手动工具，另有一件 `unlocatedTool` 只知道它是工具。两件都没有直接写上“非电动”。能把哪一件装箱？

## 先用两个问题筛选

沿用[完整案例](../../../examples/owl2/library.ttl)。这里的“非电动工具”要求一件东西是工具，而且可以证明它不属于电动工具类。图中每条箭头都给出一份证据。

```mermaid
flowchart LR
    w["扳手"] -->|属于| h["手动工具"]
    h -->|子类| t["工具"]
    h -->|互斥| p["电动工具"]
    u["未分类的工具"] -->|属于| t
```

扳手沿子类关系满足第一项，沿互斥关系满足第二项。另一件工具只有第一项。设想它是一台电钻，仍然符合所有已知条件。所以不能靠查不到电源信息就把它装箱。

## 与、或、非

读表时，把 `and` 当作两道都要过的门，把 `or` 当作至少过一道，把 `not` 当作对原条件取补。下一节把“存放在某处”拆开讲。

| Manchester 类表达式 | 用集合读 | 在借用库里要小心什么 |
| --- | --- | --- |
| `Tool and (keptAt some Site)` | 交集，两项都成立 | 只有一个地点关系时，也要能从事实或定义域推出是 Tool |
| `PowerTool or HandTool` | 并集，至少属于其中一个 | “或”允许同时满足。要排除同时成立，需另加互斥 |
| `Tool and (not PowerTool)` | 工具集合中排除电动工具 | 未知是不是电动工具时，不能推出它属于这个类 |

在 Turtle 中，这三个构造分别是 `owl:intersectionOf`、`owl:unionOf` 和 `owl:complementOf`。

<a name="task-08-a"></a>

**试一试 · 08-A**　把“手动工具与电动工具互斥”撤掉，其他事实不变，扳手还能确定装箱吗？

<details>
<summary>需要一点提示</summary>

设想一种既能手摇又能用电的设备。

</details>

<details>
<summary>核对判断与理由</summary>

无法确定。手动工具仍属于工具，但允许同时是电动工具。失去的证据是排除电动的那一步。

</details>

## 在副本里造出第三种答案

用[第 7 章的探针](07-core-owl.md#probe)。每次改动前保留一份原文，做完恢复 `study/library.ttl`。以下三次都问同一个类。先给每件工具写两列证据，“是 Tool”和“能排除 PowerTool”。

~~~sh
java -cp study/robot.jar examples/Probe.java study/library.ttl wrench a NonPowerTool
java -cp study/robot.jar examples/Probe.java study/library.ttl drill a NonPowerTool
java -cp study/robot.jar examples/Probe.java study/library.ttl unlocatedTool a NonPowerTool
~~~

扳手 YES，电钻 NO，未分类工具 UNKNOWN。电钻已经是 PowerTool，所以它不可能在补集里。未分类工具可以落在圈内也可以在圈外。试在文件末尾**只追加**这一句，重跑最后一条。

~~~turtle
lib:unlocatedTool a lib:HandTool .
~~~

答案变成 `YES`。把刚加的 `HandTool` 换成 `PowerTool`，答案变成 `NO`。若两行都留下，互斥条件就被违反。删掉实验行，重跑最后一条，确认回到 `UNKNOWN`。

<a name="complement-scope"></a>

## 验收 Agent 的装箱清单，为什么要拿一个地点来测试？

Agent 建议简化规则：“既然要找非电动工具，只要能证明它不属于 `PowerTool` 就够了。”用刚才的扳手、电钻、未分类工具测试，三个答案居然都和原来一样。你会接受这次改动吗？

**不用安装软件，先在纸上试第四个对象。** 东区服务点 `eastSite` 是一个分站（`BranchSite`）。所有分站都是服务点（`Site`）。模型规定服务点和工具互斥，电动工具都是工具。分别预测这四个对象在两条规则下的答案。

- 原规则 `Tool and (not PowerTool)` 要求能证明是工具，也能排除电动工具。
- 简化规则 `not PowerTool` 只要求能排除电动工具。取补集时，从模型里的所有对象开始考虑，地点也在其中。

<details>
<summary>按证据核对四个对象</summary>

| 对象 | 属于 Tool 吗？ | 属于 PowerTool 吗？ | 原规则 | 简化规则 |
| --- | --- | --- | --- | --- |
| 扳手 `wrench` | YES | NO | YES | YES |
| 电钻 `drill` | YES | YES | NO | NO |
| 未分类工具 `unlocatedTool` | YES | UNKNOWN | UNKNOWN | UNKNOWN |
| 东区服务点 `eastSite` | NO | NO | NO | YES |

在“属于 PowerTool 吗？”这一列，只有 `NO` 才能证明 `not PowerTool`。如果东区服务点是电动工具，它就一定是工具，这与服务点和工具互斥相矛盾。因此能排除它是电动工具，也能排除它是工具。原规则第一项就不成立。

再看未分类工具。它是工具，能否排除电动还没有证据。两条规则都给 `UNKNOWN`。如果 Agent 把它也列入装箱清单，检查它有没有把“没查到电动工具标签”当成“已证明不属于电动工具”。

</details>

### 只换定义，保留所有事实

按[第 7 章](07-core-owl.md#probe)准备好 JDK 17 和 `study/robot.jar`。用编辑器把原始的 [examples/owl2/library.ttl](../../../examples/owl2/library.ttl) **另存为** `study/scope.ttl`。在仓库根目录运行以下命令，记下每次输出的第一个词。最后两条追问的是同一个地点。

~~~sh
java -cp study/robot.jar examples/Probe.java study/scope.ttl wrench a NonPowerTool
java -cp study/robot.jar examples/Probe.java study/scope.ttl drill a NonPowerTool
java -cp study/robot.jar examples/Probe.java study/scope.ttl unlocatedTool a NonPowerTool
java -cp study/robot.jar examples/Probe.java study/scope.ttl eastSite a PowerTool
java -cp study/robot.jar examples/Probe.java study/scope.ttl eastSite a NonPowerTool
~~~

在副本里找到下面这整段。先留一份，用来恢复。

~~~turtle
lib:NonPowerTool a owl:Class ;
    owl:equivalentClass [
        a owl:Class ;
        owl:intersectionOf (
            lib:Tool
            [ a owl:Class ; owl:complementOf lib:PowerTool ]
        )
    ] .
~~~

把整段**替换**为下面两行。保留类名，方便用相同的命令比较。`owl:equivalentClass` 让定义在两个方向上都成立。能排除电动工具，就能归入这个类。反过来，属于这个类就能排除电动工具。类名里虽然有 `Tool`，推理机也不会自动补上“必须是工具”这个条件。

~~~turtle
lib:NonPowerTool a owl:Class ;
    owl:equivalentClass [ a owl:Class ; owl:complementOf lib:PowerTool ] .
~~~

保存，重跑五条命令。哪一行变了？再用原定义替换这两行，保存后重跑最后一条。

<details>
<summary>核对输出，排查两种常见的编辑错误</summary>

| 文件状态 | 扳手 | 电钻 | 未分类工具 | 东区是电动工具吗？ | 东区符合装箱规则吗？ |
| --- | --- | --- | --- | --- | --- |
| 原定义 | YES | NO | UNKNOWN | NO | NO |
| 简化后 | YES | NO | UNKNOWN | NO | YES |

恢复后，最后一条应回到 `NO`。如果始终没有变化，核对编辑器和命令是否都指向 `study/scope.ttl`。

- **出现 `Not enough operands`**　只删 `lib:Tool` 这一行会让交集只剩一项。[OWL 2 的交集](https://www.w3.org/TR/owl2-syntax/#Intersection_of_Class_Expressions)至少需要两项。探针在检查结构时就停了。请替换整段。
- **出现 `INCONSISTENT`**　检查是否把两行追加到了文件末尾。两个等价定义会同时生效。新定义让东区服务点属于 `NonPowerTool`，旧定义又要求它是工具，与互斥条件冲突。重新从原文件另存副本，只保留一份定义再试。

</details>

**怎样给 Agent 写验收条件？** 这四个对象里只能推荐扳手。对未分类工具，要说明缺少哪份证据。对东区服务点，要说明它是地点。只核对“没有推荐这两项”，就漏测了 Agent 能否区分未知和明确排除。

**换个业务自己试。** 培训系统要找“已证明不属于付费课程的课程”。免费课程和付费课程都属于课程，且两类互斥。A 是免费课程，B 只知道是课程。C 是会议室，属于场地，场地和课程互斥。写出筛选条件。哪个对象最能检验条件是否写全？

<details>
<summary>用同一个反例检查迁移结果</summary>

`Course and (not PaidCourse)`。A 符合，B 待核实，C 明确排除。删掉 `Course` 后，C 会被选中，B 仍然未知。如果只用课程测试，你就发现不了这次范围错误。

</details>

[Primer §5.1](https://www.w3.org/TR/owl2-primer/#Complex_Classes) · [OWL 2 直接语义，表 4 的交集和补集](https://www.w3.org/TR/owl2-direct-semantics/#Class_Expressions)

---

[← 上一节 · 第七章　建立类层级，连接事实，辨认身份](07-core-owl.md) · [下一节 · 8.2　“只在分站”和“至少有一个分站” →](08b-restrictions.md)
