# 项目背景（每次新会话都先读这个）

这个 repo 把用户的两块长期积累蒸馏成一个私人知识网页：2016–2026 的日记「个人思维操作系统 ·
Mind OS」，和 40 本书读书笔记「读书宇宙 · Book OS」。**两者渲染在同一个页面、发布为同一个
私密 Artifact**（顶部标题栏"🧠 个人思维操作系统 · 📚 读书宇宙"并排，下面是两组 Tab：
思维库/原话集/时间线记录 属于日记，书籍总结/普世概念/读书思维库/书籍索引 属于读书）。

**"时间线记录"（原"生活记录"，2026-07-26 改造）**：不再只是琐碎生活流水账，而是从
`meta.timelineStart`（`2017-09-25`，用户指定的纪念日，之前的日记不纳入）开始，把
`lifeRecords[]`、`healthLog[]` 和全部 principle 的 `quotes[]`/`cases[]` 按日期合并成一条
统一时间线——生活记录/健康追踪/四象限各一个颜色（健康追踪用专属的 `--health-accent`，
不再单独置顶一个"全家健康追踪"区块，而是混排进时间线、靠颜色和顶部图例区分），链接到
思维库的条目按所属象限上色（复用 `--quad-*` 变量）+ 一个跳转 chip。顶部有个可点击的颜色
图例条，点一个分类就筛选时间线只看这一类（比如只看生活记录回顾流水账），再点一次恢复全部。
这是运行时合并（`src/template.html` 的 `collectTimelineItems()`），不是新数据结构，改思维库/
生活记录/健康记录任一处，时间线自动跟着变。2017-09-25 到 2021 年直接用现有数据，2022 年
起要更详细（回头逐年重新翻读原始日记 PDF 做真正的逐日覆盖，是持续进行的内容工作，不是
一次性做完）。**健康类内容默认进 `healthLog[]`，不进思维库**——`MAS-C-20`（身体维护协议）
这类健康相关的思维库条目只留少数有代表性的案例，避免被大量同质化的"生病—反思—教训"流水账
稀释，完整细节在时间线的"健康追踪"分类里看。完整规则见 `UPDATE.md` 的"「时间线记录」Tab"
一节。

## 2026-12-29 日记本 Tab（`data-tab="diary"`，和下文冲突时以这节为准）

左侧年份折叠 + 日期，右侧 2013–2026 全部日记原文连续滚动（OneNote 式），和日记思维库双向跳转。
- 2013–2014 年（97 篇）只有 markdown（Drive「日记」文件夹的 2013merged.md / 2014merged.md，放 `raw/2013.md`、`raw/2014.md`），由 `md_early.py` 转换，
  只进日记本，**不进思维库/时间线**（用户 2026-12-29 要求）。手机看完整原文也用私密网页，不给 App 版加密码、仓库不改私有（同日决定）。
- **完整原文只在私密 Artifact**：`data/private/diary.json` + `data/private/diary-img/`（gitignore，备份在
  `/mnt/project-files/mindos-rework/private/diary/`，`raw/` 里是 11 份年度 PDF 和新日记文档的 HTML）。新会话先从备份拷回 `data/private/`。
  公开版（index.html / site/）的日记本 Tab 只有说明和去私密网页的链接，案例展开后的按钮是 `Artifact 链接#d-日期`。原文不脱敏（用户要完整版）。
- **发布私密 Artifact 改为多文件**：`build.py` 生成 `private-site/`，用 `publish_files` 发布 `index.html` + `diary.json` + `diary-img/*`
  （没变的文件可以不传，默认保留）。只传 index.html 也行，但 diary.json 改了必须一起传。
- 提取脚本 `src/importers/diary/`（在工作目录里跑，原件放 `raw/`，图片先用 `pdfimages -png raw/Y.pdf img/Y/i` 导出）：
  `dump.py Y`（PDF → pkl，2 Tr 渲染模式 = 模拟加粗）→ `gen.py`（段落/加粗/颜色/高亮/下划线/列表/标签/表格/图片 → HTML；会自查字数，
  打印里出现 `LEN` 就是漏字）→ `final.py <仓库路径>`（写 diary.json、diary-img，并生成 `data/case-diary.json`）。
- `data/case-diary.json`：案例键 `id|date|text` → `[日记编号, 段落序号]`，只有编号，提交进仓库；build 时写进 `cases[].nb`。
  **改了案例的文字或日期要重跑 final.py**，否则那条的跳转按钮会消失。
- 新日记流程多一步：重新导出「002025年日记part2 &2026」为 HTML 覆盖 `raw/2026.html`，重跑 gen.py、final.py，发布时带上 diary.json。
- 日期规则：以标题里的日期为准，年份默认用 PDF 的年份；标题没日期用 OneNote 创建日期；都没有就放在当年末尾标"无日期"。
- 案例按日期显示的排序在渲染时做，**不要重排 `cases[]` 数组**（本机编辑的 key 用的是数组下标）。

## 2026-12-22 第三轮：日记思维库推倒重做（最先读，和下文冲突时以这节为准）

用户觉得旧思维库是"原文档 + 网页补充"拼起来的两套系统、概念硬塞在一张卡里，要求忽略「00日记思维库2026」，
从 2017 年之后的日记原文全量重读、重新梳理。已完成：
- `data/mind-os.json` 的 `principles[]` 是新版 91 条（12 个子类，ID 仍是 `MAS-A-10` 这种）。旧 128 条整体存档在
  `data/mind-os-v1-archive.json`（不渲染）。**principle 不再有 `doc` / `recency` / `cluster` / `mergedIds`**；
  `import_siweiku.py` 已作废，不要再跑。
- 每条字段：`keyword`（几个字标题）/`title`（一行副标题）/`core`（一段话解释，用我的口吻）/`action[]`（可无）/
  `cases[{date,text}]`（我的案例与笔记，按日期）/`quotes[{date,text}]`（原话，逐字取自日记原文，已脚本核对过）/
  `firstDate`·`lastDate`·`mentions`（= cases+quotes 的不同日期数）/`libRefs[LIB-id]`（读书思维库里讲同一件事的条目）/
  `bookRefs[UC-id]`（由 libRefs 推出：概念的 members 包含该 LIB 条目）。
- 规则（用户原话定的）：一卡一观点，两个概念就拆两张卡（如"拉伸区"和"后台消化"分开），讲同一件事的合并（如微习惯
  与不好高骛远）；没有的结构不硬凑；卡片头标"💡 首次提出 日期"；默认每个子类按 `mentions` 降序，顶部"⇅"切换成按
  `lastDate`；主视图只有标题/副标题/解释，点开平铺行动指南 → 案例与笔记 → 原话集 → 读书链接，不要更多子层级。
- 双向链接：日记卡片 `libRefs` → 读书思维库；读书思维库卡片渲染时反查 `libRefs`（`principlesCitingLib()`）显示
  「📔 日记思维库」chip，**只改 `libRefs` 一处**。`book-os.json` 的 `concepts[].mindOsRefs` 也由 libRefs 推出，
  改了 libRefs 要同步重算。Tab 名改为「日记思维库」。
- 读书侧补齐（2026-12-22 同日）：原先 11 本 notes-only + 小岛经济学的原始笔记已逐本读完，拆成 72 条读书思维库条目
  （`LIB-*` 各子类续号），这些书 `status` 改为 `distilled`。活出生命的意义/谈话的力量/最好的告别/众病之王 4 本
  Drive 里只有几行书籍总结，已由各自 1 条完整覆盖，保持 `in-progress`。日记↔读书链接逐条复核：删掉 8 条讲不清机制的
  弱链接，89/91 条日记卡片有链接；DEO-D-50、LEG-B-40 暂无对应书中观点，不硬连。
- 重点格式：principle 可带 `emph[{f:core|action|cases, t, s:red|bold|redbold}]`，只沿用旧版（v1 存档 doc 里）标红/加粗、且在新文字里逐字出现的关键词，
  渲染时由 `emphFieldHTML()` 套样式，文字本身不改；原话集不加格式。宁少勿滥，目前 16 张卡 23 处。
- 案例原文（2026-12-27，用户选"只放私密网页"）：点「我的案例与笔记」任一句展开当天日记原文、再点收起，原话集不再单列。
  原文存在 `data/private/case-context.json`（gitignore，备份在 /mnt/project-files/mindos-rework/private/），键 = `id|date|text`，
  **不进仓库、不进 Pages**。`build.py` 有这个文件时额外生成 `index.private.html`（meta.privateContext=true），**Artifact 发布用它**；
  公开的 index.html / site/ 不带原文：点案例展开同一天的原话（quotes[]，每条原话都有同日期案例），没原话的案例不可点，也不再单列原话集。612/618 条找到原文；原文里同事名已换 [上级]/[同事]，涉及长辈的句子已去掉。
  排序"⇅"第二项 = 按 `lastDate`，标签"按最近感悟"。
- 新日记融入：同一观点 → 往该条 `cases`/`quotes` 追加并更新 `lastDate`/`mentions`；新观点 → 新卡片（子类最大号 +10）。
  不再写进 `doc.sections`。原话照抄，同事真名换成 [上级]/[同事]。

## 2026-12-19 第二轮：一站式管理 + 新日记更新流程（先读）

**网页是主版本，Drive 原始资料是底稿，两边都要保住。** 用户以后在网页上维护思维库，但随时可能要导出
日记/笔记/思维库，所以原始资料不能丢、导入脚本要能重跑。

- **思维库 = 「00日记思维库2026」全文**（Drive `1EysVAz3eYR52jkqShY2uPz-DH80T0C6GCHd7CF1MGbI`）。
  `src/importers/import_siweiku.py` 把文档 HTML 导出解析成每条 principle 的 `doc` 字段
  （`sections[]`：原始深度解析 / 行动指南 / ⏳ 历史回溯 / 其它；带加粗、颜色、下划线、高亮，`items[].date`
  是历史回溯的日期）。被合并的条目写进合并目标的 `docMerged`。
  **2026-12-19 第四轮（用户要求去重）**：网页版和原文已合成一份——每条卡片只有一个解析、一个行动指南、
  一个按日期排序的 ⏳ 历史回溯（文档历史 + 网页 cases/root 案例合并，旧年案例半透明）。原 15 条
  `corePrimary:"web"` 的 web 改写已逐条融进 `doc` 并删掉该字段（重点仍用红字/加粗标注）；文档里
  `!!重点!!` 已转红字加粗。**以后改思维库内容直接改 `doc.sections`，不要再加平行的网页版**；
  ⚠️ 重跑 `import_siweiku.py` 会覆盖这些合并，重跑前先备份/比对。网页卡片：网格紧凑排列，卡片头显示
  关键词 + 标题 + 解析前几行 + "行动指南 · ⏳N 个案例"，点一下原地展开（解析 → 行动指南 → 历史回溯）。`quotes[]` 原样按日期插进历史回溯，带「💬 我的原话」标签和紫色引用样式，文字不加工；原话整句已出现在某条回溯正文里的只打「含我的原话」标签不重复。
  `matchCasesToDoc()` 去掉和文档历史回溯重复的网页案例。
- **读书笔记 Tab**（`data-tab="notes"`，真源 `data/book-notes.json`）：`src/importers/import_book_notes.py`
  从 5 个读书笔记文档（P1/P2/K1/K2/K3，按 h1「##书名：」切书，顺序 = `books[]` b-001…b-040）、
  Drive mindcharts 文件夹（`1gziBtAyCYrUsfpjRh07OV0EnvpaSYu5Q`）里全部 35 个读书 .xmind（文件名→bookId 见
  `XMIND_BOOKS`；有 XMind 的书默认显示 XMind；只有 XMind 的 5 本书 b-048…b-052 `status:"notes-only"`）、2 个 .md 思维导图、3 个微信读书导出生成。保留原加粗/颜色/底色；**我的批注**按各来源当年用的
  颜色（`SOURCES[].mine`）、`[方括号]`、微信读书「发表想法」识别，统一渲染成蓝底蓝字；mine=2 是没上色、
  按"比如我…"句式推测的（虚线）。重新导入：Drive 下载各文档为 text/html、xmind 解压成 `<dir>/<name>/content.json`，
  xmind 下载后各解压到 `<xmind-dir>/<driveFileId>/`，并写 `<xmind-dir>/index.json`（`{driveFileId: 文件名}`），
  再跑 `python3 src/importers/import_book_notes.py --html-dir … --xmind-dir … --mm-dir …`。XMind 里“我的批注”：
  有图例节点（我的个人想法/我个人想到的例子）的按图例颜色，其余按句子（第一人称/联系别的书）判断。
- **2026-12-19 第三轮自查补漏**（读书笔记 Tab 新增 3 种来源，导入脚本同一个）：`single`（Master_All books notes 里比
  P/K 多内容的单本文档，目前只有《使女的故事》》= 使女+《证言》+刘慈欣短篇，SINGLE_DOCS）、`diary`（年度日记文档里的读后感，
  DIARY_REVIEWS，📔）、`kindle`（Kindle My Clippings 2016–2017，📕，`--kindle` 参数，原件副本在
  `/mnt/project-files/mindos-rework/raw/clippings.txt`）、`card`（DSLDR v1/v2 每日 Mind Card，挂伪书目 `x-mindcard`，
  `meta.extraBooks`，🧩）。新增书 b-053…b-058（notes-only）。书籍索引底部渲染 `book-os.json` 的 `readingList`
  （Drive「0阅读清单」原表）。日记侧：情绪低落全记录 → `MAS-B-110`；年度文档里漏掉的健康/生活条目已补。
  Master_All books notes 其余单本文档、3 历史、Archive 思维库旧版本、2022–2025 merged.md 已逐份比对，内容和现有来源重复，不再导入。
- **普世概念三层**：概念（`concepts[]`）← 跨书连接（`crossLinks[]`，归属只记在 `concept.crossLinkRefs`）←
  读书思维库条目。概念卡展开能看到它的连接；底部总表每组标"归入哪条概念"，没归入的排最后
  （目前 3 组：XL-05/XL-12/XL-15，等出现第三本同类书再升级成概念，不硬塞）。

### 新日记更新流程（用户唤醒时照做）

1. 用户把新日记写进 Drive「002025年日记part2 &2026」（`16WGOBHkkgbbfKBU9WK9ALiCkz6SAM26J7GVuDjNJA3U`），
   然后在对话里说一声。Drive 没有自动同步，不要自己去建 webhook。
2. **找出新日记**：下载该文档（text/html），按日期标题切篇，和 `mind-os.json` 里已有的
   `quotes[]/cases[]/lifeRecords[]/healthLog[]` 日期 + `meta.lastDiaryDate`（没有就取这些日期的最大值）比对，
   晚于它的、或同一天但内容没收过的算新日记。先把"识别出的新日记清单（日期+标题）"告诉用户。
3. **思维库**（逐段分析，每个独立感悟/观点和现有思维库比对，三类处理，用户原话定的规则）：
   - **查重与归纳**：已有相同或高度相似的原则 → 指出原条目，把今天的具体案例补进它的
     `doc` ⏳ 历史回溯（或 `cases[]`），案例首行标 `[Case Update: YYYY/MM/DD]`（日期取日记大标题/开头）。
   - **创新**：思维库里没有 → 照现有格式起草全新原则（关键词/标题/原始深度解析/行动指南/历史回溯），
     标题首行标 `[New: YYYY/MM/DD]`，用 mind-os-classifier 的四象限十二子类定 ID（子类最大号 +10）。
   - **升级**：对旧原则有修正、维度升级或补充 → 指明旧原则，输出融合新感悟 + 新案例的升级版，
     标题首行同样标 `[New: YYYY/MM/DD]`；旧版本原文留在 `doc` 里不删。
   - 补充约定：健康类流水账进 `healthLog[]`，不进思维库；新写的文字不写同事真名（用上级/同事/客户高管）；
     保留原句和具体例子，只做轻度精炼；"逻辑连接自查"说不清 A 为什么导致 B 就不写。
4. **原话集**：每篇新日记里能独立成立的原话进对应 principle 的 `quotes[]`（带 date，原文照抄）。
5. **时间线记录**：生活片段进 `lifeRecords[]`，健康进 `healthLog[]`；思维库的 quotes/cases 会自动按日期并进时间线。
6. 构建、Playwright 冒烟、更新 Artifact 同一链接、`bash src/deploy_pages.sh`、提交推送；回复用户
   "新日记 N 篇 → 补案例 a 条 / 新原则 b 条 / 升级 c 条 / 原话 d 条 / 时间线 e 条"，列出每条 ID。
7. **同步与导出**：网页里的编辑只存在浏览器 localStorage。用户想让改动进入真源，就在对话里说，
   Claude 改 JSON。`data/*.json` 是完整可导出的版本；以后要导出成 Markdown/Docx 时从 JSON 生成，
   不要从网页抓。Drive 原始文档不回写（Drive 连接器改不了用户自建的文件），作为底稿保留。

## 2026-12-19 改版：「普世概念」取代普世智金字塔（先读这一节，下面旧描述以此为准）

- **普世概念 Tab**（`data-tab="graph"`，原「关联图谱」）：真源是 `book-os.json` 的 `concepts[]`
  （`UC-01`…，每条 `{keyword,title,quadrant,subcat,disciplines[],law,why,members[LIB-id],
  crossLinkRefs[],mindOsRefs[],mine,use,mergedFrom[]}`）+ `conceptLinks[]`（`{source,target,type,rel}`，
  type 同 `XL_TYPE_META`）。一条概念 = 不同书/不同学科在讲的同一条规律，`why` 必须讲清
  "为什么是同一件事"，`mine` 只能用日记/批注里真实出现过的例子，不编。页面上方"规律地图"
  节点=概念（大小=涉及几本书），连线=conceptLinks；手机上隐藏地图，用"按学科看"索引。
  原 `crossLinks[]` 保留，折叠在页面底部作为概念的素材。
- **普世智金字塔 Tab 已撤**（用户很久不用）。`universalTruths[]` 数据保留不删，3 条已经
  `mergedFrom` 并入 UC-09/UC-10/UC-11，概念卡里可展开看原卡片；旧的 `#UT-…` 链接自动落到对应概念。
  42 天 Mind Card 学习法（`BOOK_LEARNING_SYSTEM.md`）如果以后重启，产出应写成 `concepts[]`。
- 日记 `principle.bookRefs` 现在填 `UC-xx`，渲染成 `🌍 普世概念 · 关键词 →`；概念的 `mindOsRefs`
  反向指日记。改连接时两边一起改。
- **学科轴**：`books[].discipline` 是一条和四象限正交的标签，概念的 `disciplines[]` 也是。
  四象限十二子类不动；INW-A 在展示层新增主题簇 `c4 领域知识`（历史/政治/经济/科技/生命类），
  `c1` 改名"通用心智模型"。两个 JSON 的 `quadrants` 仍逐字相同。
- 读书思维库批注统一第一人称（"我…"），不再写"用户…"；core 控制在约 100 字内。
- 书籍索引 47 本：`status:"in-progress"` = 只有书籍总结、思维库先收 1 条核心。
  `book-summaries.json` 的每本书行都手动补了 `bookId`（导入脚本不会生成，重新导入后要补回）。

**读书宇宙内部两层，不要混为一谈**（2026-12 前的旧描述）：
- **普世智金字塔**（`universalTruths[]`）是"每日强化考试"——42 天 Mind Card 学习法逐天产出，
  每条都是跨书综合、带场景审讯的深度条目，数量少（目前 3 条），慢慢长。
- **读书思维库**（`library[]`）是"百科全书"——一次性通读全部 40 本书笔记蒸馏出的全量索引
  （目前 262 条，覆盖全部 40 本书），参照 Mind OS 思维库的卡片做法（keyword/title/core +
  用户批注 `annotation` + 原文摘录 `quote`），用户不用再打开原始 Google Doc 就能抓住每本书
  的要点和自己当年的批注。两者字段结构不同、彼此独立，**普世智金字塔不是读书思维库的子集**，
  但可以互相参照。
- 「关联图谱」Tab 内部有个模式切换（"思维库全景" / "金字塔主线"）：前者是基于顶层
  `crossLinks[]` 的四象限全景图（跨书跨领域连接，节点=一条思维库条目），后者是原来那个基于
  `threads[]` 的小型主线枢纽图（节点=一条普世智）。两套图独立，不要合并成一套。
  **`crossLinks[]` 是 2026-08-20 重做的结构**（详见下面"已经走过的迭代"第 11 条）：每条边
  `{id, type, law, why, members[]}`，`law`+`why` 是人工写死的解释文字（为什么这些条目共享
  同一条底层规律），不是靠关键词/子类相似度自动推断的——**新增连接时必须先过"逻辑连接
  自查"：能不能说清"为什么 A 能推出/解释 B"，说不清就不写这条连接，宁可少连不要乱连**。
  `type` 取值见 `src/template.html` 里的 `XL_TYPE_META`（isomorphism 跨学科同构最珍贵/
  convergence 同源汇聚/instance 案例佐证/chain 递进链条/tension 观点张力/complement 互补
  策略），选错类型比不写类型更误导人，比如把"同一公司两本书都提到"标成 isomorphism 就是
  谎报连接的性质。`library[]` 条目上**不再有** `relatedIds` 字段——它是从 `crossLinks[]`
  在渲染时反查出来的（`libAdjacency()`），改连接只改 `crossLinks`，不要在 library 条目里
  加回 `relatedIds`，否则两处数据会不同步。

**当前线上链接（固定，不要发布成新链接）**：
https://claude.ai/code/artifact/354d6b9a-e846-4293-a021-7a01cc768be0

每次改完都用 `Artifact` 工具把 `index.html` 重新发布到**这同一个 url**（传 `url` 参数），
这样用户不需要换书签。

**2026-07-25 曾经短暂发布过一个独立的 Book OS Artifact**
（`https://claude.ai/code/artifact/2614e44c-ee3d-4f86-add4-668ff07b7f23`），当天晚些时候
用户体验后发现"点跨系统链接要弹窗确认跳转"太打断心流，要求合并成一个页面——**这个独立
链接已经不再维护，是历史遗留的旧快照，不要再往那个 url 发布，也不要参考它的代码**（对应的
`src/book_template.html` / `src/build_books.py` / `book-os.html` 已从仓库删除）。

## 「书籍总结」Tab（2026-11-22 新增）

读书宇宙那组 Tab 的第一个。内容是用户自己在 OneNote 里维护的「！总结--豆瓣所有书籍」——每本书
几百字的超浓缩要点，靠**颜色/加粗/高亮**标重点，是用户回忆一本书时最先看的东西。**和读书思维库
（客观全量索引）、普世智金字塔（每日深度条目）是三层不同的东西，不要混。**

- 真源：`data/book-summaries.json`（`introHtml` = 原文开头的分类框架+归类三问+标注图例；
  `rows[]` 按原表格顺序：`l1` 绿色大类行 / `l2` 黄色★子类行 / `book` 一本书一行，带清洗后的原排版
  `html`）。由 `src/import_onenote_summary.py <导出的.mht> --keep-claude` 从 OneNote 导出的 .mht
  生成（`--keep-claude` 保留下面的代写行）。**用户的排版必须原样保留**：红=重点、红下划线=突破
  认知、蓝=自己的工作生活举例、紫=书里的举例、绿底=高层级、黄底=低层级（图例写在原文开头）。
  这张"纸"在深色模式下也保持白底，因为原配色是按白纸调的。
- `by:"claude"` 的行是 Claude 代写的（书名下有紫色「🤖 Claude 代写 · 待你审阅」标记）：首批 7 本
  = 原表格里只有空行的《远见》+ 表格里没有、但在书目 roster 里的 6 本（七个习惯/财富自由之路/
  与家人相处的秘密/寻路中国/悉达多/使女的故事），并新增了「小说与文学 › 小说」分类。素材只用
  `data/book-os.json` 里该书的 `library[]` 条目和用户当年的批注，个人例子不编造。用户审阅后若认可，
  可以把 `by` 改成 `"user"` 去掉标记。
- 新书要补总结时：照用户格式写（编号要点 + 红/红粗/红下划线标重点 + 蓝色"+ 比如我…"个人例子 +
  紫色书中例子 + 必要时绿底分组标题），插到对应子类下，`by:"claude"`、`bookId` 指向 `books[]`。

## 数据仍然是两套独立源文件，只是渲染合一（2026-07-25）

`data/mind-os.json`（日记）和 `data/book-os.json`（读书）是两个独立维护的真源，**不要合并
成一个 JSON 文件**——分开维护更清楚哪块内容属于哪边，PR/diff 也更干净。真正合一的只是
`src/template.html`（一份模板同时渲染两套数据，两个 `<script type="application/json">`
标签分别嵌 `__MIND_OS_DATA__` 和 `__BOOK_OS_DATA__`）和 `src/build.py`（一次构建同时读两个
JSON、生成同一个 `index.html`）。两套数据共用同一套四象限十二子类分类体系（`quadrants`
结构在两个 JSON 里逐字相同），所以左右两组 Tab 的顶部快捷跳转条、卡片展开机制、编辑/高亮/
标星系统都是同一段代码在跑两份数据，不是分别实现的。

读书宇宙操作手册见 `BOOKS_UPDATE.md`；每日 42 天学习法的完整规则（角色设定/语言风格/书单/
交互流程/Mind Card 格式/质量检查）见 `BOOK_LEARNING_SYSTEM.md`（改造自用户原有的 v4.3
Project Instruction，把依赖 Claude.ai Projects 的 `recent_chats`/`project_knowledge_search`
换成了仓库原生实现，见该文件末尾"与 v4.3 的差异"表格）。跨系统进度记在
`data/book-os-progress.json`（上次完成到 Day 几、有没有悬挂问题——这是仓库版替代"搜索历史
对话"的机制）。

**两套数据怎么互链（现在是同页面内瞬间跳转，不是外部链接）**：`mind-os.json` 里某条
principle 如果有 `bookRefs: ["UT-xxx"]`，渲染成一个可点击的 chip，点击后原地切到"普世智
金字塔" Tab 并展开对应卡片；反过来 `book-os.json` 里某条 universalTruth 如果有
`mindOsRefs: ["MAS-x-xx"]`，点击后原地切到"思维库" Tab 并展开。这靠共享的 `overlay`/
`state.expanded` 和 `data-jump-kb`/`data-jump-pyramid` 这两个通用 data 属性 + 一套委托点击
处理实现，两边卡片结构 class 名一致（`.pcard-head`/`.star-btn`/`.chip-jump`），点击逻辑
天然通用，不需要为两边分别写跳转函数。页面加载时读 `location.hash` 也会自动判断该 ID
属于哪一边（`principleById` 还是 `truthById`）并展开。**新增双向链接时两边 JSON 都要改**，
只改一边等于单向链接。

**新内容进来时怎么判断归哪套数据（不确定就问用户，不要瞎猜）**：
- 内容是日常生活片段/情绪反思/某天发生的事 → 改 `data/mind-os.json`，走 `UPDATE.md` 的流程。
- 内容是读书笔记、书摘、Mind Card 学习法的每日产出、跨学科论点 → 改 `data/book-os.json`，走
  `BOOKS_UPDATE.md` / `BOOK_LEARNING_SYSTEM.md` 的流程。
- 内容同时涉及两边（比如某天的 Mind Card 学习本身就要把"归还日记库"那部分写回
  `mind-os.json`）→ 两个文件都要改，这是正常情况，不是例外。改完只需要跑一次
  `python3 src/build.py`、发布一次（因为现在是同一个 `index.html`/同一个 Artifact）。
- 两套数据的 Google Doc 源文件（无论是读书笔记 5 个文档，还是用户另外维护的"日记思维库
  2026"这类导出副本）**都不会被这个 repo 自动感知更新**——不存在被动监听 Google Drive
  文件变化的机制。用户想让新内容生效，必须在对话里明确说一声（"这本书读完了/这周日记
  更新了，帮我融进去"），Claude 才会去读文档、分类、改 JSON、重新构建发布。这是用户
  刻意选择的路径（手动触发，不建自动化基础设施），不要主动去接类似 Drive webhook 的
  自动同步方案，除非用户明确要求。

## 用户是谁 / 想要什么（不要重新问一遍）

- 这是个人向的成长笔记系统，不是给别人看的。用户看重的是**内容抓重点的能力和文字的"人味"**，
  超过看重某一次具体的分类是否完美——所以**内容允许持续被推倒重来**，不用小心翼翼只做增量。
- 明确要求**聚焦最近 3–4 年（2022 起）**的感悟。十年前的旧内容默认不收录，除非：
  1. 作为"过去的教训"挂在近年条目下（`era:"root"`，默认折叠）；
  2. 证明某个想法十年如一日一致；
  3. 至今仍适用、但近年日记里忘了再提的重大教训 → 标 `recency:"evergreen"`，
     即使打开"只看近 3–4 年"也保留可见。
- 讨厌单文档线性结构，要金字塔：先看到关键词/结构，再逐层点深入，**不要跳转新页面**，
  要在原地展开（accordion）。
- 思维库和原话集必须是同一套结构、互相锚定链接，不是两个独立的东西；生活记录（琐碎但有意义
  的生活片段）单独放，不进思维库的金字塔，避免喧宾夺主。
- 允许在网页里直接编辑文字/高亮/标星（用于日后回顾时标记重点），但**这个 Claude 账号目前没有
  Artifact 的云端存储能力**，所以编辑只存在 localStorage（单设备）。用户已经决定：暂时不追求
  自动跨设备同步，改用"发现想改的东西就在对话里告诉 Claude，Claude 直接改 canonical 数据并
  重新发布同一个链接"这个路径（因为对话本身跨设备同步）。不要主动去接 Google Drive 之类的
  MCP 云同步，除非用户明确要求。

## 文件结构与真源

```
CLAUDE.md                  ← 本文件：项目背景/长期约定，每次新会话自动加载
UPDATE.md                  ← 操作手册：怎么把新日记融入、怎么构建、编辑系统怎么用
BOOKS_UPDATE.md            ← 操作手册：怎么把新书/新 Mind Card 融入读书宇宙
BOOK_LEARNING_SYSTEM.md    ← 42 天跨学科 Mind Card 学习法的完整规则
data/mind-os.json          ← 日记真源：四象限骨架 + 全部 principles + lifeRecords + healthLog
data/book-os.json          ← 读书真源：同一套四象限骨架 + threads + books + universalTruths
                              + crossLinks（跨书连接的唯一真源，library[] 条目上不再存
                              relatedIds，见"已经走过的迭代"第 11 条）
data/book-os-progress.json ← 42 天学习法的跨会话进度（上次 Day 几/有没有悬挂问题）
data/book-notes.json       ← 「读书笔记」Tab 真源（import_book_notes.py 生成）
src/importers/             ← gdoc_html.py（Docs HTML→带格式块）/ import_siweiku.py / import_book_notes.py
data/book-summaries.json   ← 「书籍总结」Tab 真源（OneNote 原排版 + Claude 代写行，见上文）
src/import_onenote_summary.py ← 把 OneNote 导出的 .mht 转成 book-summaries.json
src/template.html          ← 唯一的页面模板，同时渲染两套数据（HTML/CSS/JS，
                              __MIND_OS_DATA__ 和 __BOOK_OS_DATA__ 是两个数据占位符）
src/build.py                ← 构建脚本：把两个 JSON 都内联进模板 → 生成 index.html
index.html                  ← 生成产物，自包含单文件，发布为唯一的 Artifact
```

**改日记内容永远改 `data/mind-os.json`，改读书内容永远改 `data/book-os.json`，
改样式/交互永远改 `src/template.html`（两边共用同一份），然后跑 `python3 src/build.py`
重新生成 `index.html`，绝不直接手改 `index.html`。**

## 分类体系

用户自己发明的"四象限十二子类"分类法（处理自我/解释世界/应对他人/杠杆与博弈，每象限再分
2–4 个子类）。完整判定规则在 `mind-os-classifier` 技能的 `TAXONOMY.md` 里
（触发方式：把新日记内容丢给 Claude 时会自动用这个技能分类）。**这套顶层四象限十二子类是
用户自己的固定框架，不要改动它的结构**；但子类内部允许有"主题簇"这种展示层面的二级分组
（见下）——那是为了解决单个子类卡片堆太多、失去"总→分"层次感的问题，不影响底层分类 ID。

编号规则：`PREFIX-LETTER-NUMBER`（如 `MAS-A-10`），新增在该子类最大编号基础上 +10，
插入用中间整数，同子类内不能有重复编号。

## 已经走过的迭代（避免重新踩坑）

1. 从单个 Google 文档重建成结构化 JSON + 金字塔网页（v1）。
2. 配色刻意避开"暖米白+赭石"的 AI 默认审美，用冷调石灰纸+深松石绿；四象限各配一个辨识色。
3. 导航从"点三四层才看到内容"改成"打开即扁平连续滚动看到全部 12 个子类"，卡片原地展开
   （flex-basis 100% 打断栅格换行），配一个可跳转+滚动高亮当前区块的顶部快捷条。
4. 原话集改成和思维库完全一样的象限/子类分组结构，卡片标 ID，和思维库双向跳转互链。
5. 加了本机编辑系统（contenteditable + execCommand 高亮/文字色 + 标星），localStorage 持久化，
   导出/导入 JSON 作为跨设备桥梁；说明见上面"用户是谁"里的取舍。
6. 视觉语言手工照 shadcn/ui 的"new-york"风格复刻（Tabs 分段控件/Badge/卡片内 Accordion/
   聚焦环），因为 Artifact 是自包含单文件、CSP 禁止拉外部脚本，没法真的安装 shadcn 的
   React 组件源码——这是刻意的技术取舍，不是偷懒。
7. 加了"主题簇"二级分组（子类内按主题再分组，恢复金字塔"总→分"层次感），并对全部 120 条
   principles 做过一轮内容质检（分类/案例代表性/副标题去重复）。
8. 加了"查看原始日记片段"（`context` 字段）：思维库和原话集共用同一套 `quoteBlockHTML`/
   `caseItemHTML`/`ctxToggleHTML`，生活记录（含健康追踪）也接上了同一套机制——三处的
   "原文展开"是完全统一的同一段代码，不是分别实现的。字段没内容时按钮不渲染，不强行填充。
   目前覆盖：120 条 principles 里 45 条、63 条 lifeRecords 里 24 条挂了原文，年份覆盖
   2021–2025（2016–2020 root era 按用户指示暂不挖，除非用户明确要求）。
9. 修过一个"卡片区块显示不一致"的误报：`⏳ 历史回溯（近年）`这个标签命名是反的（近年内容
   不该叫"回溯历史"），已改名为平实的`📎 案例`；真正的旧年内容还是叫`🕰 历史根系`，折叠展示。
10. 修过一个真 bug：快捷跳转导航条点击没反应。根因是 `<body>` 上设了 `overflow-x:hidden`——
    这是个经典 CSS 陷阱，会让 `body` 变成一个独立滚动容器，从而破坏子孙元素的
    `position:sticky`（顶部导航栏实际上并没有真正吸顶）。**以后遇到"sticky 元素明明设了
    却不生效"，第一反应检查祖先链上是不是有非 visible 的 overflow。** 修法：overflow-x:hidden
    只放在 `html` 上，不放 `body`；`scrollToSection` 也从 `scrollIntoView()` 改成了在点击时
    实测头部实际高度再算精确的 `window.scrollTo` 偏移量，不依赖写死的 CSS scroll-margin-top。
11. **2026-08-20 重做了"关联图谱"的底层逻辑**——用户指出这个 Tab 之前的连接是"完全没有
    跨学科的感觉"：`library[]` 条目之间的 `relatedIds` 是纯 ID 数组，渲染时只是把两条卡片
    的原文并排堆在一起，不解释为什么它们算一对连接；审查后发现 40 条旧连接里有一部分就是
    这个问题的实锤（比如"目的论 × 身份认同"两条被讨厌的勇气/掌控习惯摘要，完全没有一句话
    讲两者的因果/机制关系；"25种心理倾向 × 归纳推理更好理解"更是纯粹的无关拼接）。**教训：
    "两个条目被放进同一个连接组"这件事本身不能靠子类/关键词相似度去猜或去堆，必须有人写一句
    "为什么 A 能推出/解释 B"的机制说明，说不出来就不该连**（这正是用户很早以前给过的
    Project Instruction 里"逻辑连接自查"那条准则，当时只用在对话里生成 Mind Card，这次是
    第一次把同一条准则用代码强制在数据结构层面——`crossLinks[]` 的每条边都必须有 `law`+
    `why` 字段，没有就没法通过 `libRelatedChipsHTML`/`crossBookGroupsHTML` 渲染出内容）。
    改法：把原来"条目自带 relatedIds 数组 + 前端做连通分量聚类"整个换成"顶层 crossLinks[]
    编辑层数据 + 前端只做展示"，逐条人工复核旧的 40 条连接（约 1/3 因为讲不出机制被砍掉或
    重新表述，比如砍掉了"能力圈 × 月亮型行业"这种纯粹顺序步骤硬凑成的连接），保留/改写的
    连接按关系性质分了 6 种 `type`（isomorphism 跨学科同构最珍贵——两个完全不同学科各自独立
    满足同一条底层规律，比如"设计留白的邻近性原则"和"金字塔原理的归类分组"其实是格式塔心理学
    同一条规律的两种媒介实现；其余是 convergence 同源汇聚/instance 案例佐证/chain 递进链条/
    tension 观点张力/complement 互补策略，不能不加区分地都算"跨学科连接"），并把散落的强连接
    合并成"多本书收敛到同一条法则"的簇卡片（比如政治学/系统论/医疗管理三个不相关领域都在讲
    "没有强反馈回路系统就无法自我纠错"）。

## 原始日记源文件（Google Drive fileId 对照表，避免重新翻找）

10 个 PDF，每年一个，文件名形如"2016年1-12月.pdf"。用
`mcp__Google_Drive__read_file_content` 读全文（内容较长时会自动存成本地文件，用 Read 工具分段读）：

| 年份 | fileId |
|---|---|
| 2016 | `1kvXMgVQ1UsmZ_aWGpWD0xYEQMOA-EP8o` |
| 2017 | `1t35Cf7aAeyaEB5VwOK0wHy2ZJdZD65Sp` |
| 2018 | `1wYyCOqODxDg822yBO5BpIrx4Ne8lnafj` |
| 2019 | `1pkwEBl2JZTsGjqoVURFMdQEWH0vg3fol` |
| 2020 | `1U8pU7lE78zjr_fDrz1aPpngpWf3IjsQr` |
| 2021 | `1mz3PvSmZnZQRIy4y1Z3L3qdc-otWQKn9` |
| 2022 | `1bH5hBQ5qOugBAeIYIJ7_TJBaa49V7DUQ` |
| 2023 | `1lCpe8vwsq-GpIPCDcxWo98bNDICYFOKa` |
| 2024 | `1MQBAir50oBPfey0YL6e9gUYcu9130-Ea` |
| 2025 | `18ms0LmAFy5hury2iNIPQzz-67vRg5RtS` |

挖 `context` 原文片段的流程（如果用户要求继续往 2016–2020 补，或某年份想补更多条目）：
1. `read_file_content` 拉全年文本，本地存一份纯文本（不要每次都重新拉一遍全文再扫，存下来复用）。
2. 用日期做锚点匹配：`data/mind-os.json` 里每条 `quotes[]`/`cases[]` 都有 `date` 字段，去原文里找
   对应日期的日记条目（原文格式通常是"M/D(标题）\n\n年月日 星期X 时间\n\n正文"），把正文原样摘出来
   （不是重新概括），只在真的比现有摘要更长更完整时才补 `context`，宁可少补也不要编。
3. 补完跑 `python3 src/build.py` 重建、发布、提交推送。

## 构建 / 发布 / 提交的标准动作

```bash
python3 src/build.py     # 改完 data/mind-os.json、data/book-os.json 或 src/template.html
                          # 后重新生成 index.html——不管改的是哪一边的数据，只需要跑这一个脚本
```

（2026-12-29 起改用 `publish_files` 发布 `private-site/`，见「日记本 Tab」一节）旧做法：发布用 `Artifact` 工具，`file_path` 传 `index.private.html`（有私密原文时；否则 `index.html`），`url` 传上面的固定链接，
`capabilities` 传 `{"downloads": true}`（编辑系统的导出功能要用）。
**同时部署 GitHub Pages 版**：`bash src/deploy_pages.sh`（把 build.py 生成的 `site/` 强推到
`gh-pages` 分支）。改完记得 `git add` + commit + push 到当前分支（不要新建分支，除非用户要求）。

## 可安装 App 版（GitHub Pages PWA，2026-10-25）

用户要在 Android 上"安装成 App"。**Artifact 链接做不到**：Artifact 跑在 claude.ai 的
沙盒 iframe 里，Chrome 只认顶层页面的 manifest/service worker，所以往 `index.html` 里加
manifest 是无效的（也不要加）。解法是另外发布一份到 GitHub Pages：
https://786603902ly-maker.github.io/diary_system/
- `src/build.py` 除了生成 Artifact 用的 `index.html`，还生成 `site/`（已 gitignore）：同一份
  页面 + `<!doctype>/<head>` + `manifest.webmanifest` + `sw.js`（网络优先、缓存兜底，可离线
  打开；`__BUILD_ID__` 每次构建换新，旧缓存自动清掉）+ 图标。PWA 素材的源文件在 `src/pwa/`。
- 图标是 `src/pwa/make_icons.py` 一次性生成后提交进仓库的 PNG（构建只复制，不依赖 Pillow——
  容器里系统自带的 Pillow 是坏的，要重画图标就临时建个 venv 装 pillow 再跑）。
- Pages 设置为 "Deploy from a branch → gh-pages / (root)"。`gh-pages` 只放构建产物，每次
  `src/deploy_pages.sh` 整体强推覆盖，不在上面手改。会话里的代理不允许调用 Pages 设置 API，
  所以 Pages 的开关只能用户自己在网页上点。
- **隐私**：仓库本身是 public，Pages 站点也是公开的（知道网址就能看）。用户知情后选择了这条路。
- 本机编辑（localStorage 的高亮/标星）按域名隔离：App 版和 Artifact 版各存各的，
  需要时用编辑栏的导出/导入搬过去。
