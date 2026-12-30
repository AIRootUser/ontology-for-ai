# Complete OWL 2 DL example · 完整 OWL 2 DL 示例

[简体中文](#简体中文) · [English](#english)

## 简体中文

直接在 Protégé 打开 [library.ttl](library.ttl)，建议用 HermiT。它有独立的命名空间，打开这一个文件即可。先查看显式类型，再启动推理机查看分类。完整动手练习见[第十五章](../../docs/zh-CN/book/15-north-site.md)。

| 看什么 | 预期 |
| --- | --- |
| 电钻分类 | 属于 Tool 和 StoredTool |
| 只声明为 Tool 的 `unlocatedTool` | 能找到 Tool 类型，但 StoredTool 成员身份未知 |
| 由 Jo 管理的服务点与该点存放的工具 | 可推出 Jo 通过 `coversTool` 覆盖电钻 |
| 两个系统登记的电钻 | 发行方与资产编号组成的键推出相同个体 |
| `futureLoan` | 存在一件相关工具，推不出具体是哪一件 |
| `loan17` 和 `loan18` | 前者归为 ShortLoan，后者现有的 25 小时值不足以归类 |
| 将电钻的常设存放点同时指向已知不同的两站 | 本体不一致 |

按[第七章](../../docs/zh-CN/book/07-core-owl.md#probe)准备 JDK 17 和 `study/robot.jar`，从仓库根目录运行下方命令。程序检查 OWL 2 DL 结构和 21 项语义结果，不修改原始本体。找出六行 `drill a Tool`，对比只保留子类、定义域或值域路径与三条路径都断开的结果。

## English

Open [library.ttl](library.ttl) on its own in Protégé and choose HermiT. This example has its own namespace. Compare asserted types with inferred types after starting the reasoner. See [Chapter 15](../../docs/en/book/15-north-site.md) for the longer lab.

| What to inspect | Expected result |
| --- | --- |
| Type of the drill | In Tool and StoredTool |
| `unlocatedTool`, given only Tool membership | Tool, while membership in StoredTool remains undecided |
| Jo manages a site that stores the drill | Infer a `coversTool` edge from Jo to the drill |
| Drill IDs from the two source systems | Their composite key identifies one individual |
| `futureLoan` | A tool must exist, but the axioms do not name it |
| `loan17` and `loan18` | Loan 17 is a ShortLoan. Its 25-hour counterpart lacks enough evidence for that classification |
| Add two known distinct normal sites for the same drill | The ontology becomes inconsistent |

Prepare JDK 17 and `study/robot.jar` as in [Chapter 7](../../docs/en/book/07-core-owl.md#probe). Run the shared commands from the repository root. The verifier checks OWL 2 DL conformance and 21 semantic outcomes without changing the file. Find the six `drill a Tool` lines. Compare each of the subclass, domain and range routes in isolation with the case where all three are cut.

## Commands · 命令

[JDK 17](https://adoptium.net/temurin/releases/?version=17) · [ROBOT 1.9.11, robot.jar](https://github.com/ontodev/robot/releases/tag/v1.9.11)

~~~sh
java -version
java -jar study/robot.jar validate-profile --profile DL --input examples/owl2/library.ttl
java -cp study/robot.jar examples/owl2/CheckLibrary.java examples/owl2/library.ttl
~~~

The final `PASS` line checks the contradictory-site mutation. 最后一条 `PASS` 对应“两个不同的常设存放点”的反例。

## 8.2 · only / some

用 GitHub 的 **Download raw file** 下载 [restrictions.html](restrictions.html)，在浏览器本地打开。通过右上角按钮切换语言。每次只改变一个条件，先猜再看答案。页面使用下方命令验证过的预计算结果，可以离线使用。

Download [restrictions.html](restrictions.html) with **Download raw file**, open it locally and switch languages in the top corner. Change one condition, predict the result and check it. The exercise works offline using precomputed answers verified by the command below.

~~~sh
java -cp study/robot.jar examples/owl2/CheckRestrictions.java examples/owl2
~~~

[第 8.2 节](../../docs/zh-CN/book/08b-restrictions.md) · [Lesson 8.2](../../docs/en/book/08b-restrictions.md)
