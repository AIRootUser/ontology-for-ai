# 10.2　从真实本体借用观测模型

[English](../../en/book/10b-observations.md) · [学习路线](../../../README.zh-CN.md) · [术语表](reference.md) · [开源项目精读](field-guide.md)

维修员给 T101 的电池测了两次电压，第一次记下 18.2 V，第二次记下 17900 mV。他问电压升了还是降了。先别换算。要是第二次换了一块电池，这两个数还能说明同一块电池的变化吗？

如果在电钻上挂两个 `:voltage` 和两个 `:time`，你会得到两个数值和两个时间。无论交换哪一次的时间，三元组集合都相同。关联已经丢失，后面的查询无法还原。这和第 5 章丢掉借用单号后的困境相同。

## 从开源模型里读出可复用的部分

打开 [W3C 的手机气压计实例](https://github.com/w3c/sdw/blob/7bd73ac1f7e19a252db2f68a6c0d6f96c0094687/ssn/integrated/examples/iphone_barometer-sosa.ttl#L20-L53)。先找到手机、传感器、被观测的大气和两条观测。手机承载传感器，传感器做观测，观测描述大气的某项性质。沿着两次观测各自的边读，就能知道哪个时间对应哪个结果。

| 用一句话提问 | SOSA 提供的角色 | 在维修台上 |
| --- | --- | --- |
| 发生了哪一次测量 | `sosa:Observation` | r1 或 r2 |
| 测的是谁的性质 | `sosa:hasFeatureOfInterest` | 电池 battery9 |
| 测了什么 | `sosa:observedProperty` | 端电压 terminalVoltage |
| 谁执行测量 | `sosa:madeBySensor` | 电压表 meter |
| 产生了什么值 | `sosa:hasSimpleResult` | 18.2 或 17900 |
| 哪时得到结果 | `sosa:resultTime` | 09:00 或 10:00 UTC |

```mermaid
flowchart LR
    t["电钻 T101"] -->|装有| b["电池 9"]
    r1["观测 r1"] -->|测量对象| b
    r2["观测 r2"] -->|测量对象| b
    r1 -->|仪表| m["电压表"]
    r2 -->|仪表| m
    r1 --> x["09:00 · 18.2 V"]
    r2 --> y["10:00 · 17900 mV"]
```

在[本地数据](../../../examples/fieldwork/readings.ttl)里，`sosa:` 开头的词沿用标准定义。`:hasBattery` 和 `:unit` 由本课程定义。读者可以用任意前缀，展开后的 IRI 必须一致。这里直接引用词汇，练习无需自动下载整个本体。若打算依赖上游的推论，另行记录加载的模块、版本及其带来的公理。

## 跟着一条数值走完计算

[查询](../../../examples/fieldwork/volts.rq)先沿 T101 找到 battery9，只接收对这块电池测得的端电压。接着用一张两行的小表查换算因子。这里的单位是课程数据约定，每次观测只有一个数和一个单位。

~~~sparql
VALUES (?unit ?factor) { (:volt 1.0) (:millivolt 0.001) }
BIND (?value * ?factor AS ?volts)
~~~

第一行乘 1，仍为 18.2 V。第二行乘 0.001，得到 17.9 V。按结果时间排序，后一次比前一次低 0.3 V。这两次读数本身解释不了原因。普通数值比较会把 17900 排在 18.2 前面，类型都写成十进制也无法纠正单位差异。

按[首页说明](../../../README.zh-CN.md#跑一次实验)装好依赖，在仓库根目录运行下面的命令。

~~~sh
python examples/fieldwork/check.py
~~~

这条命令检查仓库自带的样例，包含对数值、单位和电池的改动。全部应显示 `PASS`。下面用自己的文件逐步排查。

## 能向 Agent 报告电压下降吗？

**先预测。** 导入程序保留了 r2 的 `17900` 和 `:millivolt`，又把报表里的 `17.9` 和 `:volt` 写回了同一个 r2。两个写法都对。现在图里还看得出哪个数配哪个单位吗？如果 Agent 要总结两次读数的差值，你会放行吗？

### 先查原始记录，再看报表

运行下面的命令准备练习副本。`init` 会保留旧文件。做过本节的读者请先备份自己的改动，再从 `examples/fieldwork/` 复制最新版 `readings.ttl` 和 `volts.rq` 到 `study/`。后续只改练习副本。

~~~sh
python examples/practice.py init
~~~

把这段查询另存为 `study/units.rq`。它从每个观测标识出发，分开找数值和单位。`OPTIONAL` 让缺一项的记录也能留下，空格显示为 `—`。它会列出所有观测，包括其他电池的读数。

~~~sparql
PREFIX : <https://example.org/workshop#>
PREFIX sosa: <http://www.w3.org/ns/sosa/>
SELECT ?reading ?value ?unit WHERE {
  ?reading a sosa:Observation .
  OPTIONAL { ?reading sosa:hasSimpleResult ?value }
  OPTIONAL { ?reading :unit ?unit }
}
ORDER BY ?reading ?value ?unit
~~~

每次保存后都按顺序运行这两条命令。第一条列出图里能匹配的组合，第二条生成 T101 的电压报表。先用原文件核对，两个结果都应有两行。完整地址末尾的 `#r1` 和 `#r2` 就是本节的两个标识。报表中的 `18.20` 和 `17.900` 相差 0.3 V。

~~~sh
python examples/practice.py query study/readings.ttl study/units.rq
python examples/practice.py query study/readings.ttl study/volts.rq
~~~

### 做一次有问题的导入

在 `study/readings.ttl` **末尾追加**下面这行，保留 r2 原来的事实。再运行上面两条命令。只看 r2，试着指出哪一条边把 `17.9` 专门连到了 `:volt`。

~~~turtle
:r2 :unit :volt ; sosa:hasSimpleResult "17.9"^^xsd:decimal .
~~~

<details>
<summary>为什么第一次输出有 5 行，第二次只有 1 行？</summary>

没有那条边。分号后面沿用主语 `:r2`，写在同一行也只增加了两条独立事实。两个数各自都能匹配两个单位。把第一条查询里的四种 r2 组合逐个手算，就能看出直接换算的危险。

| r2 的数值 | 匹配到的单位 | 如果直接换算成伏 |
| --- | --- | --- |
| 17900 | `:millivolt` | 17.9 |
| 17900 | `:volt` | 17900 |
| 17.9 | `:millivolt` | 0.0179 |
| 17.9 | `:volt` | 17.9 |

再加上 r1 就有 5 行。即使合并两个 17.9，另外两个错误组合还在。取第一行也没有证据。

打开 [volts.rq](../../../examples/fieldwork/volts.rq)，看内层 `SELECT`。`GROUP BY ?reading` 按观测分组，两个 `COUNT(DISTINCT …)` 分别数不同的原始值和单位。这里各有 2 个。`HAVING` 只保留两项都恰好为 1 的标识。缺任何一项，内层就匹配不到完整记录。外层再用 `isNumeric` 检查数值类型，用 `VALUES` 查单位。r2 被排除，报表只剩 r1。

给 Agent 的回复可以写成“09:00 测得 18.2 V。10:00 的 r2 有两个数值和两个单位，无法确认配对，暂不计算变化，请核对仪表原始记录。”只看到报表时，连排除原因也不能确定。

</details>

### 删掉追加行，再一次只改一处

每行实验都从原文件开始。先预测，再运行两条命令。表中只数 r2，r1 始终保留。删除属性时删掉它所在的整行。

| 对 r2 做的改动 | 第一条查询中 r2 的证据 | 报表保留 r2 吗？ |
| --- | --- | --- |
| 把 `:millivolt` 换成 `:mV` | 1 行，只有未登记的单位 | 否 |
| 保留原单位，末尾追加 `:r2 :unit :mV .` | 2 行，两个单位标识 | 否 |
| 末尾追加 `:r2 :unit :millivolt .` | 1 行，同一三元组写两遍 | 是，17.9 V |
| 只追加 `:r2 sosa:hasSimpleResult "17.9"^^xsd:decimal .` | 2 行，两个值、一个单位 | 否 |
| 删掉 `:unit :millivolt ;` | 1 行，单位为 `—` | 否 |
| 把 `"17900"^^xsd:decimal` 换成 `"17900"` | 1 行，终端看起来仍是 17900，文件里是字符串 | 否 |

第二行最容易漏掉。先查换算表会悄悄丢掉 `:mV`，留下一个看似正确的 17.9 V。把原始计数放进独立子查询，才能在筛选前看见两个标识。仅凭缩写不能替来源系统确认含义。

**修复后再交给 Agent。** 本例的[原始记录](../../../examples/fieldwork/readings.ttl)确认 r2 只测了一次，保留 17900 毫伏，把伏数留给查询计算。恢复文件并重跑，确认报表回到两行。如果源头确实测了两次，分别建观测标识并绑定各自的时间、值和单位。本练习假定每次观测只有一个被测对象和结果时间，查询没有验证这两项的唯一性。

**迁移题**　冷柜同一次采样的原始列是 `4 °C`，界面显示 `39.2 °F`。导入后同一标识下有两个数和两个单位。Agent 能据此发出“超过 8 °C”的告警吗？

<details>
<summary>核对告警依据</summary>

先标记配对问题，保留核查请求。把 39.2 和摄氏度拼起来会误报。若来源确认华氏度是展示值，保留原始的 4 °C 并按需换算。这次采样没有超过阈值，不能由此断言全天都合规。

</details>

参考 [SPARQL 子查询](https://www.w3.org/TR/sparql11-query/#subqueries)和[分组聚合](https://www.w3.org/TR/sparql11-query/#aggregates)。

## 模型可以用到哪里？

- **时间**　仪表在 09:00 采样，09:05 算出结果，09:20 上传。结果时间填 09:05。现象对应的时刻或区间可用 `sosa:phenomenonTime` 连接时间实体。上传时间另记来源系统的接收记录。
- **部件变更**　本例假设两次测量期间装的是同一块电池。若电池可更换，要保存安装事件和有效期。用今天的电池清单回查上个月，会把正确的历史测量漏掉。
- **数据交换**　约定只有一个简单值时，本地单位字段够用。需要同时表达单位、不确定度和校准信息时，可以用 `sosa:hasResult` 指向有独立身份的结果，再选合适的量值词表。

**迁移题**　同一台冷柜有上下两层，探头在中午互换。要比较上层上午和下午的温度，应该沿探头还是沿被测对象分组？

<details>
<summary>先画图，再核对</summary>

给上层和下层各一个标识，每次观测都指明对应区域、温度、时间和实际探头。按上层区域筛选才能跨过换探头的时刻。按探头分组回答的是仪器的读数历史。若只保存了探头编号，必须另有带有效期的安装记录，才有证据恢复对应关系。

</details>

查阅 [SOSA 观测](https://www.w3.org/TR/vocab-ssn/#SOSAObservation)、[现象时间](https://www.w3.org/TR/vocab-ssn/#SOSAphenomenonTime)和[结果时间](https://www.w3.org/TR/vocab-ssn/#SOSAresultTime)。

---

[← 上一节 · 第十章　数据类型、注释和本体版本](10-datatypes-metadata.md) · [下一节 · 第十一章　选择语义、语言子集和工具 →](11-semantics-tools.md)
