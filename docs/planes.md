# 位面与刷新（v3 · 五个位面）

> 重剧透 + 设计文档。先自己玩一遍再读。

## 一句话

**地址栏不变，刷新才翻页。** 主页只有无法理解的缺失，以及被它无意抹去的痕迹；其它页面是「图书馆无法管理之地」。没有提示条、没有悬浮窗、没有提示抽屉、没有进度条，也没有「本站有 N 个…」。

## 外壳：为什么地址栏不动

<code>index.html</code> 从 v3 起是约 2 KB 的 **iframe 外壳**（没有正文）：

- 子页为 <code>home.html</code>（主页）与 <code>planes/zero.html</code>、<code>flesh.html</code>、<code>mirror.html</code>、<code>echo.html</code>（总机）、<code>stair.html</code>（夹层）。
- <code>index.html</code> 的 URL 永远不变；里面的 iframe 才换页。普通刷新（F5 / Ctrl+R）也留在同一个地址。
- 子页通过 <code>postMessage</code> 报自己的 <code>linlan-view</code>（home / zero / flesh / mirror / echo / stair）。外壳把它写入 <code>sessionStorage</code>；刷新时先读它，再决定 iframe 装谁。
- 外壳同时把子页 <code>document.title</code> 同步到浏览器标签；退出再用浏览器返回能回 iframe 历史。
- 子页的 <code>#锚点</code> 跳转也只在 iframe 内；顶栏地址栏不动。
- <code>?v=1..5</code> 调试参数：仅当要装的 view 是 home 时，外壳把你的 query 透给 iframe（<code>home.html?v=n</code>）。它仍计入痕迹，也可能触发首次抹除。
- <code>file://</code> 也可用：本地 <code>index.html</code> 里的 iframe 装载，刷新 00:00 也会进入零位页。

## 刷新如何把主页送进位面

<code>home.html</code> 里的 <code>app.js</code> 沿用滚动位置判定：

- <code>hoursState === 4</code>（时钟走到 00:00 的第五拍）→ <code>linlan-rift = 'zero'</code>
- 视口中部的 25%–75% 带与 <code>#puzzle</code> 相交 → <code>'flesh'</code>
- 同一带与 <code>#editorial</code>（页脚以下的校样批注、馆务会纪要、值班日志、阅览痕迹）相交 → <code>'mirror'</code>
- 同一带与 <code>#stats</code>（本馆数据，含统计口径）相交 → <code>'stair'</code>（夹层）
- 同一带与 <code>#contact</code>（联系我们，含 0000-000000）相交 → <code>'echo'</code>（总机）

只要条件成立，<code>sessionStorage.linlan-rift</code> 被写为对应的**目标 view 名**；离开即删除。没有任何可见横幅/提示条/按钮。**顶栏刷新**时：

1. 外壳先读 <code>linlan-rift</code>，若它是有效 view，就把 <code>linlan-view</code> 改成它、清除 rift、让 iframe 直接加载目标。
2. 没读到时就用上一次的 <code>linlan-view</code>：主页刷新仍轮换版次；位面里刷新仍留当前位面。

不走外壳直接打开 <code>home.html</code>（工具脚本用的直连方式）时，<code>app.js</code> 自己在加载最前读 <code>linlan-rift</code> 并 <code>location.replace</code> 到 <code>planes/…html</code>；这是 v2 的行为，只作本地回归测试入口。真正入口只认 <code>index.html</code>。

## 暗喻的邀请：没有提示条，只有句子

页面不再直接说「在这里刷新会离开本馆」，而是让某些句子出现。当那句话（或它所在的段）进入视野，<code>linlan-rift</code> 就被写入；**刷新就是翻页**。

### 主页五句

| 位置 | 页面里的邀请 |
|---|---|
| 「闭馆之后」00:00 那一步 | 「今日到馆。0 人。**另一个世界，零点见。**」 —— 来自 <code>content.hours[4].line</code> |
| 「闭架书库 · 夜间自助取书」白卡下 | 「您听见了吗？柜门后有东西在翻书。若在此处再翻一次这一页，它会抬起头。」（<code>.puzzle-whisper</code>） |
| 页脚以下「校样批注」纸末尾 | 「**我在对面等您。**」（<code>.editorial-whisper</code>） |
| 「本馆数据」统计口径下方 | 「数字数到这里就停了。楼梯没有。若您在楼梯半途把这一页再翻一次，会走进夹层。」（<code>.stats-whisper</code>） |
| 「联系我们」的电话号码下方 | 「总机在夜里不挂线。**我在听筒里等您。**——把这一页再拨一次，就是通路。」（<code>.contact-whisper</code>） |

### 位面之间不再相连（独立小故事）

**2026-12-17 晚确认：位面各自独立，不再互相传送到下一位面。** 原先五个跨位面门全部拆掉：0位读者→对页馆、对页馆→食书层、食书层→0位读者、总机→夹层、夹层→食书层。主位面里不再有 <code>data-next-world</code>；唯一保留的是 <strong>零位内部</strong> 装订室→留灯处的 <code>data-next-world="zero-light"</code>（同属 0 位读者）。

- 对页馆、食书层现已各有自己的数字逃出题：点「回头看看」/ 翻到第 7 页后出现数字门，答对才显示本篇结局与回馆链接（见下两节）。总机拨 0 二十次后出现本篇收束；总机不设逃出题，随时可挂断回馆，另有两个**内部**子页邀请（见总机节）。
- 0 位读者答对 38 后显示「您不是第 0 位。您只是从前面的三十七位里，被漏掉的那一位。本馆仍然把您算作 0。可您已经把自己数过了。」；夹层答对 35 后显示「门开了。后面仍是一段下行的楼梯，只是这一次，您知道它有多少级了。它不通向别处。」两页解后才显示回馆链接。
- 主线五个主页入口保持不变。位面之间不再有「下一站」；想换位面只能回主页，从主页对应的邀请重新进入。
- 重入重新上锁仍保留：从主页入口再次进入零位、夹层、食书层或对页馆时清掉该题的 awake/solved（零位另有 named），必须重答；内部子页往返不清。

### 夜巡路线：让入口找得到

主页导航新增「夜巡路线」，对应 FAQ 与联系我们之间的馆内夹页 <code>#night-route</code>：以值班员便笺的口吻列出五处入口的位置、那句邀请和「让那句话留在眼前，再把同一页翻一次」。五个地点名是到对应触发段的锚点链接；点击后由 app.js 滚到视口中段（不写 hash、不动顶层 URL），刷新才真正进门。它不是 HUD、不是浮层、不是计数提示。

## 总机（已扩写 · 无逃出题、两个子页）

**主线**：`planes/echo.html`。点「拨 0」从原来的 9 句扩到 **20 句**，多了 1998 年最后值班员、总机室在四楼而本馆只有三层、借声与回声、四册满册/五盏灯/空椅子、夹层每下一级一秒、对页先开口、食书层只剩「回」没咽等线索与世界观；最后一句仍为「现在，换您听我说。」。完成后 #echoDoor 为本篇收束（不是跨位面门），`#dial` 禁用。同标签刷新保留听完状态（sessionStorage `linlan-echo-called`），「挂断」清掉它并恢复第一声嘟——。

- **不设逃出题**：没有输入框、没有答题门、没有锁回馆；`a.backlink[data-return]` 始终可点。挂断只是清空通话、可重新拨。
- **两个子页**（完成 20 句后出现邀请，仍是「把这一页再拨一次」的刷新门，`data-inplane-world` 指向内部 view，不是新位面）：
  - `echo-wire.html` **四楼配线槽**（view `echo-wire`）：墙上线路牌红线→零点、白线→闭架书库、绿线→对页、灰线→第三层半、黑线→本线；1998 检修单与值班员世界观。
  - `echo-listen.html` **慢半拍听音室**（view `echo-listen`）：四段听音记录（四楼、数椅子的人、对页／食书层、借声的手）＋换台簿（转述其它关卡线索）。
- 两个子页底：`data-echo-back` 回总机（保留听完状态），`data-return` 直接挂断回馆（设 `linlan-returned`、清 `linlan-echo-called`）。**电话随时可以挂断。**
- 新增图：`planes/img/echo-listen.jpg`（522 tokens）、`planes/img/echo-wire.jpg`（519 tokens），1536×1024，raw 在 `planes/img/raw/`。
- 验收 `tools/verify_echo_story.py`：25 / 25（总机扩写当时；当前全套计数见文末）。

## 0 位读者内页（已实装 · 信息题样题）

**出口题**：「请问，您是第几位？」（零点放行口）。**唯一答案 38**。  
解出前不显示自洽结局 <code>#zeroDoor</code> 与回馆链接（<code>#returnWrap hidden</code>）；即使去点别的，也只会被带回同一道题。

**前置**：点「登记入室」7 次（<code>localStorage.linlan-zero-awake=1</code>，变成红 0；旧「您的位置是第 0 位」已删）＋交一个非空名字，2.8 秒后文案落到「名字有效：0 个字」（<code>linlan-zero-named=1</code>）。两者都完成后才出现零点放行口（<code>#zeroGate</code>）。

**四间内页**（全部在 iframe 里换，顶层 URL 不变；靠「邀请句进入视口中段 → 顶栏刷新」进入，没有可点击的门签）：

| 内页 / view id | 怎么进 | 原始线索（正文原句，图与 alt 等值） | 生图 |
|---|---|---|---|
| **空椅间** <code>zero-seat</code> | 7 次登记后，<code>#seatInvite</code> 入带：0 号座位旁「把这一页再翻一次，望一眼椅背。」 | D：「0 号椅不挂灯、不入册。坐着它的，就是正在读这句话的人。」 | <code>zero-seat.jpg</code>：冷顶灯下的空木椅（氛围） |
| **装订室** <code>zero-bind</code> | 7 次登记后，<code>#bindInvite</code> 入带：「把这一页再翻一次，走近那面书架。」 | B：架上只列满册，数过去四册；A：「每册连封皮共九页。封皮无字，不算读者；余下每页，是一位。」 | <code>zero-binding.jpg</code>：灯下恰好四册布面登记册（载线索） |
| **留灯处** <code>zero-light</code> | 仅从装订室的「未装订的，在留灯处……把这一页再翻一次」<code>[data-next-world=zero-light]</code> 入带刷新 | C：「已装订的册不点灯。未及装订的读者，一人一盏灯；灯亮，即人在。」亮着五盏 | <code>zero-light.jpg</code>：灯架上恰好五盏亮灯（载线索） |
| **归零处** <code>zero-zero</code> | 交名落到 0 个字后，<code>#nameInvite</code> 入带：「把这一页再翻一次，去看那间只收字的屋子。」 | E：「归零不是没有人：名字归零，页仍是那一位，灯仍是那一位。姓名栏的原字数不作数。」 | <code>zero-zero.jpg</code>：满屉空白姓名签（氛围） |

**派生链**：9−1＝8 位／满册 → ×4 册＝32 位已装订 → ＋5 盏＝37 位（灯只属未装订者）→ 0 号椅上的您既不挂灯也不入册 → 37＋1＝**38**。  
**判分**：<code>#gateAnswer</code> 是 <code>type="number" inputmode="numeric"</code> 数字输入框（最小 0、最大 999、步进 1），填 **38**；不再用自由文本或选项。后台校验 <code>assets/js/zero-puzzle.js</code> 仍归一全角/中文「三十八」等容错写法。错答（含空答）只显示「查无此位。」，可无限重试；答对显示「第三十八位。前三十七位，都算。」→ 显示自洽结局 <code>#zeroDoor</code> 与回馆链接；不再去对页馆。答对状态 <code>linlan-zero-solved=1</code> 在本次停留内刷新仍显示已解；但**从主页 00:00 再次进入零位时，外壳按 <code>progressKeys</code> 清掉 awake/named/solved，重新上锁**。  
**返回**：四个子页底部只有 <code>data-room-back</code>「沿原页边回去」→ <code>zero.html</code>（清除 rift、不置 <code>linlan-returned</code>）；不设回主页链接。回到 zero 时 awake/named/solved 从 localStorage 恢复。  
**新代码**：<code>planes/zero-room.css</code>、<code>zero-room.js</code>、<code>plane-door.js</code>（扩展为多个候选，取最接近视口中带者；<code>data-leaving</code> 后不再上膛）、<code>assets/js/zero-puzzle.js</code>；<code>index.html</code> 的 VIEWS 增加四个 zero-* view；<code>zero.html</code> 内联重写。  
**注**：0 位读者是首题；夹层、食书层、对页馆的数字题均已实装（见下）；总机按用户决定不设逃出题，改为一篇长对话与两个子页。跨位面下一站已拆。


## 夹层内页（已实装 · 第二道逃出信息题）

**出口题**：朝下的门只问「**到门前，左手扶了多久？**」。**唯一答案：35（秒）**。用数字输入框填；不是选项、不是自由文本。

（原先草稿的「您该走哪一边？／右手边」因用户担忧自由文本错字出不去、选项可被枚举，已改成数字题。半级平台线索也随之改为「门的锁只认一个数：到门前，左手扶栏的秒数。」）  
「再上一级」到 24 级后，<code>#stairGate</code> 出现；旧邀请已拆，<code>#stairDoor</code> 现在只是答对后才显示的自洽结局；<code>#stairBack</code> 回馆链接在答对前隐藏。答题状态 <code>linlan-stair-awake / linlan-stair-solved</code> 持久。

**四间内页**（都用同一个 iframe 外壳；邀请入带 → 刷新，没有可点击门签；底部 <code>data-stair-back</code> 只回 stair.html，不置 linlan-returned）：

| 内页 / view id | 怎么进（24 级后出现） | 原始线索（正文/alt） | 生图 |
|---|---|---|---|
| **刻度阶** <code>stair-gauge</code> | 平面图下的 <code>#gaugeInvite</code>：「把这一页再翻一次，去数一数那多出来的一级。」 | 「向下的每一跑，仍是十八级：十七级，加转角那一级。末级，即下一平台。」 | <code>stair-gauge.jpg</code>：台阶边尺形刻痕 |
| **半级平台** <code>stair-landing</code> | 台阶段下的 <code>#landingInvite</code>：「把这一页再翻一次，在那一级上站一会儿。」 | 「由 24 级向下到门，共四跑。门的锁只认一个数：到门前，左手扶栏的秒数。」 | <code>stair-landing.jpg</code>：矮门与门框刻痕 |
| **七秒灯罩** <code>stair-lamp</code> | 「夹层的规矩」灯管下的 <code>#lampInvite</code>：「把这一页再翻一次，抬头看那盏灯。」 | 「灯每 7 秒眨一次；起步时，它刚眨过。每下一级，恰好 1 秒；中途不停。」 | <code>stair-lamp.jpg</code>：旧荧光灯与飞蛾 |
| **掌纹扶手** <code>stair-hand</code> | 同节「您若在楼上」下的 <code>#handInvite</code>：「把这一页再翻一次，摸一摸木头上留下的掌纹。」 | 「起步时，右手扶栏。此后每眨一次灯，扶手换到另一只手。」 | <code>stair-hand.jpg</code>：木扶手上的掌纹 |

**派生链**：一跑 17＋转角 1＝18 级 → ×4 跑＝72 级＝72 秒 → 7、14……70 秒共 10 次眨灯 → 起步右手、每眨换手：左手时段 7–14、21–28、35–42、49–56、63–70，共 5×7＝**35 秒** → 答案 **35**。  
**判分**：<code>#stairGateAnswer</code> 是 <code>type="number" inputmode="numeric"</code> 数字框（最小 0、最大 999、步进 1），填 **35**；没有选项、没有自由文本。后台校验 <code>assets/js/stair-puzzle.js</code> 唯一答案 35（仍容错全角/「35秒」/中文三十五）。错答（如 34）只显示「门没有动。」；答对显示「三十五秒。门从最后扶栏的那一侧，让开了。」→ 显示自洽结局与回馆链接；不再去食书层。**从主页入口重入时，<code>progressKeys</code> 清掉 awake/solved，夹层重置为 17 级重新上锁**。  
**代码**：<code>stair-room.css / stair-room.js</code>（共享）、<code>assets/js/stair-puzzle.js</code>、<code>index.html</code> VIEWS 增加四个 stair-*；<code>stair.html</code> 重写 inline（步骤持久、四个 <code>data-inplane-world</code> 邀请、gate）。  
**生图**：四张共 1905 tokens（493+467+480+465）；精确数字只在正文与 alt，图只画场景。详见 docs/art.md。

## 食书层内页（已实装 · 数字题：11）

**出口题**：「第一口，几画？」**唯一答案 11**（它第一口咽下的字是「啃」：口 3 + 肯 8 = 止 4 + 月 4）。数字框，无选项、无自由文本。

**流程**：初始封面无门无邀请、无回馆链接可用；翻书至第 7 页（『回』字还在）时写入 <code>linlan-flesh-awake=1</code>，显示门与四个 <code>data-inplane-world</code> 邀请。错误/空答只回「它还在嚼。」；答对写入 <code>linlan-flesh-solved=1</code>，显示「十一画。它第一口咽下的，是「啃」。」，隐藏表单与邀请，显示自洽结局 <code>#fleshDoor</code>、回馆 <code>#fleshBack</code> 与 <code>#climbBack</code>。本次停留的刷新保持 awake/solved；从主页重入由 <code>RIFTS.flesh.progressKeys=['linlan-flesh-awake','linlan-flesh-solved']</code> 清空重置。

| 子页 / view | 线索（正文） | 生图 |
|---|---|---|
| **咬痕廊** <code>flesh-bite</code> | 残字都缺左半边，缺口同形——一个「口」；它只吃有口的东西 | <code>flesh-bite.jpg</code>：湿腐书脊左侧同形圆弧缺口（氛围） |
| **反刍盆** <code>flesh-pan</code> | 盆底四枚吐出的右半片：**交、今、肯、爵** | <code>flesh-pan.jpg</code>：搪瓷盆、湿纸团、牙印 |
| **听胃管** <code>flesh-tube</code> | 第一口回音读若 **kěn** | <code>flesh-tube.jpg</code>：铜听筒接入齿状墙缝 |
| **缝字台** <code>flesh-sew</code> | 只吞左形右声的字；旧识字抄页：**口三画，止四画，月四画** | <code>flesh-sew.jpg</code>：粗线缝书脊的装订台 |

**派生链**：四枚右半片 交、今、肯、爵，各补回被吃掉的「口」→ 咬、吟、啃、嚼；听胃管的 kěn 选出「啃」；口 3 画 + 肯 8 画（止 4 + 月 4）＝ **11**。  
**代码/验收**：<code>planes/flesh.html</code>、<code>flesh-puzzle.js</code>、四个子页、<code>flesh-room.css/js</code>；<code>tools/verify_flesh_puzzle.py</code> **46 / 46**。

## 对页馆内页（已实装 · 数字题：3 号椅）

**出口题**：「回望您的那一位，坐的是几号椅？」（椅子从靠门一端编号 1–4）**唯一答案 3**。

**流程**：初始回馆锁着、门与邀请隐藏。首次点「回头看看」写入 <code>linlan-mirror-awake=1</code>，显示门与四个 <code>data-inplane-world</code> 邀请；旧互动（眨眼、feed、读数等）保留。错答/空答只回「她还在看您。」；答对填 3 显示「第三号。回望您的，是校对。」，写入 <code>linlan-mirror-solved=1</code>，隐藏表单与邀请，显示自洽结局 <code>#mirrorDoor</code> 与唯一回馆链接 <code>#mirrorBack</code>。主页重入由 <code>RIFTS.mirror.progressKeys=['linlan-mirror-awake','linlan-mirror-solved']</code> 清空重置。

| 子页 / view | 线索（正文） | 生图 |
|---|---|---|
| **反座厅** <code>mirror-seats</code> | 镜中左右与实际相反；**镜中编辑紧挨在装订的左边** → 实际装订紧挨在编辑左边 | <code>mirror-seats.jpg</code>：镜厅、四空椅与镜像 |
| **装订台** <code>mirror-bind</code> | 实际：**装订在编目左边** | <code>mirror-bind.jpg</code>：压书板、线轴、骨刀 |
| **红笔校样间** <code>mirror-proof</code> | 实际：**校对不坐两端，且与编目相邻**；只有校对的笔是红的 | <code>mirror-proof.jpg</code>：台灯下红圈校样与红笔 |
| **对瞳室** <code>mirror-pupil</code> | **回望您的那一位，手边搁着一支红笔** | <code>mirror-pupil.jpg</code>：镜中瞳孔、台面红钢笔 |

**派生链**：约束唯一排出实际座次 ①装订、②编辑、③校对、④编目；红笔只属校对 → 回望您的是校对 → 坐 **3 号椅**。  
**代码/验收**：<code>planes/mirror.html</code>、<code>mirror-puzzle.js</code>、四个子页、<code>mirror-room.css/js</code>；<code>tools/verify_mirror_puzzle.py</code> **46 / 46**。

## 主页的「缺失」与阅览痕迹

- 页尾「阅览痕迹」不再显示「x / 5」「x / 3」「五格」：只显示**已经留在您浏览器里的字**，听过的回声按名字列出，没有数字总数。
- 第一次集齐五版后约 1.5 秒，仍会有一枚字迹淡成 □：<code>traceStatus</code> 里只说「它没有看见您」「缺了一角」；不再弹 toast。刷新或翻回那一版可补回。只发生一次（<code>linlan-erasure-done</code>）。
- 从位面返回（<code>linlan-returned=1</code>）主页面时，再淡一枚；若回来时正好集齐第五版，就消耗同一次标记，不短时间再叠第二次。
- <code>traceStatus</code> 在页尾面板里，滚动可见；它不悬浮。
- 存储键：<code>linlan-edition / linlan-seen / linlan-heard / linlan-erasure-done / linlan-zero-visits / linlan-mirror-visits</code>（localStorage）；<code>linlan-view / linlan-rift / linlan-returned</code>（sessionStorage）。0 位读者谜题另有 <code>linlan-zero-awake / linlan-zero-named / linlan-zero-solved</code>（localStorage）。

## 全部拿掉的提示与悬浮物

从 v3 起**不存在**的元素 id / 类：<code>#riftHint</code>、<code>#traceToast</code>、<code>#soundHint</code>、<code>.sound-dock</code>、<code>.hint-drawer</code>、<code>#hintList</code>、<code>#progressBar</code>。  
<code>content.hints</code>（旧 12 条提示）整个删除。<code>content.faqs</code> 从 10 条减为 8 条（删掉了直接解释版次轮换和闭馆音乐的两条）。  
声音开关 <code>#soundToggle</code> 移到报头顶栏的 <code>.topline-sound</code>（正常文档流），默认关掉才写 <code>linlan-sound=off</code>；没有「点击页面任意处，声音即开」提示。

**自报家门的话也删/改了**：不再出现「共 5 版」「五个版次」「五声」「四位取书码」「四组」「全文 12 条」「三处」等。相关替换暗喻：
- 校样批注：「五个版，五个字。」→「**字在眉头。**」；「每一版，只取头条眉心上的一字。」；「跟着声音的先后走，把那些字领回一句话里。它会告诉你，还缺哪一声。」
- 页尾附言：「本期共五个版次，每刷新一次依次换一版。」→「**这一页不止一张。重新推门，纸会换。**」
- 首页版次只写「第 n 版」，不写总数；书本 lede 改「数种」。
- 闭馆音乐/值班铃文案去数量词；音阶/状态文字只说「正在播放…」「播放完毕。」（仍保留《馆员内务手册》对照表与音阶 legend）
- 值班铃及闭馆音乐的手册说明改为「一组读完，是一个数字；铃声停处，下一组开始。」等。

## 位面主题（与 v2 相同，未改恐怖强度）

- **0 位读者**：黑白、巨 0、空椅生图、登记永远 0、名字归零；7 次后红 0 呼吸，开放四个内页；答出 38 才出现「对面的灯」。存在 / 数字 / 被抹平。
- **食书层**：深红、旧闭架图红调、湿纸、7 页身体恐怖书页。血肉 / 身体。
- **对页馆**：黑绿、扫描线、眼睛生图与瞳孔跟随；读本机 seen / heard / edition；「回头看看」「眨一下眼」和「此刻」feed。镜像 / 被注视。
- **总机**：墨蓝/琥珀、老电话交换台剧照、内线 0000；点「拨 0」逐句接通，对方是回声 / 鬼声。声音 / 回声。
- **夹层**：昏黄偏绿、无尽旧楼梯剧照、楼层平面图上多出来的 0.5 层；「再上一级」把台阶数从 17 点至 24。空间 / 阈限。
- 五页 <code>plane-door.js</code> 只负责**同篇**子页邀请（<code>data-inplane-world</code>）与 <code>data-leaving</code> 停上膛；跨位面下一站全部拆除。回馆链接为 <code>../home.html</code>（不是 index.html）。

## 已验证（最新数字）

- <code>tests/*.test.mjs</code>：53 / 53（content 13 + audio 12 + rift 8 + zero-puzzle 4 + stair-puzzle 3 + echo-story 2 + flesh-puzzle 7 + mirror-puzzle 4；四道数字题 38 / 35 / 11 / 3 全落地）。
- <code>tools/verify_ui.py</code>：49 / 49（直接跑 home.html；含旧交互、声音、取书、结局、手机）。
- <code>tools/verify_v2.py</code>：75 / 75（直接跑 home.html 与五页；位置、抹除、没有浮窗、2741 仍可解；新食书/对页门）。
- <code>tools/verify_shell.py</code>：62 / 62（独立小故事 + 总机扩写 + 新食书/对页门：主页 5 版、夜巡路线五锚点、00:00→零位、本馆数据→夹层、联系我们→总机、新食书/对页初始锁着→solved shortcut 回馆抹痕、各页回馆、URL 恒定、手机、file://）。
- <code>tools/verify_echo_story.py</code>：25 / 25。
- <code>tools/verify_flesh_puzzle.py</code>：**46 / 46**（第 7 页→数字门→错答重试→四子页线索/生图→答对 11→自洽结局→回馆→重入清进度→四子页手机 390）。
- <code>tools/verify_mirror_puzzle.py</code>：**46 / 46**（回头→数字门→错答重试→四子页线索/生图→答对 3→自洽结局→回馆→重入清进度→四子页手机 390）。
- <code>tools/verify_zero_puzzle.py</code>：33 / 33（0 位读者谜题完整：七次登记→两邀请→空椅间→装订室→留灯处→归零处→交名 → 错答 37 → 答对 38 → solved → 自洽结局、不上膛 mirror → 回馆；全部在 iframe 内，顶层 URL 不变；4 子页手机 390 无溢出；无 pageerror/console error/≥400）。
- <code>tools/verify_stair_puzzle.py</code>：34 / 34（夹层：七次爬升→24级/gate→四邀请→刻度阶→半级平台→七秒灯罩→掌纹扶手→错答 34 → 门没有动。→答对数字 35 →solved→自洽结局、不上膛 flesh→回馆；URL 恒定；4 子页 390 无溢出；无 pageerror/console error/≥400）。
- <code>tools/verify_widths.py</code>：7 档无横向溢出。
