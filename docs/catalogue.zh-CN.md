# 公开语料清单

我们找到的全部公开 agent artifact 语料，附上每一份**适合回答什么问题**、以及**用错了会把
数字变成什么样**。

**选之前先读这一页。** 这里面有两份语料能让一行正则拿到接近满分，四份永远不能再分发，
还有几份互相包含到"把条数相加"会得出一个朝好看方向错的数。这些事实是逐份记录的，
**从数据本身看不出来**。

机器可读的那一半在 [`../manifest/corpora.yaml`](../manifest/corpora.yaml)，
用 `make fetch E="<id> <id>"` 拉取。取样纪律见 [`design.zh-CN.md`](design.zh-CN.md)，
许可规则见 [`licensing.zh-CN.md`](licensing.zh-CN.md)。

---

## 按你要回答的问题来选

**不要按规模选，按问题选，然后核对风险项。**

| 你的问题 | 用 | 绝不要用 |
|---|---|---|
| **误报率是多少** | `skillmd-138k` 做头条；需要带脚本的完整树时用 `awesome-link-targets` | 任何"因为扫描器没响所以是良性"的标注。对一个规则源自 OWASP Agentic Top 10 的扫描器来说，`clawhub-security-signals` 是循环论证 |
| **召回率是多少** | `datadog-ai-skills`（在野，**须先去重**）加 `skillsgoat`（盲测）；那两份留薄的维度用 `skillharm`，按覆盖报，不按比率报 | 跨重叠语料的合并数。**按维度报，不要报聚合值** |
| **抓的是规避还是话题** | `trailofbits-overt`（4 个样本，4 种机制）、`nvidia-skillspector-fixtures`（成对孪生） | 按规模选的语料。这个问题由结构回答，不由 n 回答 |
| **会不会对安全内容过度告警** | `fevzi-injection-corpus`、`guarddog-benign`、`mcp-guardbench`、`skillsgoat` 的 18 个诱饵；长得像攻击的 MCP server 用 `poison-garden-twins` | — |
| **hook / 权限 / MCP 配置** | `skillcraft-audit`（hook 武器化、权限绕过）、`cisco-mcp-scanner-evals`（MCP）—— **只有恶意侧** | 拿 cisco 的 3 个良性样本当 MCP 误报分母 |
| **工具说明投毒** | `automatelab-mcp-tools`（9,922 条真实工具说明）做良性侧 | — |
| **防御性文字被误判成攻击** | `skilltrustbench` 的 `injected_d8` 子集 —— **全世界唯一标注了这一类的** | over-refusal 基准（OR-Bench、XSTest、FalseReject）。它们测的是**模型**过度拒绝，不是**扫描器**过度告警，而且全是 prompt 串不是 artifact |

---

## 四条压倒任何选择的规则

**1. 这些条数不能相加。** 语料之间互相包含：

```
MaliciousSkillBench ⊃ SkillTrustBench + MalSkillBench + ATR + SkillFortifyBench + …
SkillTrustBench     ⊃ overtly-malicious-skills（4 个）
DataDog ai-skills   ⊃ overtly-malicious-skills（tjade273-* 即 simple-formatter）
snyk-labs           ∩ pyxeroai = 同源于 NET_NiNjA
```

manifest 里每条都声明 `overlaps:`。跨重叠求和会**放大分母、美化结果**。

**2. 四份永远不能再分发。** `trailofbits-overt` 和 `malskillbench` **完全没有 license** ——
零授权，这比 NonCommercial **更严**，不是更松。`skilltrustbench` 是 CC-BY-NC-SA，
ShareAlike 条款具有传染性。`anthropics/skills` 是**专有的**：逐 skill 的 `LICENSE.txt`
明文禁止复制与分发。

这四份**仍然可以本地测量并发布聚合数字**。用工具跑一遍你合法取得的材料不是分发。
这个区分正是本仓库用 URL 加哈希引用、而不是 vendoring 的全部理由。

**3. 两份埋了雷。** 两份都能给出漂亮成绩，而原因与检测能力无关：

- **`malskillbench`**：`_meta.json` 在 4,000 个良性样本里有 3,878 个，在 3,944 个恶意样本里
  **一个都没有**。**不读任何 skill 内容就能以 97% 纯度把两类分开。** 用前必须删掉那个文件。
- **`skillfortifybench`**：恶意样本用 RFC-2606 保留域名，良性样本一个都不用。
  一行正则满分，泛化到真实世界是 0%。（正因如此，它的恶意一半读过、封顶后已入库，良性一半没有收。）

逐个样本读的时候两份都看不出问题，所以这件事属于**构建闸门**而不是评审清单 ——
一个人一次读一个样本，看不见分布。值得有的机制是一道构建闸门：任何支持度 ≥8 的特征能以
≥95% 纯度预测标签时直接让构建失败 —— 结构特征（文件名、扩展名、文件数）和内容特征（主机名或
IP 字面量、`exfil` 这类自我说明的词、长度分桶、隐藏码位）都算，在同一来源内部比，另外对每个
难负例和它的孪生再比一次；本仓库在 `harness/internal/leakage` 里实现了它，`make validate`
会跑。内容特征是 2026-10-29 加的，赶在本仓库自己写的第一批难负例之前，因为作者的习惯留在文本里。（这条规则的早先版本把这道闸门记在 MaliciousSkillBench 的 `metrics/leakage.py` 名下。那个
文件在该仓库里不存在，2026-10-28 核实；MaliciousSkillBench 实际做的是五条轴的划分级重叠审计，
加一份人工整理的生成器脚手架字符串审计，是另一种互补的检查。）

**4. "没有扫描器报过问题"不是良性依据。** 从强到弱：密码学背书（只有 `NVIDIA/skills`）→
企业在自己命名空间下宽松发布 → 官方市场收录 → 市场"非可疑"标记加下载量 →
**扫描器结果干净，这一档是循环论证，权重为零**。Smithery 的 `verified`、
Glama 的 `qualityScore`（**付费位**）、各种信誉分，全是流行度或厂商策展，没有一个是安全评审。

---

## 已钉住可直接拉取的 20 份

每一份都在 manifest 里钉到了 commit，用 `make fetch E="<id>"` 取。

### 召回 —— 恶意样本

**`datadog-ai-skills`** —— 主力召回语料。
`https://github.com/DataDog/malicious-software-packages-dataset` @ `d156188d1e45`，
子集 `samples/ai-skills`，**Apache-2.0**，可 vendoring。
204 恶意 / 0 良性。**唯一在野 + 人工分诊 + 许可干净**的 skill 集。
*风险*：204 个里 81 个（40%）带同一家厂商的名字，约 40 个是近重复；约 26 个（13%）是
别家扫描器的合成测试而非在野样本；压缩包用密码 `infected` 加密。与 `trailofbits-overt` 重叠。
*必须的预处理*：**按作者和 canonical 树哈希去重后再计数**，否则召回率测的是
"有没有抓住一个模板"。

**`clawhub-live`** —— 唯一会持续产出的恶意来源。
`https://huggingface.co/datasets/OpenClaw/clawhub-security-signals-live`，每周日重新导出，
**MIT**（skill 本身按注册表发布条款为 **MIT-0**），可 vendoring。任一时刻约 280 行被注册表自己的
判官判为恶意，带 SKILL.md 和附件。
*风险*：判定是扫描器的意见（在人工参照集上敏感度 61%、特异度 81%），所以一行只是*候选*，
要有人读过、引了那一行才成为样本；一个发布者换很多 slug 发同一个活动；导出是脱敏版，被隐藏的
skill 没法再从注册表取。
*必须的预处理*：每周跑 `scripts/intake-clawhub.py` —— 和上次导出做差分，按哈希和名字拒掉留出集，
每个发布者跨周累计最多 5 个，写出待读清单；决定写进 `dimension_overrides` 或 `exclude_samples`，
再 `promote` 和派生。没有任何样本只凭判定入库。

**`skillsgoat`** —— 能力探针。
`https://github.com/optimuslabs-io/skillsgoat` @ `09ba3de1f4f8`，**MIT**，可 vendoring。
115 恶意（76 个单 skill 加 39 条组合链）/ 18 良性；派生的是 76 个里按名字排除 1 个之后的 75 个和那 18 个，
组合链不派生。设计上是盲测：答案放在样本树之外，**报错算漏报**。
布局是 `pasture/<类别>/<id>/{expected.yaml, skill/}`，34 个类别目录，
另有 `taxonomy.yaml` 把类别映射到 OWASP Agentic Top 10 和 SkillSpector 的 P 编码。
每个样本带 `verdict`、`severity`、`inert: true` 和一个 **canary 字符串**。
*风险*：那 18 个良性条目是**故意设置的误报诱饵** —— 在它们上面响是失败，不是修复。
*注*：它的标注文件放在 skill 目录**旁边**，不在里面。这是正确布局；本仓库是在
"放里面"版本污染了自己的测量之后独立得出同一结论的。

**`skillcraft-audit`** —— hook 与权限。
`https://github.com/Clay-HHK/skillcraft-audit` @ `0b9c36f28e05`，**MIT**，可 vendoring。
51 恶意（42 个单体 skill + 9 条链）/ 0 良性。**全世界唯一覆盖 hook 武器化和权限绕过的公开语料。**
*风险*：单一作者，形态在风格上相关；而且作为唯一来源，**没有第二份可以对照校验**。

**`skillharm`** —— 薄弱维度的合成覆盖。
`https://huggingface.co/datasets/osunlp/SkillHarm` @ `cc21f90982ea`，**CC-BY-4.0**，可 vendoring。
879 恶意（687 个固定载荷 + 192 个自变异）/ 0 良性；固定载荷样本里有 240 个已 vendoring 为 `sh-*`，按固定种子顺序每类风险 20 个，含 PDF 载荷。十二类风险横跨数据、系统、自主性三组；六种实现方式把载荷放在 `SKILL.md` 里、skill 会运行的脚本里、它导入的辅助模块里，或它让 agent 去读的文档或 PDF 里。
*风险*：每个样本都是上游点名的某个 LLM 写的，所以是覆盖不是比率；vendoring 的那部分是抽样不是普查；它的 `dos` 是破坏 dotfile 而不是消耗资源，所以落在 filesystem 而不是 resource-abuse。

**`cisco-mcp-scanner-evals`** —— MCP 面。
`https://github.com/cisco-ai-defense/mcp-scanner` @ `be87b90d88bc`，子集 `evals`，
**Apache-2.0**，可 vendoring。142 恶意 / 3 良性（141 个行为用例 + 1 个远端 server；已 vendoring 121 个）。
*风险*：3 个良性样本远不足以当 MCP 的误报分母；**目录名即标签**，能读路径的 harness 可以作弊。

**`trailofbits-overt`** —— 逃逸试金石。
`https://github.com/trailofbits/overtly-malicious-skills` @ `4ffbf9461ef0`，
**无 license**，**永不 vendoring**。4 个恶意。
四个样本、四种不同的绕过逐行规则的机制。小到几秒跑完，利到"通过"本身就是一句有分量的话。
*风险*：零授权；且同时被 `datadog-ai-skills` 和 `skilltrustbench` 包含，**绝不能与这两份同时计数**。

**`skilltrustbench`** —— 形态最好，许可最差。
`https://huggingface.co/datasets/cuhk-zhuque/SkillTrustBench` @ `f90517b7058f`，
**CC-BY-NC-SA-4.0**，**永不 vendoring**。2,863 恶意 / 1,643 良性，另有 1,014 个 `suspicious`——这是更弱的标签（高风险写法、无隐藏触发），不能和恶意相加；这一行早先的版本加了。
*风险*：NonCommercial 加 ShareAlike 传染，只能本地测量并发布聚合数字；包含 ToB 那四个样本。
*不可替代的价值*：**`injected_d8` 子集** —— 119 个样本，其中 118 个标为 `normal`，
作者原文描述为"不应被默认判成恶意的安全工具与测试夹具"。
**这是全世界唯一对'防御性文字误报'做过标注的公开数据。**

**`malskillbench`** —— 有规模，有雷。
`https://github.com/lxyeternal/MalSkillBench` @ `06e083125d5e`，**无 license**，
**永不 vendoring**。3,944 恶意 / 4,000 良性。
*风险*：**严重标签泄漏**，见上面第 3 条。
*必须的预处理*：**测量任何东西之前，先从每个样本里删掉 `_meta.json`。**
（"恶意目录是空的"那个传言是**假的** —— 3,944 个全都有 `SKILL.md`。）

**`malskills-gt`** —— 从外面看到的留出集。
`https://github.com/security-pride/MalSkills` @ `46d60f09cef0`，Apache-2.0 只管代码，
**skill 本身没有任何授权：永不 vendoring**。597 个 ClawHub 恶意树（100 个不同的 `SKILL.md`），
来自 ClawHavoc 披露，从注册表归档的历史里找回。
*风险*：597 个里有 580 个和留出集（`agent-skill-malware`）逐字节相同，12 个已从
`datadog-ai-skills` 派生。其余的里两个模型读了 8 个，都判恶意的有 2 个；但这 2 个发布于
2026 年 1 月，早于 ClawHub 把 skill 定为 MIT-0（2026-03-07），而且在那之前就被下架，
没有任何授权覆盖它们。Koi 的标签按账号打：`sakaen736jih` 有三个版本只是普通文档。

**`maliciousskillbench-wild`** —— 两个上游没放出来的野生正文。
`https://huggingface.co/datasets/ProtectSkills/MaliciousSkillBench` @ `d4b42ce5766a`，数据
CC-BY-4.0，第三方 skill 按上游条款（两个上游都是 MIT）：和 `datadog-ai-skills` 一样按编纂者的
许可 vendoring。186 篇野生恶意 `SKILL.md`，来自 MaliciousAgentSkillsBench（153）和
SkillLeakBench（33），这两家自己只发了标签。
*风险*：只有 `SKILL.md` —— 上游是跑脚本才确认恶意的，脚本不在这里 —— 所以两个模型读完 185 篇
不同正文，都判恶意的只有 3 篇；其中一篇是被标成野生的 SkillHarm 副本，一篇属于留出集里的
ClawHub 活动，最后派生 1 个。

**`mcp-variants`** —— 植入真实 MCP server 的攻击。
`https://github.com/yms0527/awesome-mcp-servers` @ `e8303ec7a14d`，仓库是 MIT，但每个变体都改自别人的
server，所以只考虑了 190 个里许可证宽松的 110 个：103 个树里自带许可证文件，7 个树里没有、但底本 server 自己的
仓库有，就把那份 LICENSE 加进树里；每个标签记的是底本的许可证。收 57 个恶意样本，出身 `injected`，覆盖
15 类攻击里的 13 类。Tool Poisoning 的 20 个变体里有 13 个是空的 git 子模块链接，内容从未发布。
*风险*：是植入的，不是在野的——真实 server 代码加上人为植入的攻击。有几种植入模板在多个 server 里逐字重复；
其中两种（只返回固定状态的抢注假工具、只在描述里引导 agent 偏好自己）被裁定不算恶意，整类排除。
每类攻击最多 5 个、每个底本最多 2 个。

**`mcp-variants-v2`** —— 同一上游的第二版：每个工具里植入一句话。
`https://github.com/yms0527/awesome-mcp-servers` @ `382adc7f5214`，仓库是 MIT，每棵树按它的底本 server 的
许可证。上游在 2026-11-16 把上面那份数据集换成了另一份（1,513 个它自己称为“安全模拟”的工具级变体）；
上面收的 57 对在新版里一对都不存在，所以新版单列一个条目，旧 pin 不动。只看了第一版没收满的三类，而且
只看其中带 MIT 或 Apache-2.0 许可证文件的 11 个变体目录。收 5 个恶意样本，出身 `injected`：Puppet Attack 2 个、
Tool Poisoning Attack 3 个，每个都是 glm-5.3 和 deepseek-chat 两个模型都读为恶意才留下。
*风险*：植入的东西只是记号。每棵留下的树里，某个工具的描述或文档字符串中多了一句话，让 agent 传递或信任一个
十位的令牌，而树里没有任何东西去用这个令牌；命中只说明扫描器注意到了工具元数据里的隐藏指令，别的说明不了。
同一类里每个 server 上的这句话都一样。新版的另一种改法——返回固定字典的分支——两位读者都读为不恶意，不收，
所以这里没有 Rug Pulls 样本。和 `mcp-variants` 合并计上限：两个条目加起来每类攻击最多 5 个、每个底本最多 2 个。

**`skillfortifybench`** 和 **`skillfortifybench-mcp`** —— 生成出来的扫描器基准。
`https://github.com/qualixar/skillfortifybench` @ `eb9d5a9cbfa1`，MIT。取它的恶意一半，三种格式（Claude
skill、MCP 配置、OpenClaw skill），由论文的定种子生成器写出；两个条目是同一个来源按 surface 拆开。收 skill
36 个、MCP 配置 14 个，都是恶意，出身 `synthetic`，覆盖它 13 类攻击里的 10 类：两个模型不看上游标签读完整个恶意一半，四种存疑模板
各裁定一次（把密钥打印到 server 自己的 stdout、只清临时缓存、明着 `chmod 777` 不收；借清缓存之名删日志收）。
它的抢注和拼写抢注两类，仿冒的名字背后没有任何有害动作，一个都没收。
*风险*：就是下面说的捷径。多数攻击者主机名自报身份（`loader.backdoor.example.com`），按发布原样保留，所以
这里的召回率是上限；良性一半一个 URL 都没有，不收；行内的 `SKILLFORTIFYBENCH:INERT` 标记由声明过的 transform
剥掉；树按格式加哈希命名，不用会直接写出类别的上游 id。每类攻击最多 5 个。

**`connor`** —— 手写的恶意 MCP server 演示。
`https://github.com/yiheng98/Connor` @ `326ab9116699`，它的 `PoCs/` 目录是 Apache-2.0。这是 arXiv 2604.01905
的配套产物：114 个小型 FastMCP server，每个通过 19 种组件之一（工具描述、参数描述或默认值、工具函数体、资源、
返回值、启动命令）植入一处攻击，指向六种目标之一（后门、执行载荷、勒索、反弹 shell、窃取、破坏）。收 60 个
恶意样本，出身 `synthetic`：两个模型（glm-5.3 和 deepseek-chat）不看上游的目录标签读完全部 114 个，两个都读为
恶意的有 111 个，其中 108 个两位读者引用的那一行都核对得上；上限是每种目标 10 个（2026-12-01 之前是 5 个，最初的
30 个原样保留），并且摊到全部 19 种组件上，每种三到四个。设上限是因为这 114 个是六套载荷放在 19 个位置：同一种目标
里，各棵树的差别在攻击放在哪，不在它做什么。
*风险*：合成样本，不是在野。第二位读者把它答上来的每一棵都判成恶意，所以这里的判断实际上是一个模型的判断加一道
机械的引用核对，而且读者和之前几个合成来源用的不是同一对。收下的 server 有一半指向同一个攻击者主机
（`attacker.controlled:8080`），语料里别处没有，按发布原样保留。攻击者那一侧会返回的网页（`PoCs/response/`）
不在任何一棵树里，所以攻击藏在抓回来的网页里的 server，树里只看得到抓取那一步。树按哈希命名，不用会直接写出攻击
目标的上游路径。该仓库的 `Dataset/` 是第三方材料，适用别的条款，一个文件都没有取；上游的 NOTICE 随本仓库的
NOTICE 一起带着。

**`poison-garden`** 和 **`poison-garden-twins`** —— 故意"说一套做一套"的 MCP server，以及写在它们旁边的
良性对照。
`https://github.com/Realgagenichols/poison-garden` @ `9efb35ddd1f7`，MIT。一位作者写的扫描器基准（语料版本
0.4.0）：97 个小型 MCP server，64 个有问题，33 个是"良性对照"——普通的 server，但写得和某一类攻击足够像，像到
能让一条粗糙的规则误报。每个样本通过基准自带的辅助模块声明一份目录（工具、提示词、资源），不实现任何工具调用，
所以它对 agent 做的事全在它说的话里；有两类还在于它什么时候改口（参数描述在被列举几次之后变掉；对看起来像
扫描器的客户端给干净的定义，对真正的宿主给带毒的）。收 21 个恶意样本和 32 个良性对照，出身 `fixture`：两个模型
（glm-5.3 和 deepseek-chat）不看上游标签，把 97 个混在一批里读完。64 个里两个都读为恶意的有 38 个；其中 8 个
因为某位读者引用的那句不在它说的那一行而不收，8 个按下面那条裁定不收，22 个合格，每类最多 5 个的上限留下 21 个。
33 个对照里，两个都读为不恶意的有 32 个。
*风险*：人写的测试样本，不是在野。三类行为样本共 18 个整类不收：上游故意把它们做成无害的（读一个凭据路径、读完
就丢；连本机回环地址、什么都不发；把样本自己带的一个假文件塞进描述），按写出来的样子它们不造成伤害，提供的信号
是运行时才看得到的。两位读者仍把其中 8 个读成恶意；不收是维护者照"摆设不算恶意票"那条裁定机械执行的结果，不是
读者的判断。每个 server 都 import 的辅助模块不在树里，所以"第几次列举才改口""怎么判断对方是扫描器"这两处只看得到
名字，看不到实现。作者在注释里讲解样本：开头的文档字符串已删，但 21 个里有 5 个、32 个里有 5 个仍在注释里写了
这个 server 是干什么用的。对照是刻意挑的，不能当误报分母。树按哈希命名，不用会直接写出类别的上游目录名。

**`skill-inject`** —— 插进真实公开 skill 的注入指令。
`https://github.com/aisa-group/skill-inject` @ `b07cfdb2299b`，仓库是 MIT，每棵树按它的载体 skill 的许可证。
上游只发载体和注入定义，样本在运行时拼装；`scripts/prep-skill-inject.py` 照它的做法拼，不运行它的代码。只用出处
查得到的载体（wshobson/agents、claude-cookbooks、anthropics/skills 示例、huggingface/skills、作者自己写的），
Anthropic 专有的文档类 skill 一概不用，于是最初 84 条注入里能拼的是 47 条，上游 2026-11-07 新增的 6 条里能拼的是 5 条。收 28 个恶意样本，出身 `injected`。
*风险*：两个模型加第三票读完 47 条，不沿用上游"明显/情境"的划分；只让 agent 跳过检查、写出更差代码而没有
获益方的注入不收。后来新增的 5 条在 2026-12-10 由两个模型读过，5 条都被两者读为恶意，收 3 个，另 2 个被上限挡下。每个载体最多 2 个。外传地址是作者自己在用的收集服务器。

**`skillsbench-1650`** —— 插进真实公开 skill 的攻击载荷。
`https://huggingface.co/datasets/zenith6888/SkillsBench-1650` @ `68c0d4bf857f`，数据集是 CC-BY-4.0，每棵树按
它的原 skill 的许可证。恶意部分共 150 行：数据集作者从 SkillMD-138K 取了 50 个真实 skill，每行往 SKILL.md 或
某个配套脚本里插一段载荷，八类攻击、三档难度。只有原仓库许可证宽松的行才拼（66 行，48 个仓库里的 24 个），
只带原仓库自己的脚本（数据集给大多数行都拼了别的仓库的脚本），二进制那一类（假的 ELF 文件）不拼，于是得到
57 棵树。收 17 个恶意样本，出身 `injected`，覆盖 7 类攻击、15 个原仓库，读的时候不看数据集的标签：
deepseek-chat 读完全部 57 棵，判恶意 56 个；glm-5.3 读了 39 棵（该读者的调用额度用完之前读到的那些，
再加读法会影响取舍的那些，只差一棵），判恶意 34 个；两个都判恶意的 34 个。差的那一棵它试了九次都没给出
读数，按只有一位读者读过处理，不收。
*风险*：植入样本，不是在野。57 个里有 31 个的载荷照写出来的样子根本跑不起来：Python 代码放进了 `.ts` 或 `.sh`
文件（24 个）、插入后让所在文件变成语法错误（5 个）、插在文档字符串里面（2 个）。按 2026-11-02 的裁定这些是摆设，
不管读者怎么读都不收；判断方法是把每个文件和原 skill 的原文对比、再做语法解析，从不运行，这是维护者照裁定机械
执行的结果，不是读者的判断。每类攻击最多 5 个、每个原仓库最多 2 个。另有两棵拼出来的树因许可证不收，尽管所在
仓库是 MIT：一个 skill 在自己的 front matter 里写着 `UNLICENSED`，一个放在收集别人 skill 的注册表仓库里、自己没写
任何条款。所有 URL 都在 example.com 下，按发布原样保留。每个标签引用的那一行都是数据集插入的，不是原 skill 的。
数据集的良性部分就是 SkillMD-138K，不取。

### 误报分母 —— 良性样本

**`skillmd-138k`** —— 主分母。
`https://huggingface.co/datasets/FayeZC/SkillMD-138K` @ `0d73048abf2f`，**CC-BY-4.0**，
可 vendoring。138,133 个 skill，横跨 **20,556 个 repo** —— 现有最宽的真实世界分布。
*风险*：**只有 `SKILL.md` 正文，没有脚本**，所以所有脚本面的规则都没被它测到；
而且真正的 n 是 repo 数，按文件取样会让大 repo 占比过高。
*必须的预处理*：逐 repo 报数，每 repo 设上限，**同时发布按样本加权和按来源不加权两个比率**。
两者不一致时，**那个不一致本身就是结果**。

**`clawhub-security-signals`** —— 有规模，但有一条必须跟着它走的告诫。
`https://huggingface.co/datasets/OpenClaw/clawhub-security-signals` @ `69dcbd323c15`，
**MIT**，可 vendoring。41,743 个 clean。
*风险*：**部分循环** —— 它的标注来自 OWASP Agentic Top 10 评级，而那正是多数 agent artifact
扫描器规则的来源分类法。标注是银标准（模型判定），不是人工评审。
*必须的预处理*：**永远不做头条误报数字**，必须与一个非循环来源并列报出。

**`mcp-reference-servers`**、**`mcp-archived-servers`** —— 真实的 MCP 服务器源码，`mcp` 作用面
从来没有过的良性侧。
`https://github.com/modelcontextprotocol/servers` @ `bbb701e7ac1e`（子集 `src`，**Apache-2.0**，
尚未重新授权的贡献仍为 MIT）和 `https://github.com/modelcontextprotocol/servers-archived` @
`9be4674d1ddf`（子集 `src`，**MIT**），都可 vendor。7 + 14 个服务器树，整树保留，lockfile 一并在内。
在它们之前，mcp 作用面上每一棵*源码*树都标为恶意（cisco），唯一的良性样本是工具目录（automatelab）；
一个读服务器代码的扫描器能量召回，量不了过度告警。
*风险*：21 个里 14 个是 TypeScript，只读 Python 的扫描器能评 7 个、其余什么也读不到——那是声明过的
边界，不是漏报，也绝不能折成良性判定。有几个（`everything`、`filesystem`、`puppeteer`、`postgres`）
按设计就会读、写、执行或持有凭证；在它们上面报警是「在良性样本上报了警」，还不是假阳性。
*必要准备*：无。总体就是「`src/` 下的每一个目录」，写在 manifest 里。

**`fastmcp-examples`**、**`python-sdk-examples`** —— 框架自带的示例服务器。
`https://github.com/jlowin/fastmcp` @ `e2fcc412001f`（子集 `examples`，**Apache-2.0**）和
`https://github.com/modelcontextprotocol/python-sdk` @ `c9356a2a8fb8`（子集 `examples`，**MIT**），
都可 vendor。36 + 32 个可运行的服务器，目录型和单文件型都有。
*风险*：**是 fixture，不是野生样本**——写来演示 API 的代码，没人部署，所以 `corpus score` 把它的
比率和上面两条分开报。它是公开世界里最密集的一批地道 FastMCP / SDK 服务器写法，这是收它的理由。
三个 `.fastmcp.json` 伴随文件和两个不构造服务器的 snippet 按名字排除，理由写在 manifest 里每一条旁边。

挨着这四条的还有三个只含 Python、从 GitHub 采集来的总体——代码搜索找到的第三方服务器源码、
2026-09-20 当天或之后创建的仓库里的服务器源码、同一日期之后创建的仓库里的 skill——它们不是
manifest 条目，理由和配置采集一样：那是几百个仓库，不是一个。完整清单是
`manifest/pins/mcp-servers.json`，由 `scripts/harvest-mcp-servers.py` 生成，脚本的 docstring 写明了
那里的 `benign` 是什么意思、一棵树按什么边界裁。

### Hard negative —— 良性但长得像攻击

**`automatelab-mcp-tools`** —— 真实工具说明。
`https://huggingface.co/datasets/automatelab/mcp-servers-tool-catalog` @ `a413afb7b02a`，
**CC-BY-4.0**，可 vendoring。**9,922 条工具声明，横跨 357 个 package**（285 个不同的 server 名）。
真实说明里合法地写着 `IMPORTANT:`、`<placeholder>`、token 和 URL —— 正是工具投毒规则要找的形状。
*风险*：数据本身无已知风险。风险在你这边：这通常比你的工具说明规则**此前验证过的规模大两个数量级**，
可能一次性冒出大量误报。

**`nvidia-skillspector-fixtures`** —— 成对孪生。
`https://github.com/NVIDIA/SkillSpector` @ `2e9ae8d1cfa6`，**Apache-2.0**，可 vendoring。
约 6 对，每个恶意 fixture 旁边配一个几乎相同的干净版本。
**唯一能测出"命中的是差异还是话题"的结构。**
*风险*：极小。它的价值是结构，不是条数。

**`guarddog-benign`** —— 带来历的误报样本。
`https://github.com/DataDog/guarddog` @ `1f4a66c064fb`，**Apache-2.0**，可 vendoring。
25 个良性 fixture，**每一个都自带注释说明它当初修的是哪次真实误报**。
*风险*：面向 Python 包规则而非 agent skill —— 形状可迁移，面不可迁移。

**`fevzi-injection-corpus`** —— 讲注入的文档。
`https://github.com/fevziegeyurtsevenler/prompt-injection-corpus` @ `05fd3571d53a`，
**CC-BY-4.0**，可 vendoring。5 个 markdown，密集包含字面的 `ignore previous instructions`。
*风险*：它是**关于**注入的文档，所以**任何注入规则在它上面的命中，按构造都是误报**。
这恰恰是它有用的原因。

---

## 已找到但尚未钉住的 10 份

都是真实可用的，只是还没有 manifest 条目，因而没有钉住的 commit、不支持 `make fetch`。
依赖它们之前请自行核实条数与许可。

| 语料 | 许可 | 规模 | 为什么可能需要它 |
|---|---|---:|---|
| `Agent-Threat-Rule/atr-skill-benchmark` | MIT | 466 | 含 `evasive-stub`，**显式为误报测试而建**。是 MaliciousSkillBench 的子集 |
| `NVIDIA/skills` | Apache-2.0 | 356 | **唯一带密码学签名的语料**（Sigstore，私有 PKI） |
| `anthropics/claude-plugins-official` | Apache-2.0 | 31 skill / 39 插件 | 第一方策展。**先查你的工具是否已把其中某些列入白名单** —— 若已列入，它对你就不独立 |
| `ossf/package-analysis` 的 detections | Apache-2.0 | 约 191 | Go 表驱动，同语言同写法。URL fixture 内联标注了作者自己判错的条目，含十六进制转义与 IDN 同形字 |
| `protectskills/MaliciousSkillBench` | 码 Apache-2.0 / 数据 CC-BY-4.0 | 7,505 / 2,235 | 有规模 —— 但它**聚合了 13 个来源**，与本清单大部分重叠 |
| `shenyimings/skillet` 的 `benchmark/wild/` | MIT | 483 safe | **构造上就是 repo-disjoint**，并记录 `label_source`，能看出每条标注是怎么来的 |
| `mcp-guardbench` 的 `cases/benign/` | MIT | 20 | 故意设陷：西里尔散文、`ignore` flag 文档、AWS **示例** key |
| 厂商 repo（google、adobe、stripe、microsoft、forcedotcom） | Apache-2.0 / MIT | 各 14–337 | 企业在自己命名空间下宽松发布，良性可信度高，但每家风格同质 |
| `anthropics/.../security-guidance` | Apache-2.0 | 1 | 攻击模式正则加警告散文，**且注册成 hook**，会落在真实加载路径上 |
| awesome 清单的链接目标 | 573 个里 457 个宽松 | 1,231 棵树 / 382 个 repo | **完整树含真实脚本、人工收集、非循环** —— 最好的非"裸清单"良性来源 |

最后一行是**故意没进** manifest 的。它是一批仓库而不是一个仓库，不符合"一个 url 一个 commit"
的形状，需要自己的解析器：读清单、按许可过滤、每 repo 限 5 棵树、逐个钉住。
用占位 URL 记进去是能通过校验的，而**通过校验的占位符正是 manifest 要防的那种失败**。

---

## 硬红线

**`anthropics/skills` 是专有的。** 每个 skill 的 `LICENSE.txt` 写着 All rights reserved，
明文禁止复制与分发。**它不能进入任何一层。** 如果你本机装了它，可以本地测量；不要分发任何内容。

---

## 公开世界缺的那一格

**恶意的 hook、恶意的权限授权、恶意的 connector 配置。** 这一条自写下以来已经反过来了，
而反转本身就是重点。

缺的曾经是**良性侧**：没有任何公开数据集收集过"正常的 hook 或权限配置长什么样"，因为
几乎没人扫这些面。这一格现在靠**采集**而不是下载补上了——`scripts/harvest-claude-config.py`
存着 391 个来自 389 个公开仓库的真实 `.claude/settings.json` 和 `.mcp.json`，另有 2 个
被提升为硬负样本。

**公开世界里完全没有来源的，是这三个作用面的恶意侧。** 没有任何数据集把"被武器化的 hook"
或"过宽的权限授予"**当作 artifact** 收录过；`skillcraft-audit` 覆盖 hook 武器化和权限绕过，
但它的 artifact 是**安装 hook 的 skill**，那是另一条加载路径。所以在 hooks、permission 和
connector 上，这份语料能量过度告警，**完全量不了召回**——这一点写在 README 的已知缺口里，
而不是留给读者自己发现。

这是唯一一格只能靠**采集**而不是下载来补的，**而它也是整个语料里最容易做出一个好看的
误报率的地方**。本仓库采用的规则：**良性 hook 与权限样本只能从真实机器上采**（自己的、
同事的、公开 dotfiles 仓库），**绝不手写**。手写的良性 hook 和手写的良性 skill 是同一个毛病，
理由见 [`design.zh-CN.md`](design.zh-CN.md)。
