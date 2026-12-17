# 食书层 / 对页馆 数字谜题 · 并行制作规格（已由用户确认构思）

2026-12-17 夜。用户确认：食书层《第一口，几画？》答案 **11**；对页馆《回望的座位》答案 **3 号椅**。给两个不同子代理并行制作；可多开子代理加速。**最终统一验收由 lead 执行**；各子代理只做自己负责的文件并跑针对性检查。

## 一、共同硬规矩

- 每个位面是独立小故事：不再有跨位面下一站，无 `data-next-world`。答对只显示本篇自洽结局与本馆回馆链接。
- **唯一数字答案，数字输入框**（`type="number" inputmode="numeric" min="0" max="999" step="1"`）；没有选项、没有自由文本。错答/空答只回一句冷话，可无限重试，不提示错在哪里。
- 子页入口仍然只能靠「邀请句进入视口中段 → 玩家刷新」——用 `data-inplane-world="view-id"`，共享 `plane-door.js`。回子页链接只负责回该位面。无 HUD、浮窗、toast、进度条、提示按钮。
- 解前回馆链接锁着（隐藏）；解对后才显示结局与回馆链接。回馆继续 `data-return` + `linlan-returned='1'` + 移除 `linlan-rift`；点击回馆/回前页前设 `document.body.dataset.leaving='1'` 防同帧重新上膛。
- 从主页入口再次进入该位面时由 lead 在 `rift.js` 的 `progressKeys` 清空进度（**子代理不要改 index.html / rift.js / README / docs/planes.md / docs/verification.md / docs/art.md / 其他位面文件**）。内部子页往返不清。
- 复用既有文字调性：短句，克制，不正常得安静；不要二次解释谜底在正文/prompt 里泄露；别把答案或中间量写进解前正文。图片只做氛围与图注，精确线索一律在 HTML 文本中；不依赖图上的可读文字/计数。
- 不要改主页（已封版）、不要改 0 位读者/夹层/总机，不要动 `docs/puzzle-brief-flesh-mirror.md` 及别的代理的文件。
- 样式：沿用各子页同目录的 room CSS/JS 模式（可参考 `planes/zero-room.css`、`zero-room.js`、`zero-seat.html`、`stair-room.css` 的版式、回链接、postMessage view/title 做法）。不引用外网资源/字体。`[hidden] { display:none !important; }` 必须在 CSS 里，别让 .backlink 的 display 盖掉 hidden。
- 新增/改动逻辑请配纯逻辑模块与单测（见每个任务）；Edge 统一验收由 lead 做。图片源文件 1536×1024，后压成 1536 宽 JPEG q82，原件在 `planes/img/raw/`。

## 二、食书层《第一口，几画？》

**题面**：「它第一口咽下去的那个字，一共有几画？」 **唯一答案 11**（啃 = 口3 + 肯8 = 止4+月4）。错答：「它还在嚼。」 答对：「十一画。它第一口咽下的，是「啃」。」

### 子页、view id、文件（flesh-rooms 负责子页；flesh-art 负责图）
| 子页 | 文件 | view | 必须给出的线索（文字） |
|---|---|---|---|
| 咬痕廊 | `planes/flesh-bite.html` | `flesh-bite` | 残字都缺左半边，缺口同形——一个「口」；「它只吃有口的东西」之类的观察。 |
| 反刍盆 | `planes/flesh-pan.html` | `flesh-pan` | 盆底露出四枚吐出的右半片：**交、今、肯、爵**（必须清楚可读）。 |
| 听胃管 | `planes/flesh-tube.html` | `flesh-tube` | 第一口回音读若 **kěn**。 |
| 缝字台 | `planes/flesh-sew.html` | `flesh-sew` | 只吞左形右声的字（左形旁、右声旁）；旧识字抄页给：**口三画，止四画，月四画**。 |

- 四页各配一张新图：`planes/img/flesh-bite.jpg`、`flesh-pan.jpg`、`flesh-tube.jpg`、`flesh-sew.jpg`，1536×1024；HTML 用 `img/` 相对路径、`width="1536" height="1024"`、准确 alt/figcaption。
- 四页共享 `planes/flesh-room.css` 与 `planes/flesh-room.js`。`<body data-plane="flesh" data-flesh-room="bite|pan|tube|sew">`；flesh-room.js 照 zero-room.js：postMessage view = `flesh-`+data-flesh-room、title；`[data-flesh-back] href="flesh.html"` 回食书层（设置 data-leaving 并移除 rift）。子页 **不要** 有回主页链接（和 zero/stair 子页一致）。
- 解前正文（flesh.html 与 4 子页）不能出现答案数字/答案字：不得写「11」「十一」「啃」（用作人物/动词也不行；意会式避开，例如「嚼」可写但不要连成答案）。也不写中间量 8+3=11 的成品。

### 主线 flesh.html（flesh-core 负责）
- 保留原 7 页书文、所有原互动与视觉；第 7 页文字保持「『回』这个字还在。它还没有被嚼碎。」。
- 新增状态：`localStorage:'linlan-flesh-awake'='1'`（翻到第 7 页时）与 `'linlan-flesh-solved'='1'`（答对时）。lead 将把这两项加入 RIFTS.flesh.progressKeys（从主页重进清空）。
- **必须的 DOM ids**：
  - 门：`#fleshGate`（hidden；`#fleshGateTitle` 文本「第一口，几画？」；`#fleshGateForm` 内含 `#fleshGateAnswer` 数字输入框，placeholder 可「画数」；`#fleshGateOut` aria-live）。
  - 结局：`#fleshDoor`（保留 id，改成解后自洽结局，**无 data-next-world**，默认 hidden；原旧邀请文案不再用）。
  - 回馆：现有 `#climbBack` 与底部 `.backlink[data-return]`；给底部链接加 `id="fleshBack"`。两者解前 hidden；答对后可见（可点击回馆）。注意 `#climbBack` 以前第 7 页就显示——现在改为解对后才显示。
  - 4 个同篇邀请：`#biteInvite` (`data-inplane-world="flesh-bite"`)、`#panInvite` (`flesh-pan`)、`#tubeInvite` (`flesh-tube`)、`#sewInvite` (`flesh-sew`)，class `flesh-invite`，默认 hidden。建议文案：「书脊上的齿痕都朝这一边。把这一页再翻一次，去咬痕廊看看。」等，各自说清地点名与「把这一页再翻一次」。
  - 增加 `[hidden]{display:none!important}`。
- 行为：
  - 初始/未 awake：封面，无门无邀请，回馆链接与 #climbBack 都隐藏。第 7 次点 #nextPage 后：awake=1，出现门与 4 邀请；#nextPage 隐藏；**不**显示 #fleshDoor/#climbBack/#fleshBack。
  - 第 7 页后刷新（awake=1、solved!=1）：页面应直接呈现第 7 页文本、门、4邀请与可重试表单；不要求再翻一遍。答题错误后原地停留。
  - 错答/空答：`#fleshGateOut` = 「它还在嚼。」；可重试，不显示答案/不放行。
  - 答对 11：solved=1；`#fleshGateForm` hidden；`#fleshGateOut` = 「十一画。它第一口咽下的，是「啃」。」；invites & 门表单隐藏；`#fleshDoor` 自洽结局可见，`#climbBack` 与 `#fleshBack` 可见。结局建议收束：它把「回」留给您，不是咬不动，是想让您自己回去。无跨位面。
  - 刷新（awake+solved）：直接呈现已解状态：成功文案、结局、回馆链接可见；表单与邀请隐藏。
- 纯逻辑模块 `assets/js/flesh-puzzle.js`：UMD/CJS（参考 stair-puzzle.js），`root.LINLAN_FLESH`，导出 `ANSWER='11'`、`normalizeAnswer`（可接受 whitespace/全角等；number 框用）、`isCorrect`。`tests/flesh-puzzle.test.mjs` 至少测正确/错误/归一化、并可读源码断言数字输入框、无选项、答案未在题前泄出、ids/data-inplane-world、无 data-next-world、回馆 lock。只跑 `node --test tests/flesh-puzzle.test.mjs`。
- 你只可写：`planes/flesh.html`、`assets/js/flesh-puzzle.js`、`tests/flesh-puzzle.test.mjs`（可加 `tools/verify_flesh_puzzle.py` 给 lead 参考，可选）。不写 images/room/CSS/共享文件。
- 依赖：lead 会把 4 个 subview id 加进 index.html VIEWS；子代理测试不依赖。

## 三、对页馆《回望的座位》

**题面**：「回望您的那一位，坐的是几号椅？」（四把椅子从靠门一端往镜里编号 1–4。） **唯一答案 3**。错答：「她还在看您。」 答对：「第三号。回望您的，是校对。」

### 子页、view id、文件（mirror-rooms 负责子页；mirror-art 负责图）
| 子页 | 文件 | view | 必须给出的线索（文字） |
|---|---|---|---|
| 反座厅 | `planes/mirror-seats.html` | `mirror-seats` | 镜中看到的左右与实际相反；**镜中编辑紧挨在装订的左边**（⇒ 实际装订紧挨在编辑左边）。说明四把空椅排成一线即可。 |
| 装订台 | `planes/mirror-bind.html` | `mirror-bind` | 实际座位上：**装订在编目左边**。 |
| 红笔校样间 | `planes/mirror-proof.html` | `mirror-proof` | 实际座位上：**校对不坐两端，且与编目相邻**；并交代**只有校对的笔是红的**。 |
| 对瞳室 | `planes/mirror-pupil.html` | `mirror-pupil` | **回望您的那一位，手边搁着一支红笔。** |

- 四页各配一张新图：`planes/img/mirror-seats.jpg`、`mirror-bind.jpg`、`mirror-proof.jpg`、`mirror-pupil.jpg`，1536×1024。HTML `img/` 相对路径、width/height、准确 alt/figcaption。
- 四页共享 `planes/mirror-room.css`、`mirror-room.js`。`<body data-plane="mirror" data-mirror-room="seats|bind|proof|pupil">`；postMessage view=`mirror-`+room、title；`[data-mirror-back] href="mirror.html"` 回对页馆；不要回主页链接。
- 解前正文（mirror.html 与4子页）不得出现答案（「3号」「三号」「第三号」「第三把」等）或明说「校对坐第三」；也不得把排好序的最终座次表当作正文展示。线索只能让玩家自行排出。
- 注意：旧对页馆互动（#blink、#lookBack、feed、眼睛、读数）保留；不要改已有本地痕迹读取逻辑。

### 主线 mirror.html（mirror-core 负责）
- 状态：`localStorage:'linlan-mirror-awake'='1'`（第一次点 #lookBack 后）与 `'linlan-mirror-solved'='1'`（答对后）。lead 把它们加入 RIFTS.mirror.progressKeys。
- **必须的 DOM ids**：
  - 门：`#mirrorGate` hidden；`#mirrorGateTitle` 为「回望您的那一位，坐的是几号椅？」；门旁注「实际座位，从靠门一端数：1、2、3、4。镜里的左右，不算数。」（措辞可调但不改变意思）；`#mirrorGateForm` / `#mirrorGateAnswer`（number inputmode numeric min 0 max 999 step 1，placeholder 可「椅号」）/ `#mirrorGateOut` aria-live。
  - 结局：复用 `#mirrorDoor`（无 data-next-world；解前和新答题前都 hidden；答对后才显示，自洽收束）。
  - 回馆：给原底部 `a.backlink[data-return]` 加 `id="mirrorBack"`，默认 hidden；解对后可见。
  - 邀请：`#mirrorSeatsInvite` data-inplane-world="mirror-seats"；`#mirrorBindInvite`→mirror-bind；`#mirrorProofInvite`→mirror-proof；`#mirrorPupilInvite`→mirror-pupil；class `mirror-invite`，默认 hidden，建议文案含地点名与「把这一页再翻一次」。放在门周围/合适位置。
  - 加 `[hidden]{display:none!important}`。
- 行为：
  - 初始：所有原互动在，回馆链接 hidden、门与邀请 hidden、mirrorDoor hidden。
  - 首次点 #lookBack：设置 awake=1；显示门和 4 邀请（不显示 mirrorDoor、不显示 mirrorBack）；原 #actOut 文案照旧。blink 仍只做原反馈，不触发门。
  - 刷新时 awake=1 solved!=1：直接呈现门、邀请，可重新答；#lookBack 若再点只做原反馈，不破坏门。
  - 错答/空答：#mirrorGateOut = 「她还在看您。」；可重试，不解锁。
  - 答对 3：solved=1；#mirrorGateForm hidden；#mirrorGateOut = 「第三号。回望您的，是校对。」；邀请 & 门表单隐藏；#mirrorDoor 自洽结局可见；#mirrorBack 可见。无跨位面。
  - 刷新（solved）：呈现已解状态，成功文案＋结局＋回馆链接可见，表单和邀请 hidden。
  - 点击回馆/回滚 continue data-return handler，并加 body data-leaving=1。
- 纯逻辑模块 `assets/js/mirror-puzzle.js`：UMD/CJS，`root.LINLAN_MIRROR`，导出 ANSWER='3'、normalizeAnswer、isCorrect。`tests/mirror-puzzle.test.mjs` 单测；只跑 `node --test tests/mirror-puzzle.test.mjs`。
- 你只可写：`planes/mirror.html`、`assets/js/mirror-puzzle.js`、`tests/mirror-puzzle.test.mjs`（可加 `tools/verify_mirror_puzzle.py` 可选）。不要动 images/rooms/共享文件。
- lead 会加 4 subview id 进 index.html VIEWS。

## 四、生图子代理（flesh-art / mirror-art）

- 只写你那一组：目标 JPG + `planes/img/raw/` 原件 PNG、`docs/flesh-art-log.json` 或 `docs/mirror-art-log.json`、可选 `tools/optimize_*_art.py`。**不要**改 HTML/CSS/其他文档/其他组图。不要碰已有 `echo-*`、`zero-*`、`stair-*` 图。
- 用本地生图 API（本地生图 API 的 `/generate/image/generate/<unique-id>`（base 见 `tools/gen_plane_art.py` / 环境），POST `{prompt,size:"1536x1024",quality:"medium",output_format:"png"}`，响应 data[0].url 下载）。成功先生成 PNG，看图确认可用后，用 Pillow 压成 1536×1024 JPEG q82，原 PNG 放 `planes/img/raw/<name>.png`。日志只留 name/ok/usage/bytes/seconds，不写 localhost 地址。
- 四张各 1536×1024；画面**不要人物、不要可读文字/数字/字母/招牌/水印**；精确线索由 HTML 给。以下 prompts 可直接用：
  - **flesh-bite.jpg（咬痕廊）**：写实恐怖电影剧照，横幅。深夜旧图书馆地下走廊，一排排湿软旧书被啃缺了边角：书脊留下深深齿痕与撕碎的纸边，地上散落带咬痕的纸页；每处咬痕都从左边缺去一块。尽头一盏冷白应急灯，空气潮湿，背景沉入黑暗。没有人物，没有文字、数字、字母、水印、卡通，也没有清晰血腥伤口。压抑寂静、发霉纸味，胶片颗粒，浅景深，冷白与暗褐。
  - **flesh-pan.jpg（反刍盆）**：写实暗调静物，横幅。旧木桌上一只搪瓷盆，盆底沉着几片湿透、被嚼皱的纸团和碎纸片，边缘留有牙印；旁边一把旧镊子。昏黄侧光，背景是黑暗的湿书架。没有人物；纸上没有可读文字、数字、字母、水印。恶心而克制，胶片颗粒，浅景深。
  - **flesh-tube.jpg（听胃管）**：写实恐怖暗调，横幅。旧图书馆墙边一张木凳，一根老式黄铜听诊器软管贴在剥落的墙皮上，管身延伸进墙缝；墙缝里隐约可见齿状褶皱与湿亮组织，像墙在呼吸。昏暗黄灯光，没有人物，没有文字、数字、字母、水印。诡异安静，胶片颗粒。
  - **flesh-sew.jpg（缝字台）**：写实暗调，横幅。旧图书馆装订台，暖红台灯下摊开一本湿软旧书，书脊被粗线重新缝过；桌上有骨刀、锥子、线轴、铜色字钉与散开的纸页，背景书架沉入黑暗。没有人物，没有可读文字、数字、字母、水印。旧手工艺感与隐约肉身质感，克制，胶片颗粒。
  - **mirror-seats.jpg（反座厅）**：写实心理恐怖暗调，横幅。旧图书馆一间狭长镜厅：一整面高大的旧镜正对四把空着的旧木椅，镜中映出它们反向的倒影；冷蓝月光与一盏暖黄壁灯，暗红地毯。没有人物，没有可读文字、数字、字母、水印。被注视的安静不安，胶片颗粒，浅景深。
  - **mirror-bind.jpg（装订台）**：写实暗调，横幅。旧图书馆装订工位：深色木桌上厚重的旧书夹在木制压书架里，线轴、骨刀、剪子、粗线；暗红台灯，冷蓝阴影。冷清，像有人刚离开。没有人物，没有可读文字、数字、字母、水印。
  - **mirror-proof.jpg（红笔校样间）**：写实暗调，横幅。旧编辑部校样间，昏暗台灯下一叠长条校样纸，满是用红笔圈出的记号与勾线，红笔搁在纸边，旁边一杯冷茶；书架隐在暗处。没有人物；纸上没有可辨认文字、数字或字母，只有抽象的红色批注痕迹；无水印，胶片颗粒，浅景深。
  - **mirror-pupil.jpg（对瞳室）**：极暗的对页馆小室，一面旧镜里一只巨大而清醒的瞳孔正望着外面，眼白反射一点冷光；镜前台面上放着一支红色钢笔与一小叠空白校样纸；没有人物身体，没有可读文字、数字、字母、水印。克制心理恐怖，胶片颗粒，浅景深。
- 完成后在最终消息列明文件名、尺寸、字节、用量、是否目视确认。

## 五、lead 的集成（子代理不要做）

- index.html VIEWS 加入 `flesh-bite/pan/tube/sew`、`mirror-seats/bind/proof/pupil`。
- rift.js progressKeys 加 flesh 与 mirror 的 awake/solved（从主页重入清空）；更新 rift 单测。
- 统一 Edge 测试：新写/更新 `tools/verify_flesh_puzzle.py`、`tools/verify_mirror_puzzle.py`、更新 verify_shell / 旧回归；跑最终全套；修集成问题。
- 文档、README、art 记录、打包（v1.9.0）与 timeline。
