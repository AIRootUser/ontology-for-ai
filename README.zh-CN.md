# Ontology for AI · 给 AI 开发者的本体实战课

[English](README.md) · **简体中文**　|　[第一课](docs/zh-CN/book/01-why-ontology.md) · [跑一次实验](#跑一次实验) · [接入本地模型](docs/zh-CN/book/20-agent.md) · [拆解 Palantir](docs/pltr/README.zh-CN.md) · [完整目录](#curriculum)

**同一份库存，两家客户都要 8 件 F7 滤芯。为什么 AI 助手建议给一家先备 6 件，另一家却是 0 件？**

你给销售做了一个能查库存的 Agent。东仓返回 21 件空闲库存，扣掉隔离批次和规格不符的批次，只有 6 件合格。接下来，助手还得查这笔订单对应的合同。

| 订单行 | 客户合同 | 合格库存 | 本次建议 | 仍待安排 |
| --- | --- | ---: | --- | ---: |
| `SO-1042/10` | C17 允许分批交付 | 6 | **PARTIAL** · 提交 6 件待审批草案 | 2 |
| `SO-1043/10` | C42 要求一次交齐 | 6 | **REVIEW** · 备 0 件，整单转人工 | 8 |

两次评估独立读取同一份快照。**两单都缺 2 件，只有一单可以先备货。**

**本体在这里做了什么？** 仓库把 B12 这批货标为 `CERTIFIED`（已认证）。业务员知道“已认证的批次都已放行”。我们把这条通用约定写进[本体](examples/fulfillment/model.ttl)，程序就能从记录推出 B12 已放行。再核对规格、计算数量、应用合同条款，Agent 就能说明每个数字的依据。

**先猜一次，不用安装。** 这 6 件合格库存来自 B11 的 4 件和 B12 的 2 件。假设质检员把 B12 改为隔离，仓库里一件货都没搬走，两份合同也没变。现在给两家客户分别建议备几件？

<details>
<summary>展开核对你的判断，看看哪一步变了</summary>

东仓仍有 21 件空闲，合格的只剩 B11 的 4 件。C17 可以先备 **4 件**。C42 仍要求一次交齐 8 件，建议依然是 **0 件**。两单的缺口都从 2 件变成了 4 件。只看 C42 的最终建议，就会漏掉合格库存的变化。

装好环境后可以自己验证。把[实验数据目录](examples/fulfillment/data)复制到仓库根目录，副本命名为 `hold-lab`。在 `hold-lab/wms.csv` 中只把 B12 的 `CERTIFIED` 改为 `HOLD`。在下面两条运行命令的 `run.py` 后面加上 `--data hold-lab`，检查 B12 那一行是否显示“未证明放行”。

</details>

## 跑一次实验

[下载整个项目的 ZIP 压缩包](https://github.com/AIRootUser/ontology-for-ai/archive/refs/heads/main.zip)并解压。在能**同时看到** `requirements.txt` 和 `examples/` 的目录打开终端。GitHub 当前文件页的 **Download raw file** 只会保存这一份 README。

实验用 Python 3.12，默认使用合成数据和固定的离线工具选择策略。装好依赖后，无需联网、API Key、模型服务或图数据库。

**macOS 或 Linux**

~~~sh
python3.12 -m venv .venv
source .venv/bin/activate
~~~

**Windows PowerShell**

~~~powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
~~~

**检查环境。** 在同一个终端运行 `python --version`，应该看到 `Python 3.12.x`。如果创建环境时找不到命令，试试 `python3 --version` 和 `python --version`。用显示 3.12 的命令替换第一行中 `-m venv` 前面的部分，重新运行这两行。如果都没有，先安装 Python 3.12。

安装一次依赖，再运行两次同一个[履约程序](examples/fulfillment/run.py)，只换订单行。

~~~sh
python -m pip install -r requirements.txt
~~~

~~~sh
python examples/fulfillment/run.py --line SO-1042/10 --draft --lang zh
python examples/fulfillment/run.py --line SO-1043/10 --draft --lang zh
~~~

在两次输出中分别找到这两行。

~~~text
PARTIAL 可用 6 缺口 2 建议 6 仍待安排 2
REVIEW 可用 6 缺口 2 建议 0 仍待安排 8
~~~

第一单的工具轨迹以 `draft` 结束，草案从 B11 取 4 件、B12 取 2 件。第二单以 `review` 结束，**没有草案**。两次都没有预留库存。试试把第一条命令中的订单行改成 `SO-1044/10`，只要 3 件时就能满足全部需求。

## 从哪里开始学

- **想先把概念想明白**　跟[第一课](docs/zh-CN/book/01-why-ontology.md)手算两张单，再只改一个合同字段，检验结果为何翻转。全程可以先用纸笔。
- **想读懂 Palantir**　[跟一笔订单拆解 Foundry 和 AIP](docs/pltr/README.zh-CN.md)，亲手验证两份正确的草案怎样造成超卖。无需 Palantir 账号。
- **正在写 Agent**　对照[本体](examples/fulfillment/model.ttl)、[批次查询](examples/fulfillment/lots.rq)、[决策函数](examples/fulfillment/pipeline.py)和[工具权限](examples/fulfillment/agent.py)。[第 20 章](docs/zh-CN/book/20-agent.md)把固定策略换成本地模型，[第 21 章](docs/zh-CN/book/21-approval.md)重现审批时库存被抢占。
- **要接入自己的数据**　从[第 16 章](docs/zh-CN/book/16-business.md)开始，用[实验手册](examples/fulfillment/README.md#简体中文)从空目录搭建履约项目。最终接入新供应商，验证放行、拒绝和回滚。

<a name="curriculum"></a>

## 完整目录

第一课从订单入手。第 2–15 章用规模更小的工具借用库逐个练习身份、关系、推理和校验。第 16–22 章把这些方法带回履约系统。

## 第一阶段 · 概念与建模方法

| 章节 | 读完能做到 |
| --- | --- |
| [1. 同一份库存，为什么两份合同给出不同的备货方案？](docs/zh-CN/book/01-why-ontology.md) | 从 21 件空闲库存追到 6 件合格库存，解释为什么一单备 6 件，另一单转人工 |
| [2. 类、个体、属性和公理](docs/zh-CN/book/02-building-blocks.md) | 把“是一种”“是一个”“有关系”和“有属性值”分开 |
| [3. 用反例理解推理](docs/zh-CN/book/03-thinking-in-models.md) | 自己判断蕴涵、未知、类不可满足和本体不一致 |
| [4. 本体、知识图谱和数据库各做什么](docs/zh-CN/book/04-place-in-stack.md) | 找到 RDF、OWL、SPARQL、SHACL 和事务服务各自负责的事 |
| [5. 从问题到可验收的本体](docs/zh-CN/book/05-design-method.md) | 写能力问题、拆解借用事件、设计正例和反例 |

## 第二阶段 · RDF 与 OWL 2

| 章节 | 读完能做到 |
| --- | --- |
| [6.1　把意思写成 RDF](docs/zh-CN/book/06-rdf-to-owl.md) | 读写三元组、IRI、字面量、空白节点，识别 OWL 的不同语法 |
| [6.2　同叫“电钻”，为什么不能合并？](docs/zh-CN/book/06b-catalogs.md) | 用 SKOS 连接目录，保留词、类和实物各自的身份 |
| [7. 建立类层级、连接事实、辨认身份](docs/zh-CN/book/07-core-owl.md) | 运用子类、互斥、属性层级、定义域值域和身份断言 |
| [第八章 · 8.1　组合条件，哪些工具符合要求？](docs/zh-CN/book/08-class-expressions.md) | 用互斥证据区分否定和未知 |
| [8.2　“只在分站”和“至少有一个分站”](docs/zh-CN/book/08b-restrictions.md) | 切换四个条件，对照 16 组 HermiT 结果 |
| [8.3　一条记录能证明恰好一个吗？](docs/zh-CN/book/08c-cardinality.md) | 分别证明下界和上界，区分逻辑约束和提交规则 |
| [8.4　枚举列出了几个不同的状态？](docs/zh-CN/book/08d-enumeration.md) | 解释新名字、已有状态和矛盾的关系 |
| [9. 让属性自己参与推理](docs/zh-CN/book/09-property-rules.md) | 运用属性特征、属性链与复合键，解释何时产生相等 |
| [10.1　数据类型、注释和本体版本](docs/zh-CN/book/10-datatypes-metadata.md) | 写数据范围，记录模型决策，管理声明、导入和依赖版本 |
| [10.2　从真实本体借用观测模型](docs/zh-CN/book/10b-observations.md) | 读懂 SOSA，用两次电池测量验证对象、单位和时间 |
| [11. 选择语义、语言子集和工具](docs/zh-CN/book/11-semantics-tools.md) | 区分 DL 与 Full，知道何时选择 EL、QL 或 RL |
| [第二阶段过关　修好一份能打开的错误本体](docs/zh-CN/book/11b-repair.md) | 用 HermiT 分开检查一致性、可满足性和两个方向的蕴涵 |

## 第三阶段 · 从模型到验收

| 章节 | 读完能做到 |
| --- | --- |
| [12. 读懂实验输出](docs/zh-CN/book/12-capstone.md) | 先在原始数据上跑通推理、查询与校验 |
| [13.1　用 SPARQL 查询，用 SHACL 校验](docs/zh-CN/book/13-query-validation.md) | 对照推理前后的结果，查出编号错误。[报表 3 行，登记 3 条，为什么还要退回？](docs/zh-CN/book/13-query-validation.md#count-tools) |
| [13.2　为什么两笔借用算出了四次？](docs/zh-CN/book/13b-weekly.md) | 按事件计数，保留最后一笔借用和并列结果 |
| [13.3　坏数据为什么通过了校验？](docs/zh-CN/book/13c-contract.md) | 查出漏检对象，读懂报告里的节点、路径和约束 |
| [14.1　用 Protégé 或命令行检查推理](docs/zh-CN/book/14-protege.md) | 选择一条操作路线，定位一组冲突的前提 |
| [14.2　一次改动会让哪些答案失效？](docs/zh-CN/book/14b-regression.md) | 独立写查询和形状，用两次故障实验检验验收条件 |
| [15. 结课项目 · 为北区建模并验收](docs/zh-CN/book/15-north-site.md) | 交付独立模型、两次查询结果、校验与反例 |

## 第四阶段 · 企业本体、业务数据与 AI Agent

回到首页的两张订单。这次自己建模、接入四份业务数据、约束工具调用，并验证审批时库存变化会怎样。[运行手册](examples/fulfillment/README.md#简体中文)提供离线和本地大模型两条路线，数据来自合成快照。

| 章节 | 读完能做到 |
| --- | --- |
| [16. 一张订单，四种口径](docs/zh-CN/book/16-business.md) | 把“能发几件”拆成有负责人、时间点和验收条件的业务问题 |
| [17. 企业本体的边界、身份和公理](docs/zh-CN/book/17-design.md) | 区分实物、SKU、规格、批次余额和合同，画出证据路径 |
| [18. 从四份业务导出到可追溯的图](docs/zh-CN/book/18-integration.md) | 对齐复合键、单位与快照，追查一条事实来自哪一行 |
| [19. 为什么有 21 件却只能先发 6 件](docs/zh-CN/book/19-decision.md) | 用 SHACL、OWL 和 SPARQL 逐批查证，用合同规则算出建议 |
| [20. 让 AI Agent 调用有边界的业务工具](docs/zh-CN/book/20-agent.md) | 用中英文问题驱动本地模型，检查每一次工具调用 |
| [21. 从待审批草案到库存预留](docs/zh-CN/book/21-approval.md) | 重现竞争、事务回滚和重复请求，分清谁能写入 |
| [22. 第四阶段项目 · 接入一个新供应商](docs/zh-CN/book/22-acceptance.md) | 自行扩展映射并验收业务答案、权限、证据和回退 |

## 实验与附录

沿用上面的 Python 环境。在仓库根目录执行下列命令，依次检验工具借用库、目录与观测数据、周报和订单履约。最后一组测试会检查合同限制、越权调用、重复预留和回滚。

~~~sh
python examples/tool-library/run.py --check
python examples/fieldwork/check.py
python examples/loans/check.py
python examples/fulfillment/test_lab.py
~~~

- [Protégé 图解](docs/zh-CN/book/14-protege.md#gui) · [OWL 2 DL 完整案例与 HermiT 检查](examples/owl2/README.md#简体中文) · [自带查询和校验规则的作业](docs/zh-CN/book/14b-regression.md)
- [离线周报](examples/loans/report.html) · [只在分站和至少一个分站](examples/owl2/restrictions.html)。在 GitHub 文件页点 **Download raw file**，再用浏览器打开。
- [七个开源项目精读](docs/zh-CN/book/field-guide.md) · [W3C OWL 2 Primer 主题索引](docs/zh-CN/book/coverage.md) · [术语表](docs/zh-CN/book/reference.md)

**想贡献一个反例？** 按[贡献指南](CONTRIBUTING.md)提交一组最小合成数据，写清改了哪个事实、预期哪个答案变化、哪个必须保持不变。请勿上传客户合同或真实订单。

## 来源与许可

教材与案例为原创，参考了 [W3C OWL 2 Primer](https://www.w3.org/TR/owl2-primer/) 及[阅读指南](docs/zh-CN/book/reference.md)中的规范。教程文字采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，代码、可运行示例和自动化采用 [MIT 许可证](LICENSE)。第三方链接资源遵循各自的条款。
