# 临岚市图书馆 · 夜间官网

一个「**刷新才翻页**」的伪官网。

地址栏永远停在同一个地方。真正换的，是纸背后那一页。  
主页只有无法理解的缺失——它没有看任何人，只是经过时抹掉您留下的一点字；其它页面是「图书馆无法管理之地」，各有各的恐怖。  
**没有提示条，没有悬浮窗，没有进度条，没有「本站共有 N 个…」。要看见什么，得自己翻。**

> **虚构声明**：「临岚市图书馆」及其地址、电话、网站标识码、备案号全部为虚构。本站是文艺作品，与任何真实机构或个人无关。

## 打开

**在线阅览：** [GitHub Pages](https://qeggs-dev.github.io/linlan-library/)　·　[Cloudflare Pages](https://linlan-library.pages.dev/)

本地预览：<http://127.0.0.1:4173/>（<code>node tools/serve.mjs</code>；或直接双击本目录的 <code>index.html</code>，<code>file://</code> 亦可）。

- <code>index.html</code> 是 **iframe 外壳**：里面装着 <code>home.html</code>（主页）与 <code>planes/</code>（位面）。换页只在壳内发生，**地址栏不动**。
- **刷新（F5 / Ctrl+R）是翻页的动作。** 不在入口位置刷新，就只是换一张纸。
- 入口位置没有路标。页面里会有一些像是有人对您说的话——比如「另一个世界，零点见。」「我在对面等您。」「再翻一次，就翻过去了。」——当它们出现时，再读一遍这一页试试。
- 位面里也有这样的句子。有些，要先做点什么才看得见。

**不想被剧透、只想知道去哪里找：** 读独立攻略页 **[临岚市图书馆 · 无答案攻略](https://qeggs-dev.github.io/linlan-library-walkthrough/)**（[Cloudflare Pages](https://linlan-library-walkthrough.pages.dev/) 镜像；[独立仓库](https://github.com/qeggs-dev/linlan-library-walkthrough)；默认收起，每题一块，点标题才展开；不写答案、不列算式）。
主线解法（重剧透）与四道数字题答案在 [docs/solution.md](docs/solution.md)（重剧透）；想被一步一步带着解、含少量答案提示读 [docs/guide.md](docs/guide.md)。

## v3 改了什么

- **去掉全部悬浮窗和提示**：<code>#riftHint</code>、<code>#traceToast</code>、<code>#soundHint</code>、<code>.sound-dock</code>、<code>.hint-drawer</code>、<code>#hintList</code>、<code>#progressBar</code> 都已从页面删除；<code>content.hints</code> 也不再存在。
- **声音开关移到报头顶栏**，是正常文档流里的一个小按钮（默认开）。浏览器仍要一次用户手势才允许出声；不响时请点那个按钮，或先做点什么。
- **不再自报家门**：删掉「共 5 版」「五个版次」「五声」「四位」「12 条」「三处」这类直接计数或网站导览；改用「字在眉头」「另一个世界，零点见」「我在对面等您」这样的说法。两个解释版次与声讯的 FAQ 也拿掉了。
- **刷新切换不只在主页**：见 [docs/planes.md](docs/planes.md)。
- **补到五个位面**：原先只有 0 位读者、食书层、对页馆；现已加入 **总机**（声音 / 回声）与 **夹层**（空间 / 阈限）。主页新增两口：`本馆数据`→夹层，`联系我们`→总机（现已扩写为独立成篇的总机对话与两个子页）。
- **iframe 外壳 + sessionStorage**：刷新之后停在正确的页；地址栏始终是 <code>/</code>。
- **位面内逃出题 · 首题已落地（0 位读者）**：先登记至红 0，再交名归零；在两处新邀请、装订室内的邀请和「0 个字」的邀请处刷新，进入 **空椅间 / 装订室 / 留灯处 / 归零处** 四个子页收集线索。回零点放行口答「**请问，您是第几位？**」——答对才放行。没有提示，题面只有这一句；答案与完整派生链见 [docs/solution.md](docs/solution.md)。
- **第二题已落地（夹层）**：按「再上一级」到 24 级后，**朝下的门**只问「**到门前，左手扶了多久？**」。在四处新邀请刷新进入 **半级平台 / 七秒灯罩 / 掌纹扶手 / 刻度阶** 四个子页，收集 18 级每跑、4 跑、7 秒眨眼、右手起步换手等线索：72 秒内眨 10 次灯，左手共扶 **35 秒**——唯一答案 **35**，用数字输入框填。答对才显示夹层自己的结局与回馆链接（不再去食书层）；错答只显示「门没有动。」
- **重入即重新上锁**：从主页入口再次进入已解过的 0 位读者、夹层、食书层或对页馆时，会清掉该题的 awake／solved 等进度，旧解锁不能跳过谜题；内部子页往返不清。`index.html` 与直连 `home.html` 的 rift 入口共用 `progressKeys`。
- **独立小故事 + 夜巡路线**：位面之间的 `下一站` 全部拆掉（0→对页馆、对页馆→食书层、食书层→0、总机→夹层、夹层→食书层都不再发生）；解对后只留下各自结局与回馆。主页导航新增「夜巡路线」馆内夹页，五个入口的锚点会滚到对应邀请处。
- **两题都改为数字输入**：0 位读者填 38，夹层填 35，都是 <code>type="number"</code>；不用自由文本、不用选项（选项可能被枚举，自由文本可能被错字卡住）。
- **总机（已扩写，无逃出题）**：主线拨 0 的对白扩到 20 句；听完后出现两个馆内子页邀请（仍是「把这一页再拨一次」刷新）：**慢半拍听音室**（四段听音记录＋换台簿）与 **四楼配线槽**（红/白/绿/灰线分别据向别处＋1998 检修单＋世界观）。电话随时可以挂断：主线和两个子页都保留常驻回馆链接，不设答题、不计进度；主线的「挂断」只清空通话并重拨。新增 2 张 AI 生图。
- **食书层（已实装数字题）**：翻到第 7 页、看见「回」字还在之后，数字门问「**它第一口咽下去的那个字，一共有几画？**」→ **11**。四个刷新子页：**咬痕廊 / 反刍盆 / 听胃管 / 缝字台**；由缺口、四枚右半片、读音 kěn、形声规则与笔画（口三、止四、月四）推出「啃」= 11 画。错答「它还在嚼。」；答对才显示「回」自有去处的自洽结局与回馆链接。
- **对页馆（已实装数字题）**：点过「回头看看」后，数字门问「**回望您的那一位，坐的是几号椅？**」（编号从靠门一端数）→ **3 号椅**。四个刷新子页：**反座厅 / 装订台 / 红笔校样间 / 对瞳室**；由镜中左右反转、相邻与端位条件排出 [装订, 编辑, 校对, 编目]，再由红笔归属锁定校对。错答「她还在看您。」；答对才显示自洽结局与回馆链接。
- 至此五个位面都有完整小故事：四道数字题（38 / 35 / 11 / 3）都已实装；总机按用户决定不设逃出题，只有对白与两个子页。

## 五个位面（内容在门后面）

| 位面 | 主题 | 主页中对应的那扇门（在哪一段刷新） |
|---|---|---|
| **0 位读者** | 存在 / 数字 / 被抹平 | 「闭馆之后」的时钟走到 **00:00** 那一步 |
| **食书层** | 血肉 / 身体 | 「闭架书库 · 夜间自助取书」的白色取书卡 |
| **对页馆** | 镜像 / 被注视 | 页脚以下的「校样批注与编务手记」整段 |
| **总机** | 声音 / 回声 / 鬼声 | 「联系我们」的 0000-000000 号码旁 |
| **夹层** | 空间 / 阈限 | 「本馆数据」的统计口径下方 |

主页仍然没有鬼、没有血、没有怪物、没有 jump scare；那些只在门后面。  
**位面各自独立成篇**：从主页对应的那句邀请刷新进入 → 位面内子页收集线索 → 答题 → 回本馆；不再有位面之间的「下一站」，也不会把您送去别处。五个入口找不到？看主页导航里的 **「夜巡路线」**——一份馆内便笺，写明了每一处位置与那句邀请；点地点名会滚到那一段，停稳后再刷新。

## 文件

- <code>index.html</code>：iframe 外壳（约 2 KB）；<code>home.html</code>：主页正文。
- <code>planes/zero.html</code> · <code>flesh.html</code> · <code>mirror.html</code> · <code>echo.html</code> · <code>stair.html</code>：五个位面；<code>planes/plane-door.js</code>：位面里的下一扇门。
- <code>assets/js/content.js</code> · <code>core.js</code> · <code>rift.js</code> · <code>audio.js</code> · <code>app.js</code>：文案、纯逻辑、位面痕迹、Web Audio、主页运行时。
- <code>assets/css/site.css</code>：主页视觉；五个位面各用自身的 inline CSS/JS。
- <code>tests/</code>：<code>node:test</code>；<code>tools/</code>：预览与本地验收脚本。

## 测试（最新）

~~~powershell
cd linlan-library
node --test --test-isolation=none "tests/*.test.mjs"
~~~

- 单测 **53 / 53**（content 13 + audio 12 + rift 8 + zero 4 + stair 3 + echo 2 + flesh 7 + mirror 4）。
- 主页旧交互回归 **49 / 49**（<code>tools/verify_ui.py</code>，直接跑 <code>home.html</code>）。
- 位面 / 痕迹专项 **75 / 75**（<code>tools/verify_v2.py</code>，直接跑 <code>home.html</code> 与位面页）。
- **外壳与刷新专项 62 / 62**（<code>tools/verify_shell.py</code>，从 <code>index.html</code> 经 iframe 跑完整流程）。
- **0 位读者信息题专项 33 / 33**（<code>tools/verify_zero_puzzle.py</code>：四子页生图与线索、线索→答错→答对 38→自洽结局、不上膛 mirror→回馆；手机无溢出、无错误）。
- **夹层信息题专项 34 / 34**（<code>tools/verify_stair_puzzle.py</code>：四次爬升邀请、四个子页、错答 34、答对 35、solved 持久、自洽结局不上膛 flesh→回馆）。
- **总机小故事专项 25 / 25**（<code>tools/verify_echo_story.py</code>：20 句对白、挂断/重拨、两个内部子页邀请、四段听音记录＋线路牌、随时挂断、手机 390 无溢出）。
- **食书层数字题专项 46 / 46**（<code>tools/verify_flesh_puzzle.py</code>：回馆锁、第7页→门、数字框、错答重试、四子页线索与生图、答对 11→自洽结局、重入重置、手机 390）。
- **对页馆数字题专项 46 / 46**（<code>tools/verify_mirror_puzzle.py</code>：回馆锁、回头→门、数字框、错答重试、四子页线索与生图、答对 3→自洽结局、重入重置、手机 390）。
- 7 档宽度无横向溢出；<code>file://</code> 外壳也可只凭刷新进入位面。

报告：<code>docs/verification-report.json</code>、<code>docs/verification-v2.json</code>、<code>docs/verification-shell.json</code>、<code>docs/verification-zero-puzzle.json</code>、<code>docs/verification-stair-puzzle.json</code>、<code>docs/verification-echo-story.json</code>、<code>docs/verification-flesh-puzzle.json</code>、<code>docs/verification-mirror-puzzle.json</code>、<code>docs/verification-widths.json</code>；说明见 [docs/verification.md](docs/verification.md)。

## 文档

| 文档 | 内容 |
|---|---|
| [docs/guide.md](docs/guide.md) | 当前玩法：刷新，读暗喻，入位面 |
| [docs/solution.md](docs/solution.md) | 完整解法（重剧透） |
| [docs/planes.md](docs/planes.md) | 位面层：外壳、夜巡路线、独立小故事、痕迹、四个谜题位面的内页 |
| [docs/inplane-puzzle-drafts.md](docs/inplane-puzzle-drafts.md) | 五道位面内信息题的设计稿：四道数字题已落地，总机改为对话子页（不再设题） |
| [docs/design.md](docs/design.md) | 设计说明；末尾「三期」一节为当前口径 |
| [docs/verification.md](docs/verification.md) | 验收记录；末尾「三期」一节为最新 |
| [docs/art.md](docs/art.md) | 主视觉记录（自然语言 prompt 与用量） |
| [docs/deploy-pages.md](docs/deploy-pages.md) | GitHub Pages 部署记录（已上线）与仓库信息 |
| [docs/copy-notes.md](docs/copy-notes.md) · [docs/puzzle-notes.md](docs/puzzle-notes.md) · [docs/build-contract.md](docs/build-contract.md) | 一期设计史（部分口径已被 v3 覆盖） |

## 许可

MIT © 2026 Qeggs。见 [LICENSE](LICENSE)。
