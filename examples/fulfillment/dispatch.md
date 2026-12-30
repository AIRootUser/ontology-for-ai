# 两小时的工单，能派谁？ · Who can cover a two-hour visit?

[简体中文](#简体中文) · [English](#english) · [实验手册 / Handbook](README.md)

## 简体中文

[第 22 章](../../docs/zh-CN/book/22-acceptance.md)的迁移题。先不装软件。工单 WO42 第 10 行要求**同一个人**在 A 区完成 14:00–16:00 的服务，全程持有覆盖 HV 的有效证书。服务和预约时间均为 2026 年 6 月 1 日 UTC。以下是虚构的业务规则，三人都在当班名单上。

| 人员编号 | 服务区 | 所持证书 | 已有预约 |
| --- | --- | --- | --- |
| 甲 Alex | A | A1 覆盖 HV，12 月到期 | 15:00–16:30 |
| 乙 Blair | A | B1 覆盖 HV，15:30 到期。B2 覆盖 LV，12 月到期 | 13:00–14:00 |
| 丙 Casey | B | C1 覆盖 HV，12 月到期 | 无 |

**先交一张纸上的设计。** 画出“谁持有哪张证书，证书覆盖什么技能”。把证书到期时间放到合适的节点上。逐人写出不能派工的原因，再预测只把 B1 续到 17:00 会改变哪一行。能否沿用库存案例的办法，把两个人的空余小时加起来？

<details>
<summary>展开核对对象、身份和计算边界</summary>

| 谁提供证据 | 图上怎么找 | 要问的问题 |
| --- | --- | --- |
| 工单系统 | 工单号和行号组成 `WO42-10` | 哪个区、哪种技能、哪段连续时间？ |
| 人员与资质系统 | 人员编号 → 签发方和证号组成的 `Board-B1` → `HV` | 同一张证书能否证明所需技能并覆盖全程？ |
| 排班系统 | 班次 `Shift7` 的版本 3、当班人员和预约 `Visit20` 等 | 名单与预约是否完整？有没有时间重叠？ |

[数据文件](dispatch.ttl)末尾的[属性链](https://www.w3.org/TR/owl2-profiles/#Reasoning_in_OWL_2_RL_and_RDF_Graphs_using_Rules) `( d:holds d:covers )` 让推理器从两条边推出一条技能线索 `Blair skillHint HV`。这条边没有保留证书编号。核验时间时，沿原来的两条边找回 B1。若把 B1 的技能和 B2 的有效期拼起来，乙就会被误选。想试写规则，可以在副本里遮住最后一行再自己补回，顺序写反会触发 `STOP SKILL_CHAIN`。

[程序](dispatch.py)的 `evaluate` 按以下约定判断。服务窗含起点、不含终点。证书必须在 14:00 或之前生效，且至少到 16:00。已有预约若在 16:00 前开始、又在 14:00 后才结束，就有重叠。乙上一单恰好在 14:00 结束，可以衔接。本题不计路程，也不允许换人接力。

</details>

### 跑一次，再只改一个值

按[首页](../../README.zh-CN.md#跑一次实验)安装依赖，从仓库根目录运行。无需完成前面的库存作业。第一条读取随书样例，第二条在根目录创建副本，不会覆盖已有文件。如遇 `FileExistsError`，后面的命令一起换用新文件名。

~~~sh
python examples/fulfillment/dispatch.py --lang zh
python -c "from pathlib import Path; open('my-dispatch.ttl', 'xb').write(Path('examples/fulfillment/dispatch.ttl').read_bytes())"
~~~

预期甲 `BUSY Visit20`、乙 `SHORT_VALIDITY`、丙 `WRONG_ZONE`，结果为 `REVIEW`。三人都有 HV 线索，各自缺一项条件。

### 预约一条没少，为什么会把忙人当成空闲？

先在副本里做一次故障实验。这份排班导出只包含 Shift7 当班人员的预约。名单和预约里的人员编号必须能对上。找到 `d:Alex d:booked d:Visit20 .`，**只在这一行**把 `d:Alex` 改成 `d:Aelx`。保留 `d:complete true`，也不要改人员名单和预约时间。

如果只从名单里逐人查预约，还能查到 Alex 的 Visit20 吗？先预测，再运行。

~~~sh
python examples/fulfillment/dispatch.py --data my-dispatch.ttl --lang zh
~~~

<details>
<summary>对照程序输出，沿两个方向检查人员编号</summary>

1. 从名单出发查 Alex。现在预约挂在另一个标识 Aelx 下，Alex 看起来空闲了。这样逐人检查会错误地给 Alex 起草派工单。
2. 从预约出发查归属。Visit20 的人员编号 Aelx 在名单中找不到。程序先做这项检查，因此以非零状态退出，显示 `STOP UNKNOWN_BOOKING_OWNER Aelx Visit20`，不生成草案。
3. 把这一行改回 `d:Alex`，重跑。应重新看到 `Alex | Board-A1 | BUSY Visit20` 和 `REVIEW`。这一次证据齐全，只是没有人满足全部条件。

`complete true` 是来源方声明已导出全部记录。核对人员编号可以发现这里的拼写错误，但如果误填成名单内的另一个真实编号，仍需回到排班系统对账。接入多班次数据时，先按班次划分预约和名单。

</details>

### 只延长一张证书

先确认副本中的 Visit20 已恢复到 Alex 名下。只在 `my-dispatch.ttl` 的 `d:Board-B1` 记录里把 `15:30:00Z` 改为 `17:00:00Z`，保存。

~~~sh
python examples/fulfillment/dispatch.py --data my-dispatch.ttl --lang zh
python examples/fulfillment/dispatch.py --data my-dispatch.ttl --race --lang zh
~~~

第一条只有乙变为 `CANDIDATE`，得到 `DRAFT Blair | Shift7 v3`。若仍是三人都不行，核对副本路径和证书号。没有候选人或同时有多位时，本练习都转人工，尚未约定如何择优。

第二条在生成草案后模拟另一笔预约占用乙的时段。末尾应为 `STALE_DRAFT | v3 → v4` 和 `Blair | BUSY NewVisit`。**旧草案作废**。这是内存里的版本复核，文件保持不变。程序离线运行，演示 Agent 可用的判断和草案，不调用大模型，也不写真实排班。实际占用需要排班服务在同一事务内复核版本和空档再写入。

### 排班表缺了一页怎么办？

沿用已续证的副本，将 `d:complete true` 改为 `d:complete false`。重跑上面不带 `--race` 的命令，预期非零退出并显示 `STOP INCOMPLETE_ROSTER`。本例信任排班系统对完整性的声明。导出不完整时，没看到预约也无法确认空闲。恢复为 `true` 后，分别把 B1 的到期时刻改为 `16:00:00Z` 和 `15:59:59Z` 试算。前者可起草，后者转复核。

## English

Try the transfer exercise from [Chapter 22](../../docs/en/book/22-acceptance.md) on paper first. Ticket WO42, line 10, needs **one person** in zone A from 14:00 to 16:00 with a valid HV credential throughout. The service window and bookings use UTC on June 1, 2026. These are fictional business rules. Everyone listed is on duty.

| Staff ID | Zone | Credentials | Existing visit |
| --- | --- | --- | --- |
| Alex | A | A1 covers HV until December | 15:00–16:30 |
| Blair | A | B1 covers HV until 15:30. B2 covers LV until December | 13:00–14:00 |
| Casey | B | C1 covers HV until December | None |

**Sketch your design.** Draw who holds which credential and which skill it covers. Decide which node owns the expiry time. Give a reason for excluding each person. Predict which row changes if only B1 is renewed until 17:00. Can you add two people's spare hours the way you added pieces of stock?

<details>
<summary>Check your identities, evidence and calculations</summary>

| Source | Identity and path | Question |
| --- | --- | --- |
| Ticket system | Ticket and line form `WO42-10` | Which zone, skill and continuous window? |
| Staff and credential registry | Staff ID → issuer and certificate number `Board-B1` → `HV` | Does one certificate cover both the skill and the entire window? |
| Scheduler | Shift `Shift7`, revision 3, members and bookings such as `Visit20` | Is the export complete? Does a booking overlap? |

The property chain `( d:holds d:covers )` at the end of the [fixture](dispatch.ttl) gives the reasoner a shortcut, `Blair skillHint HV`. That edge loses the identity of the certificate. Follow the two original edges back to B1 to check its dates. Combining B1's skill with B2's expiry would wrongly qualify Blair. Try reconstructing the last line in a copy. Reversing the chain produces `STOP SKILL_CHAIN`.

The [program](dispatch.py) applies these rules in `evaluate`. The service window includes its start and excludes its end. A certificate must start by 14:00 and last until at least 16:00. A booking overlaps if it starts before 16:00 and ends after 14:00. Blair's previous visit ends exactly at 14:00, so it fits. This exercise assumes zero travel time and no handoffs.

</details>

### Run once and change one value

Follow the [setup instructions](../../README.md#try-the-lab) and run from the repository root. No earlier inventory work is required. The first command reads the sample. The second makes a copy in the root without overwriting existing work. For `FileExistsError`, choose a fresh name throughout.

~~~sh
python examples/fulfillment/dispatch.py --lang en
python -c "from pathlib import Path; open('my-dispatch.ttl', 'xb').write(Path('examples/fulfillment/dispatch.ttl').read_bytes())"
~~~

Expect Alex `BUSY Visit20`, Blair `SHORT_VALIDITY`, Casey `WRONG_ZONE`, then `REVIEW`. All three have evidence of HV training. Each fails a different condition.

### How could a busy technician look free when no booking was dropped?

Introduce one fault in the copy. This export contains only bookings for members of Shift7. Staff IDs in the bookings must match the roster. Find `d:Alex d:booked d:Visit20 .` and change `d:Alex` to `d:Aelx` **on that line only**. Keep `d:complete true`, the roster and the visit times unchanged.

If you start from each person on the roster, can you still find Alex's Visit20? Predict the result before running the check.

~~~sh
python examples/fulfillment/dispatch.py --data my-dispatch.ttl --lang en
~~~

<details>
<summary>Compare the output and check staff IDs in both directions</summary>

1. Start with Alex on the roster. The booking now belongs to a different identifier, Aelx. Alex appears free. Checking only from this direction would wrongly produce a draft for Alex.
2. Start with the booking. The owner of Visit20, Aelx, is missing from the roster. The program checks this first, exits with a nonzero status and prints `STOP UNKNOWN_BOOKING_OWNER Aelx Visit20`. It produces no draft.
3. Restore `d:Alex` on that line and rerun. Expect `Alex | Board-A1 | BUSY Visit20` and `REVIEW`. The evidence is complete this time and nobody meets every condition.

`complete true` is the source's claim that all records were exported. Checking membership catches this typo. A wrong ID that belongs to another roster member still requires reconciliation with the scheduler. For a multi-shift export, group bookings and rosters by shift first.

</details>

### Renew just one certificate

Make sure Visit20 belongs to Alex again. In `my-dispatch.ttl`, change just `15:30:00Z` to `17:00:00Z` on the `d:Board-B1` record and save.

~~~sh
python examples/fulfillment/dispatch.py --data my-dispatch.ttl --lang en
python examples/fulfillment/dispatch.py --data my-dispatch.ttl --race --lang en
~~~

Only Blair becomes a `CANDIDATE`. Look for `DRAFT Blair | Shift7 v3`. If no one qualifies, check the filename and certificate ID. With zero or multiple candidates this exercise requests review. There is no ranking policy.

The second command simulates another booking for Blair after the draft. Expect `STALE_DRAFT | v3 → v4` and `Blair | BUSY NewVisit`. **Discard the old draft.** The revision check runs in memory and leaves the file intact. This offline exercise demonstrates the decision and draft available to an agent. It uses no language model and writes no schedule. A real scheduler must recheck the revision and availability within the transaction that books the visit.

### What if part of the schedule is missing?

In the renewed copy, change `d:complete true` to `d:complete false`. Repeat the command without `--race`. Expect a nonzero exit with `STOP INCOMPLETE_ROSTER`. This exercise trusts the scheduler's completeness declaration. An absent booking in a partial export cannot establish availability. Restore `true` and try B1 expiries of `16:00:00Z` and `15:59:59Z`. The first allows a draft. The second requires review.

[OWL 2 RL · property chain rule prp-spo2](https://www.w3.org/TR/owl2-profiles/#Reasoning_in_OWL_2_RL_and_RDF_Graphs_using_Rules)
