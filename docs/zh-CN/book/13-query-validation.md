# 第十三章　用 SPARQL 查询，用 SHACL 校验

[English](../../en/book/13-query-validation.md) · [学习路线](../../../README.zh-CN.md) · [术语表](reference.md) · [按主题查阅](coverage.md)

回到原始的[快速实验目录](../../../examples/tool-library)，按照[安装命令](../../../README.zh-CN.md#跑一次实验)运行实验。打开 [find-tools.rq](../../../examples/tool-library/find-tools.rq)，看看查询是怎样从东区服务点找到工具和资产编号的。

```mermaid
flowchart LR
    a["东区"] -->|存放着| b["同一件工具"]
    b -->|属于| c["StoredTool"]
    b -->|编号| d["查询要返回的值"]
```

~~~sparql
PREFIX lib: <https://example.org/tool-library#>

SELECT ?tool ?code WHERE {
    lib:eastSite lib:stores ?tool .
    ?tool a lib:StoredTool ;
          lib:assetCode ?code .
}
ORDER BY ?code
~~~

先读 `WHERE` 里的三个条件。东区存放着某件工具，这件工具属于 `StoredTool`，它还有一个资产编号。三个条件共用 `?tool`，因此必须由同一件工具满足。设想把下文练习中的扳手存放在目标站点，删掉编号后，前两个条件仍然成立，最后一个条件却找不到可填入 `?code` 的值。整行结果就消失了。

推理前，图里记的是工具「存放在」东区服务点。查询匹配的是反向的 `stores`，并要求对象属于 `StoredTool`。RDFLib 的普通查询最初匹配不到。规则引擎补充这两类事实后，SPARQL 才返回 T-101 和 T-102。其他 SPARQL 环境可能采用不同的蕴涵设置。

[shapes.ttl](../../../examples/tool-library/shapes.ttl) 要求每个目标节点恰好有一个字符串资产编号。校验读取未做 OWL 规则扩展的图，图里包含本体词汇。砂光机有两条路径进入校验范围。它声明为电动工具，沿子类关系属于工具。它也是 `keptAt` 的主语。即使删去其中一个条件，另一个仍能选中它。[第 12 章的抛光机实验](12-capstone.md#storage-targets)还演示了如何检查 `stores` 的宾语。

~~~text
SPARQL before inference: 0 rows
SPARQL after inference: 2 rows
  lib:drill T-101
  lib:ladder T-102
SHACL base data conforms: True
SHACL base + missing-code record conforms: False
  lib:sander missing required value at lib:assetCode
All lab checks passed.
~~~

## 从一个变量写起

这一章都改[第 12 章](12-capstone.md)的 `study/west/` 副本。先别开推理。把这段保存为 `study/east.rq`，用第二个代码块第一行直接查事实。第二行留给后面的改动，每次改完 `study/west/find-tools.rq` 或数据都用它。

~~~sparql
PREFIX lib: <https://example.org/tool-library#>
SELECT ?tool ?code WHERE {
  ?tool lib:keptAt lib:eastSite .
  ?tool lib:assetCode ?code .
}
ORDER BY ?code
~~~

~~~sh
python examples/practice.py query study/west/data.ttl study/east.rq
python study/west/run.py
~~~

`PREFIX` 展开名字，`WHERE` 里的点结束一项匹配。先用第一条填 `?tool`，有 drill、ladder 两种填法。第二条只能拿同一件的编号，剩两行。`SELECT` 取列，`ORDER BY` 排序。试把第二条的 `?tool` 单独改成 `?other`，重跑第一条命令。两件工具各能搭配两个编号，变四行，其中两行把别人的编号贴到了自己身上。把变量改回去。第 11 章出现过两个名字指向一件实物，这里是两个独立变量产生了错配。两种错误都不能只靠删重复行解决。

**练习。** 暂时把查询改成数据中记录的方向，并删去 `StoredTool` 类型模式。运行脚本时去掉 `--check`，做完后还原查询。推理前能看到几条记录？

<details>
<summary>需要一点提示</summary>

直接读 data.ttl，逐条用工具自身的地点和编号填变量。

</details>

<details>
<summary>核对判断与理由</summary>

使用 `?tool lib:keptAt lib:eastSite ; lib:assetCode ?code .` 时，推理前就能看到两条。还可以在 `study/west/data-invalid.ttl` 末尾另起一行加 `lib:sander lib:assetCode 103 .`，运行副本，随后删掉这行。值虽然存在，但 Turtle 会把它当作整数，因此 SHACL 报告图会出现数据类型违规。

</details>

<a name="count-tools"></a>

## 报表 3 行，登记 3 条，为什么还要退回？

**先用纸笔判断。** 东区的存放清单有电钻、梯子、抛光机三条记录。Agent 查到下面三行，打算回复“每件都恰好有一个编号，可以验收”。你会放行吗？用手遮住右栏，逐一勾掉清单上的名字。

| 工具 | 资产编号 |
| --- | --- |
| 电钻 | T-101 |
| 梯子 | T-102 |
| 电钻 | T-104 |

<details>
<summary>先找出两处需要核实的地方</summary>

电钻出现两次，抛光机一次也没出现。报表每行是一对“工具、编号”。电钻多出的一行正好抵消了抛光机缺的一行。即使三个编号都不同，也不能据此把 T-104 转给抛光机。它可能是电钻的旧编号，抛光机还在等贴标。

</details>

### 每次只改一处，让报表连续三次返回 3 行

从首页直接跳来的读者，先按[第 12 章](12-capstone.md)初始化 `study/west`。在仓库根目录运行 `python study/west/run.py --check`，确认看到 `All lab checks passed.`。若失败，先备份已有练习，再按第 12 章恢复原版。下面只编辑副本。

把查询保存为 `study/code-counts.rq`。它直接读存放记录，两种方向都认。先找出登记过的工具，再看每件有几个编号。

~~~sparql
PREFIX lib: <https://example.org/tool-library#>
SELECT ?tool (COUNT(DISTINCT ?code) AS ?codes) WHERE {
  { ?tool lib:keptAt lib:eastSite }
  UNION
  { lib:eastSite lib:stores ?tool }
  OPTIONAL { ?tool lib:assetCode ?code }
}
GROUP BY ?tool
ORDER BY ?tool
~~~

- `OPTIONAL` 让没有编号的抛光机留下来。写成必填，整条记录就消失了。
- `GROUP BY ?tool` 把同一个工具 IRI 的匹配放到一起，每组输出一行。
- `COUNT(DISTINCT ?code)` 数每组不同的编号值。没填是 0。若改成 `COUNT(*)`，连空着编号的那行也会数进去。空字符串则是一个值，见[第 4 章](04-place-in-stack.md#blank-codes)。

下面是两行**分步**使用的数据。打开 `study/west/data.ttl`，先只在末尾追加第一行。

~~~turtle
lib:drill lib:assetCode "T-104" .
lib:polisher lib:keptAt lib:eastSite .
~~~

每步都运行下面两条命令。第一条看推理后的明细和 `SHACL base data conforms`，第二条看每件登记工具的编号数。脚本末尾还会另外加入砂光机，那份报告暂时放在一边。

~~~sh
python study/west/run.py
python examples/practice.py query study/west/data.ttl study/code-counts.rq
~~~

1. **多一个编号。** 只加了第一行。报表有几行？有几个不同的工具 IRI？
2. **多一条登记。** 保留第一行，再追加第二行。报表里哪一行变了？逐件计数里谁变了？
3. **核实归属。** 假设刚查到签收单，证实 T-104 属于抛光机。在刚加的第一行里把 `lib:drill` 换成 `lib:polisher`，保留第二行。不要改原来的 T-101。再跑一次。

<details>
<summary>对照结果，解释为什么只有最后一次通过</summary>

| 步骤 | 报表行数 | 报表中不同的工具 IRI 数 | 按登记逐件数编号 | 基础校验 |
| --- | ---: | ---: | --- | --- |
| 1 | 3 | 2 | 电钻 2，梯子 1 | 失败 |
| 2 | 3 | 2 | 电钻 2，梯子 1，抛光机 0 | 失败 |
| 3 | 3 | 3 | 电钻 1，梯子 1，抛光机 1 | 通过 |

第 2 步就是开头的报表。第二条命令输出的左列是工具 IRI，右列是编号数。找到结尾为 `#drill | 2` 和 `#polisher | 0` 的两行。回到第一条命令的基础校验结果，查找 `lib:drill violates sh:MaxCountConstraintComponent` 和 `lib:polisher missing required value`。前者超过上限，后者没达到下限，输出顺序可能不同。第 3 步，T-104 所在行的工具变了，行数没变。

在第 2 步，报表即使用 `SELECT DISTINCT ?tool ?code` 仍有三行，电钻的两行对应不同编号。只取 `SELECT DISTINCT ?tool` 会留下两个名字，已经被必填编号过滤掉的抛光机仍然回不来。要查漏，得从存放清单出发。第 3 步能确认的是这份图里三个工具 IRI 各有一个字符串编号。现场实物数量还需盘点或核对身份记录。

</details>

**做完复原。** 删除本节追加的两行，重跑 `python study/west/run.py --check`。确认通过再做西区练习。

**换成发货业务。** 一张订单分成两个包裹。系统要求每个包裹恰好一个当前运单号。报表两行都是包裹 A，包裹 B 只在装箱单上。Agent 能把订单标成“运单齐全”吗？该从哪张清单开始，按什么分组？

<details>
<summary>检查你的验收方案</summary>

先从装箱单取出 A 和 B，按包裹 ID 分组，保留没有运单的包裹。核对 A 的两行是同一运单的重复记录，还是两个不同的当前运单号。B 缺号已经足以暂停验收。需要和承运商的绑定记录核实，不能按订单总数补配。

</details>

规范依据见 W3C 的 [DISTINCT](https://www.w3.org/TR/sparql11-query/#modDistinct)、[COUNT](https://www.w3.org/TR/sparql11-query/#defn_aggCount) 和 [SHACL 最大数量约束](https://www.w3.org/TR/shacl/#MaxCountConstraintComponent)。

## 热身练习 · 西区的扳手为什么从查询结果里消失了？

西区服务点收到一把扳手。扩展后的模型应该能回答两个问题。西区服务点存放了哪些工具？哪些工具记录符合资产编号要求？

1. 在 `study/west/data.ttl` 里操作。把 `westSite` 建成服务点，把 `wrench` 建成工具，录入存放关系，并指定资产编号 T-201。
2. 在副本的 `find-tools.rq` 里把 `lib:eastSite` 改为 `lib:westSite`。运行副本中的 `run.py` 时去掉 `--check`，因为验证模式使用的是原始案例的预期答案。
3. 把扳手记录中 `lib:westSite` 后的分号改成句号，再删掉编号那一行并重新运行。分别查看基础数据的 SHACL 结果，以及加入故意缺少编号的砂光机后的结果。恢复扳手的编号后，基础数据应重新通过校验。

<details>
<summary>参考答案</summary>

在副本的 `data.ttl` 中追加以下内容。

~~~turtle
lib:westSite a owl:NamedIndividual, lib:Site .
lib:wrench a owl:NamedIndividual, lib:Tool ;
    lib:keptAt lib:westSite ;
    lib:assetCode "T-201" .
~~~

切换到西区服务点的查询后，推理前有零条，推理后有一条，为 `lib:wrench T-201`。基础数据校验通过。去掉扳手的编号会使基础数据校验失败，查询也不再返回扳手，因为查询要求编号存在。反向关系和推断出来的类型仍然成立。

</details>

**延伸练习。** 同一把扳手被借过两次。谁借走了它，哪天借的，是否有归还日期？试着按[第五章的借用事件模型](05-design-method.md)，为每次借用写一条独立记录，分别关联工具、借用者和日期。再写一条查询，用 `OPTIONAL` 匹配归还日期，保留缺少日期的记录。

<details>
<summary>延伸题的一种写法</summary>

在副本中沿用 `lib:`，加入这两条记录。

~~~turtle
lib:l1 lib:item lib:wrench ; lib:borrower lib:jo ; lib:out "Mon" ; lib:back "Tue" .
lib:l2 lib:item lib:wrench ; lib:borrower lib:lin ; lib:out "Thu" .
~~~

在 `study/west/data.ttl` 追加上面两行。把下面的查询保存为 `study/back.rq`。它返回四列，独立运行，保留原来两列的 `find-tools.rq`。

~~~sparql
PREFIX lib: <https://example.org/tool-library#>
SELECT ?loan ?who ?out ?back WHERE {
    ?loan lib:item lib:wrench ; lib:borrower ?who ; lib:out ?out .
    OPTIONAL { ?loan lib:back ?back }
}
ORDER BY ?loan
~~~

~~~sh
python examples/practice.py query study/west/data.ttl study/back.rq
~~~

观察 `l2` 那行的 `—`。试把 `OPTIONAL { ?loan lib:back ?back }` 换成 `?loan lib:back ?back .`，保存并重跑。

两行都有借出时间，第二行的归还时间没有绑定。去掉 OPTIONAL 的外层结构并把归还关系改成必选后，只剩第一行。未绑定也可能因为资料延迟。

</details>

[W3C SPARQL 查询语言](https://www.w3.org/TR/sparql11-query/) · [W3C SHACL](https://www.w3.org/TR/shacl/)

---

[← 上一节 · 第十二章　先跑一遍，认识三种实验结果](12-capstone.md) · [下一节 · 13.2　为什么两笔借用算出了四次？ →](13b-weekly.md)
