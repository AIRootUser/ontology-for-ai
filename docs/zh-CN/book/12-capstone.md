# 第十二章　先跑一遍，认识三种实验结果

[English](../../en/book/12-capstone.md) · [学习路线](../../../README.zh-CN.md) · [术语表](reference.md) · [按主题查阅](coverage.md)

想直接做北区项目？[结课任务在第十五章](15-north-site.md)。第一次操作请从这里开始。你只需要把原始输入、推理后的图和校验报告区分开。暂时不用写查询，也不用安装 Protégé。

## 在运行之前先猜一次

翻开 [data.ttl](../../../examples/tool-library/data.ttl)。东区的电钻和梯子都有编号，文件只写了工具“存放于”东区。有人反过来查“东区存放着哪些已存放工具”，还要看到每件工具的编号。你认为会找到几行？如果加入一台缺编号的砂光机，谁会指出缺项？

```mermaid
flowchart LR
    a["原始图"] -->|直接匹配| b["原始查询"]
    a -->|补逆关系和类型| c["推理后的图"]
    c -->|同一条查询| d["再次匹配"]
    a -->|新副本与形状| e["校验报告"]
    f["缺编号的砂光机"] -->|只加入负例副本| e
```

## 不改文件，建立对照

先按[环境准备](../../../README.zh-CN.md#跑一次实验)创建 Python 环境。在仓库根目录运行以下命令。把三种输出分栏记录。

~~~sh
python examples/tool-library/run.py --check
~~~

<a name="task-12-a"></a>

**试一试 · 12-A**　两次查询为什么不一样？最后一次校验失败为什么仍能通过实验？

<details>
<summary>需要一点提示</summary>

两次用的是同一条查询。注意砂光机只出现在故意出错的副本里。

</details>

<details>
<summary>核对判断与理由</summary>

第一次 0 行，输入里还没有反向关系和所需类型。推理后 2 行，分别是电钻 T-101 与梯子 T-102。第三栏看 SHACL，原始提交通过，加入砂光机的副本因缺少 `assetCode` 失败。脚本要求负例确实被抓住，所以最后输出 `All lab checks passed.`。

</details>

## 从一行答案倒查四个文件

回到仓库根目录，运行下面两行。第一行可以重复执行，已有的修改会保留。如果已经有 `study/west`，先把这个文件夹改名备份，再运行下面两行以取得最新副本。第二行与原版相同才开始下一章。

~~~sh
python examples/practice.py init
python study/west/run.py --check
~~~

| 要追问的事 | 打开 `study/west/` 下哪个文件 | 拿电钻 T-101 核对 |
| --- | --- | --- |
| 谁说电钻放在东区 | `data.ttl` | 找得到 keptAt，找不到 stores |
| 反向边和类型从哪来 | `ontology.ttl` | 查 inverseOf 和 StoredTool 的 equivalentClass |
| 哪几个条件决定能否显示 | `find-tools.rq` | 要 stores、类型、编号三处共用同一件实物 |
| 缺编号由谁指出 | `shapes.ttl` | 先找按类型和存放关系选取工具的三条规则，再看 assetCode 的 minCount |

最后看 `run.py`。它先读前两份图，执行相同的查询两次，中间在内存里扩展。随后重新读原始图校验，再另读一份加入 `data-invalid.ttl`。所以脚本结束后去磁盘搜索推理结果，或者去 `data.ttl` 找砂光机，都会找不到。把三栏笔记各加一列“用了哪张图”。

### 结果不同时从哪里查

- 找不到模块时，用当前环境的 `python -m pip install -r requirements.txt` 安装依赖。
- 推理后仍然是零行时，先检查是否在未改动的 `examples/tool-library` 目录运行脚本，查询中的前缀应为 `https://example.org/tool-library#`。
- 接下来改数据时，用目录副本并去掉 `--check`。这个开关核对的是原始案例的预期结果。

<a name="storage-targets"></a>

## 多了一条存放记录，为什么报表还是两行？

**先预测。** 东区登记了一台抛光机，只写了它放在哪里，没写类型和编号。业务要求每一件登记存放的工具都有一个字符串编号。报表仍列出原来的两件工具。Agent 能回复“东区只有两件工具，编号齐全”吗？

在 `study/west/data.ttl` 末尾另起一行追加下面的事实，保留原来的两件工具。只改练习副本。

~~~turtle
lib:polisher lib:keptAt lib:eastSite .
~~~

每次修改后都运行这条命令。实验中去掉 `--check`，它会把结果和原版的固定答案比较。

~~~sh
python study/west/run.py
~~~

<details>
<summary>核对第二次查询和基础数据校验</summary>

推理后仍有 2 行。`keptAt` 的定义域让规则引擎推出抛光机属于 `Tool`，东区又是 `Site`，所以它满足 `StoredTool` 的定义。规则也能补出反向的 `stores`。但报表要求同一件工具还得有 `assetCode`，它缺了最后一项。

找到 `SHACL base data conforms: False` 和紧跟着的 `lib:polisher missing required value at lib:assetCode`。这条错误属于你刚改的基础数据。后面的第二份报告又加了砂光机，两件都会报错，顺序可能不同。

</details>

### 先查登记记录，再看哪些有编号

把下面的现成查询另存为 `study/east-audit.rq`。`UNION` 接受两个书写方向，`OPTIONAL` 允许编号空着，`DISTINCT` 合并相同的“工具、编号”组合。直接查询提交的事实，不用先做推理。

~~~sparql
PREFIX lib: <https://example.org/tool-library#>
SELECT DISTINCT ?item ?code WHERE {
  { ?item lib:keptAt lib:eastSite }
  UNION
  { lib:eastSite lib:stores ?item }
  OPTIONAL { ?item lib:assetCode ?code }
}
ORDER BY ?item ?code
~~~

~~~sh
python examples/practice.py query study/west/data.ttl study/east-audit.rq
~~~

应有 3 行，抛光机那行的结尾是 `#polisher | —`。现在可以回答“东区有三条不同的工具记录，其中两件有编号，抛光机的编号待核实”。没有编号的记录仍然算一条登记。仅凭这份数据还不能断言现场一共只有三件实物。

### 让校验漏掉它，再把它找回来

打开 `study/west/shapes.ttl`，对照[原版](../../../examples/tool-library/shapes.ttl)。如果副本没有下表的后两项，先备份旧文件，再从原版复制。三项决定**检查谁**，后面的 `sh:minCount 1` 等约束决定**检查什么**。满足任意一项就会检查该节点。

| 选取方式 | 这条规则会选中谁 |
| --- | --- |
| `sh:targetClass lib:Tool` | 明确登记为工具或其子类的对象，即使没有地点 |
| `sh:targetSubjectsOf lib:keptAt` | “抛光机存放在东区”左边的抛光机 |
| `sh:targetObjectsOf lib:stores` | “东区存放着抛光机”右边的抛光机 |

**第一步，只改校验范围。** 在 `sh:targetSubjectsOf lib:keptAt ;` 这一行最前面加 `#` 暂时注释掉它。重跑脚本。基础数据变成 `True`，报表仍为 2 行，核对查询仍为 3 行。数据没有补齐。校验重新读取原图，没用前一步推断的类型和反向边，抛光机这次根本没有进入检查范围。去掉 `#`，确认基础数据又是 `False`。

**第二步，只改方向。** 把抛光机那一行**替换**为下面这行。先猜哪条规则还会选中它，再运行脚本和核对查询。

~~~turtle
lib:eastSite lib:stores lib:polisher .
~~~

此时 `sh:targetObjectsOf` 选中抛光机。报表仍为 2 行，核对查询仍为 3 行，基础数据仍然失败。若把 `stores` 的主语当作工具，就会错查东区服务点。

**第三步，补上编号。** 假设资产台账已确认编号，在 `data.ttl` 末尾追加一行。

~~~turtle
lib:polisher lib:assetCode "T-104" .
~~~

再次运行两条命令。报表和核对查询现在都有 3 行，抛光机显示 `T-104`，基础数据通过。故意加入砂光机的副本仍应失败。最后删掉本节添加的存放记录和编号，确认所有目标行已恢复，运行 `python study/west/run.py --check` 再进入下一章。

**换一个场景。** 退款系统既记录“退款属于订单”，也可能记录“订单有退款”。要找出缺流水号的退款，应检查哪一端？

<details>
<summary>核对方向和能给 Agent 的结论</summary>

前一种选主语，后一种选宾语，两次都检查退款本身。保留按退款类型选取的规则，这样连没挂上订单的已知退款也能被检查。若某笔退款既没标类型，也没有这两种关系，这三条规则都看不到它。需要用来源系统的退款清单再做核对，不能把校验通过当成所有退款都有流水号的保证。

</details>

参阅 W3C 对[类目标](https://www.w3.org/TR/shacl/#targetClass)、[主语目标](https://www.w3.org/TR/shacl/#targetSubjectsOf)和[宾语目标](https://www.w3.org/TR/shacl/#targetObjectsOf)的定义。

---

[← 上一节 · 第二阶段过关　修好一份能打开的错误本体](11b-repair.md) · [下一节 · 第十三章　用 SPARQL 查询，用 SHACL 校验 →](13-query-validation.md)
