# 6.2　同叫“电钻”，为什么不能合并？

[English](../../en/book/06b-catalogs.md) · [学习路线](../../../README.zh-CN.md) · [术语表](reference.md) · [开源项目精读](field-guide.md)

馆员发现，搜“电钻”只能搜到借用库里的工具。维修部也有一批，放在“钻拧工具”下。有人提议把两个词条合并。先做一个测试。维修部明天录入一把只能拧螺丝的电动螺丝刀，读者搜“能在木板上钻孔的工具”时，该不该承诺它能用？

这里有两种需求。搜索希望多找一些候选，现场借用需要确认一件实物具备某个能力。混用同一条“相同”关系，就会把搜索上的便利变成对设备的错误承诺。

## 给四种东西起名字

| 你指的是什么 | 图中的写法 | 什么变化会影响它 |
| --- | --- | --- |
| 屏幕上显示的词 | `"电钻"@zh` | 英文界面会显示另一个标签 |
| 分类目录的一条记录 | `:drills`，一个 SKOS 概念 | 编辑可以调上级、换标签，保留原有链接 |
| 可以让实物成为成员的类 | `:Drill`，一个 OWL 类 | 给类增加必要条件，会影响对其成员的判断 |
| 能拿走的那一件 | `:T101` | 它可以报修，同时另一把同型号的 T103 仍可在架上 |

SKOS 是表达受控词表的标准。把一条概念想成图书馆目录中的一张卡片。卡片可以写多种语言，有一个所在的词表，还能指向更宽泛的概念。卡片本身不会被读者借走。

```mermaid
flowchart LR
    t["实物 T101"] -->|类型| d["类 Drill"]
    u["实物 T103"] -->|类型| d
    t -->|目录归类| c["概念 drills"]
    u -->|目录归类| c
    c -->|首选标签| l["电钻 · zh"]
    c -->|上级| p["电动工具"]
    p -->|上级| e["设备"]
```

打开[目录数据](../../../examples/fieldwork/catalog.ttl)。先读这三句。前缀沿用文件开头。

~~~turtle
:T101 a :Drill ; :category :drills ; :model :D18 .
:T103 a :Drill ; :category :drills ; :model :D18 ; owl:differentFrom :T101 .
:drills skos:prefLabel "电钻"@zh, "Electric drills"@en .
~~~

`a` 断言类成员关系。`:category` 是这个项目约定的“目录归类”关系。只保留后者就无法凭 SKOS 自动推出前者。两台工具用了同一个型号，仍明确标为不同实物。发布 IRI 时宜采用稳定的内部标识。把展示名改为“手持电钻”通常只需要更新标签。每个语言标签至多保留一个首选名称，同一语言的其他常用名可以放在 `skos:altLabel`。

## 三个词表，一条会越走越偏的路径

借用库 A 收录电钻，维修部 B 同时接收电钻和螺丝刀，门店 C 单列螺丝刀。把 A 的“电钻”和 B 的“钻拧工具”连起来，再把 B 的“钻拧工具”和 C 的“电动螺丝刀”连起来。

| 选哪种关系 | 你承诺了什么 | 下一步可以做什么 |
| --- | --- | --- |
| `skos:closeMatch` | 在某些检索场景足够接近 | 在“找谁维修”页面推荐邻近词。两跳不会自动推出首尾近似 |
| `skos:exactMatch` | 在广泛的检索场景中有很高的互换把握 | 该关系有传递性。两段都用它，就要能为首尾的精确映射负责 |
| `owl:sameAs` | 两个个体名指同一对象 | 同一个体的相关断言可在这两个名字之间传递。先核对身份和来源 |

若清楚知道一个检索范围严格包含另一个，可评估 `skos:broadMatch` 或反向的 `skos:narrowMatch`。本例只拿到了检索人员的推荐，没有完整的收录细则。先采用较弱的近似映射，记录适用场景和复核人。

## 为什么祖先查得到，直接关系却查不到？

图里从“电钻”到“设备”要走两步。读取[现成查询](../../../examples/fieldwork/catalog.rq)，把 `skos:broader+` 念成“沿上级走一步或更多步”。查询会返回 T101 和 T103，各有一个中文首选标签。把加号去掉就只匹配直接的一步，这份数据返回零行。沿路径找到祖先，原图不会因此多出一条直接边。SKOS 还专门提供 `skos:broaderTransitive` 表达传递层级。普通图查询不会自行加载它的推理规则。

装好[实验环境](../../../README.zh-CN.md#跑一次实验)后可验证。后半段是第 10.2 节的读数练习。

~~~sh
python examples/fieldwork/check.py
~~~

**迁移题**　两家图书馆都用“历史”作中文首选词，一家只收地方史，另一家收世界通史。能否按标签批量生成精确映射？两个目录恰巧都登记了同一 ISBN，又能得出什么？

<details>
<summary>提示与答案</summary>

先查目录入选规则，再查实体标识的粒度。标签相同只能生成待审核的候选。确认范围后再选择上下位或其他映射，也可能不连。ISBN 可用于核对出版物版本或产品形式，不能据此把两馆的单册合成一本。给每个单册保留馆号和条码，拿“一册丢失、另一册完好”检验设计。

</details>

## 自己跑一次目录检索

用[上一节的练习目录](06-rdf-to-owl.md#desk)。`.ttl` 放事实，`.rq` 放问题。运行下面一行。打开 `study/catalog.rq`，从 `WHERE` 读起。问号代表待填的格子。同名格子每次必须填同一个值。`SELECT` 决定交给你的列。

~~~sh
python examples/practice.py query study/catalog.ttl study/catalog.rq
~~~

拿 T101 手算。先填 `?concept = :drills`，经 `:powerTools` 到 `:equipment`，最后在起点概念取中文首选标签。T103 走同一路径。输出是两个实物，各带“电钻”。现在只删 `broader+` 的加号，重跑得到 **0 行**。因为每件实物的类别都要走两步才能到设备。恢复加号，改 `"zh"` 为 `"en"`，应看到两行 `Electric drills`。改回原样。

为什么先改路径再改语言？同时改两个条件，零行时就分不清究竟没走到祖先，还是走到了却没有该语言的标签。

<a name="catalog-evidence"></a>

## 给 Agent 的验收题，改个名字会多出一把能用的工具吗？

读者问：“**借用库电钻目录里的哪些实物通过了木板钻孔测试？**”维修部也接入了搜索。先用纸笔判断，搜到的结果里，哪些能写进答复？这里直接运行 Agent 可以调用的两条查询，不需要启动模型。

| 实物 | 所属词条 | 中文首选词 | 这件实物的测试记录 |
| --- | --- | --- | --- |
| T101 | 借用库 `:drills` | 电钻 | 通过 |
| T103 | 借用库 `:drills` | 电钻 | 没有记录 |
| R7 | 维修部 `:driversAndDrills` | 钻拧工具 | 未通过 |

维修部把中文显示名也改成“电钻”。**按中文首选词精确搜“电钻”，改名前后分别有几件？能向读者确认通过测试的又有几件？** 先写下两个名单。假设每件实物至多有一条可信的当前测试记录。

### 在副本里重现同名

如果从首页直接跳到这里，先按[上一节](06-rdf-to-owl.md#desk)装好环境，在仓库根目录运行 `python examples/practice.py init`。用编辑器打开 [examples/fieldwork/catalog.ttl](../../../examples/fieldwork/catalog.ttl)，**另存为** `study/search.ttl`，保留原有前缀和全部事实。在文件末尾另起一行追加以下两句。这里的 `:passedWoodTest` 是本练习定义的测试结果，`true` 和 `false` 是布尔值。不要为 T103 添加测试记录。

~~~turtle
:T101 :passedWoodTest true .
:R7 :category :driversAndDrills ; :passedWoodTest false .
~~~

新建 `study/names.rq`，粘贴下面的查询。先看 `WHERE`。第一行从实物找到词条，第二行要求**同一个** `?concept` 有指定的中文标签。`OPTIONAL` 尝试补上这件实物的测试结果，找不到也保留这一行。`ORDER BY` 按实物标识排序，方便逐行比较。

~~~sparql
PREFIX : <https://example.org/workshop#>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
SELECT ?item ?concept ?passed WHERE {
  ?item :category ?concept .
  ?concept skos:prefLabel "电钻"@zh .
  OPTIONAL { ?item :passedWoodTest ?passed }
}
ORDER BY ?item
~~~

~~~sh
python examples/practice.py query study/search.ttl study/names.rq
~~~

先运行一次。然后只在 `study/search.ttl` 的 `:driversAndDrills` 词条中把 `"钻拧工具"@zh` **替换**成 `"电钻"@zh`，保存并重跑。不要追加第二个中文首选词。每个词条在一个语言标签下至多有一个首选词，不同词条可以同名。

<details>
<summary>核对两次结果，找出哪条边变了</summary>

第一次只有 T101 和 T103。改名后多了 R7。终端显示完整地址，表中只保留 `#` 后面的部分。

| item | concept | passed |
| --- | --- | --- |
| R7 | driversAndDrills | `false` |
| T101 | drills | `true` |
| T103 | drills | `—` |

R7 仍然指向维修部词条，改变的只有词条的 `skos:prefLabel`。查询没有沿 `skos:closeMatch` 走。两个目录可以一起搜。维修部还接收螺丝刀，仅凭同名就把两个词条合成一个，会丢掉这个范围差异。

R7 有未通过记录。T103 的 `—` 是练习程序表示没有匹配值的符号，尚不能判断它能否通过。即使它和 T101 都是 D18，也不能拿另一把的测试结果来填空。

</details>

### 把读者的两个条件写进查询

保留同名。新建 `study/passed.rq`。第一行条件固定借用库的词条标识，第二行要求**同一件实物**有通过记录。读者没有询问显示名，所以这里用不到标签。

~~~sparql
PREFIX : <https://example.org/workshop#>
SELECT ?item WHERE {
  ?item :category :drills .
  ?item :passedWoodTest true .
}
ORDER BY ?item
~~~

~~~sh
python examples/practice.py query study/search.ttl study/passed.rq
~~~

把维修部的首选词改回原名，再查一次。然后恢复同名。

**再做两次独立检查。** 先把 R7 的 `false` 改为 `true`，分别重跑两条查询。还原 R7 后，在末尾另起一行添加 `:T103 :passedWoodTest true .`，再跑。哪个改动会改变答复？

<details>
<summary>核对证据，写给读者一句话</summary>

改名前后都只能确认 T101。试想只从同名的搜索结果里挑出 `true` 的行。第一次看似答对了，一旦 R7 也通过测试，就会错把它列进来。第二条查询仍会排除 R7，因为它只挂在维修部词条下。补上 T103 的通过记录后，结果才从一行变成两行。

仅改名时，可以答：“借用库电钻中，T101 有钻孔测试通过记录。T103 暂无记录，需要核实。” 这份数据没有在架或预留信息，不能再承诺现在就能借走。回到上面的图书馆迁移题，试着把“词条、实物、测试结果”换成“主题词、单册、在架记录”。

</details>

### 屏幕上都有 `true`，为什么通过名单少了一件？

沿用上一步的副本。两个词条都叫“电钻”，R7 为 `false`，T101 和 T103 都有一条 `true` 记录。先确认 `passed.rq` 返回 T101、T103。现在模拟一次导出错误。在 `study/search.ttl` 中只给 T103 的值加一对英文双引号，把原来那行**替换**为 `:T103 :passedWoodTest "true" .`。不要保留旧行。

先预测哪份名单会变化。保存后重跑下面两条命令。假如助手只看第一份结果就回答“两件都通过”，你会要求它补查什么？

~~~sh
python examples/practice.py query study/search.ttl study/names.rq
python examples/practice.py query study/search.ttl study/passed.rq
~~~

<details>
<summary>核对类型，再决定能否把 T103 写进答复</summary>

搜索仍显示 `T103 | drills | true`，通过名单却只剩 T101。练习程序把值转成文字来显示，原来的类型没有显示出来。把下面的查询存为 `study/result-types.rq`。它先找借用库里有测试记录的电钻，再用 [`DATATYPE`](https://www.w3.org/TR/sparql11-query/#func-datatype) 把每个值的类型放进第三列。

~~~sparql
PREFIX : <https://example.org/workshop#>
SELECT ?item ?passed (DATATYPE(?passed) AS ?type) WHERE {
  ?item :category :drills .
  ?item :passedWoodTest ?passed .
}
ORDER BY ?item
~~~

~~~sh
python examples/practice.py query study/search.ttl study/result-types.rq
~~~

只看地址末尾的名字。

| 实物 | 屏幕上的值 | 类型 | 能匹配 `passed.rq` 吗？ |
| --- | --- | --- | --- |
| T101 | `true` | `#boolean` | 能 |
| T103 | `true` | `#string` | 不能 |

[Turtle 的字面量规则](https://www.w3.org/TR/turtle/#literals)让 `true` 表示布尔值，而单独写 `"true"` 得到字符串。两行都能解析。`passed.rq` 要求的是这件实物有布尔值 `true` 的记录。

**先给读者答复。** “T101 有通过记录。T103 的结果字段是文本，需核对原始检测单。” 不能把 T103 报成未通过，也不能替来源系统猜测文本的含义。

**再验证修复。** 假设已核实 T103 确实通过，且导出时误加了引号。只把这条记录改回 `:T103 :passedWoodTest true .`，保存并重跑三条查询。搜索显示不变，T103 的类型变为 `#boolean`，通过名单恢复为 T101、T103。

</details>

核对依据见 [SKOS 词汇标签](https://www.w3.org/TR/skos-reference/#labels)、[语义关系](https://www.w3.org/TR/skos-reference/#semantic-relations)和[跨词表映射](https://www.w3.org/TR/skos-reference/#mapping)。另见 [SPARQL 可选匹配](https://www.w3.org/TR/sparql11-query/#optionals)。

---

[← 上一节 · 第六章　把意思写成 RDF，再读懂 OWL](06-rdf-to-owl.md) · [下一节 · 第七章　建立类层级，连接事实，辨认身份 →](07-core-owl.md)
