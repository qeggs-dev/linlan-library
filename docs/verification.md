> **最新**：文末「夹层逃出信息题（已实装）」「0 位读者逃出信息题（已实装）」为当前状态；更早数字是历史记录。

# 验证记录

日期：2026-12-17（验收前）。全部在本地静态预览 <code>http://127.0.0.1:4173/</code> 上做。

## 单测

~~~powershell
cd linlan-library
node --test --test-isolation=none "tests/*.test.mjs"
~~~

**23 / 23 pass** — content 11 条、audio 12 条。

- content：五版唯一刊头字；第 4 版的唱名表/四组规则；音序 3-1-5-2-4 → 请听值班铃；摩斯可逆；全角数字；轮换；五版差异（头条、书单、日志）；四项统计 0；2741 不在解锁前可见内容 / 索引里；搜索。
- audio：Node 导入安全；摩斯精确；音序；默认开、只有关闭写 <code>linlan-sound=off</code>；unlock 与淡入幂等；三条 play* 的调度与完成；stopAll；关声停止并持久；状态事件。

## 浏览器交互验收

工具：Playwright（headless Edge），1440×900 桌面 + 390×844 手机。  
脚本：<code>tools/verify_ui.py</code>。完整逐项结果：<code>docs/verification-report.json</code>（49 checks，49 ok）。

**49 / 49 pass**，覆盖：

| 组 | 内容 |
|---|---|
| 版次 | 新浏览器 localStorage 清空后：连续刷新看到 1→2→3→4→5→1；强制五版各不相同；五版 headline 首字=听/班/请/铃/值；每版 1 个 h1；书单/公告/值班日志各不同；桌面无横向溢出 |
| 搜索 | 搜「临岚风物志」出馆藏结果且脚注「本次检索未被记录」；无结果有文；可关闭 |
| FAQ | details 可展开 |
| 意见箱 | 投入后回执包含「不再开启」「不会阅读」，textarea 清空 |
| 时钟 | 滚动 7 步读到 21:00、21:10、22:00、23:00、00:00、03:00、04:00；7 个点；最后一步 is-active |
| 声音 | DEBUG 的 closingNumbers=[3,1,5,2,4]，bellCode=2741，bellGroups=..---/--.../....-/ .----；默认 enabled；音阶/闭馆音乐/值班铃逐条开始并完成（等待 3.36s/5.4s/10.94s）；mute → isEnabled false + aria-pressed false + localStorage off；静音时点播放提示「声音已关闭」；恢复后 remove off；首次手势后 hint hidden |
| 取书码 | 未输入时 receipt 隐藏；错码 2740、1958 都只回「取书码不正确。」不回执；正确 2741 → 状态正确、receipt 可见、柜号 2741 |
| 结局 | dialog 打开；12 条 ending-rule + 附则 + 04:01 值班日志补记；可关闭 |
| 完整性 | 无重复 id；所有 # 锚点可达；无 pageerror / console error；无 ≥400 响应；滚到底后所有图片 naturalWidth>0 |
| 手机 390 | top 与 10 个滚动位置均 scrollWidth==clientWidth；无 page error |

补充：宽度矩阵 1920 / 1280 / 1024 / 768 / 390 / 360 / 320 七档 × 6 个滚动深度均无横向溢出；<code>file://</code> 直接打开 <code>index.html</code> 也能加载（版次、样式、图片正常；刷新后 1→2 版可切换），记录在 <code>docs/verification-widths.json</code>。

此外：<code>shoot.py</code> 截了 1440 首屏 + 整页；<code>shoot_sections.py</code> 截了 11 个章节桌面/手机视口；<code>shot_night.py</code> 截夜间转场/时间轴/结局；<code>probe.py</code> 检查首屏 DOM 无报错。截图在 <code>screenshots/</code>。

## 边界与已知限制

- 声音的「默认开」是开关状态默认开；浏览器禁止无手势自动出声，所以第一次点击 / 按键 / 滚动后才淡入环境声。页面明确写「点击页面任意处，声音即开」，不假装已自动响。
- 解锁状态不持久：刷新后取书码要重输（符合本站「不记得您」设定，也避免留记录）。
- 版次由 localStorage 的 <code>linlan-edition</code> 顺序推进；<code>?v=1..5</code> 强制版次只供调试。没有后端。
- 没有音频文件；全部 WebAudio 合成。用静音/无音频设备环境验证的是调度和状态，不是听感本身。
- 尚未建立 GitHub 仓库（按用户要求：验收后再考虑）。
- 由于在 workspace-write 沙箱内 Playwright helper 无法启动 Edge，验证脚本用完全访问权限运行；运行时站点本身不需要任何权限。

---

## 二期 · 位面扩建（2026-12-17 中午）

### 单测

<code>node --test --test-isolation=none "tests/*.test.mjs"</code> → **30 / 30 pass**：原 content 11 + audio 12，加 <code>tests/rift.test.mjs</code> 7（位面映射/页面存在、seen/heard 归一化、五版完整条件、抹除纯函数、主页新结构且无 2741 泄露、三页不同主题与回程标记）。

### Playwright 位面专项（<code>tools/verify_v2.py</code> → <code>docs/verification-v2.json</code>）

**64 / 64 pass**，包括：

- 纪要入口链接：点击三个位置链接后平滑滚动到目标中心，分别进入 zero / flesh / mirror；修复了 #puzzle 原仅对齐顶部而落出触发带的问题。
- 位置检测：00:00 时 <code>data-rift-zone=zero</code> 与 <code>sessionStorage.linlan-rift</code>；<code>#puzzle</code> → flesh；<code>#editorialSign</code> → mirror；离开/回顶部即清，提示隐藏，无 console/page error。
- 00:00 真刷新 → 进入 <code>planes/zero.html</code>；点登记 7 次仍是 0 位、awake 状态；写名字 →「查无此人…已归零」；点返回 → 主页 900ms 后一条痕迹被抹（seen 由 [1] 变 []）、toast 与页尾状态显示。
- 取书码区真刷新 → <code>planes/flesh.html</code>；hero 背景确认为 flesh.jpg；翻 7 页到最后一页且 next 隐藏、climbBack 显示；点返回 → 新当前版次加入后抹去一条（seen 留 1）。
- 校样批注（页脚以下）真刷新 → <code>planes/mirror.html</code>；正确读出本机 seen 3/5（含「班」）、heard 包含闭馆音乐与值班铃、lastEdition 第 3 版；计时器走动；瞳孔跟随鼠标；回头/眨眼反馈与 feed 更新；图片加载；点返回 → 版次从 3 到 4，加 4 后抹一条，seen 从 4 变 3。
- 自动抹除：连续强制五版 fill seen=[1..5]，等待 2.4s 后 linlan-seen 变 4、linlan-erasure-done=1、traceStatus 明说「五字线索失效 / 没有看见您」、toast 显示、4 个 is-seen seal；播放完音阶后 heard 记入。
- 三个位面 1440 与 390（4 滚动深度）均无横向溢出、无 pageerror/console error/≥400 响应、每页有 data-return。
- 复审修复断言：同一条声讯播放中重按同一按钮后，新一次仍在播放、播完显示「音阶播放完毕」并记入 heard（修掉旧 Promise 回调用 kind 判重导致的状态错乱）；自动抹除后输入 2741 仍能打开凭条与结局 dialog；纪要链接点击后不带 URL hash、滚回顶部再刷新仍留主页；<code>#riftHint</code> 不带内部主题标签。
- 回归：原 <code>tools/verify_ui.py</code> 仍 **49 / 49**；<code>tools/verify_widths.py</code> 七档宽度矩阵仍全无溢出（file:// 打开时滚动到 00:00 再刷新也能进 zero 页）。

### 二期边界

- 位面触发依赖 sessionStorage（同一标签页刷新）；新标签页里需重新滚到入口再刷新。
- 自动抹除只在第一次集齐五版后发生一次；从位面回来每次可能补刀一条（若回来时正好集齐第五版，回程抹除就消耗这一次标记，不会短时间再叠一次）。被抹版本随机（时间种子），不是固定答案；重新看总能补。
- 3 张新主视觉里 zero 与 mirror 是 AI 生成（共 1106 tokens）；食书层生图调用 HTTP 500，改用已有闭架图片的深红重调（详见 docs/art.md）。
- 没有新增运行时依赖、外部字体或网络请求。


---

## 三期 · 刷新外壳 / 去提示 / 暗喻（2026-12-17 下午）

### 单测

<code>node --test --test-isolation=none "tests/*.test.mjs"</code> → **33 / 33 pass**：content 13（原 11 + 2 条 v3 文案结构）+ audio 12 + rift 8。新增/改断言覆盖：无 hint 数据、无「共 5 版 / 提示抽屉 / 各类浮窗 id」、iframe 外壳存在、暗喻句存在；五页的 RIFTS、五个位置（含 contact / stats）与刷新图 zero→mirror→flesh→zero / echo→stair→flesh。

### 浏览器

| 套件 | 结果 | 运行位置 |
|---|---|---|
| <code>tools/verify_ui.py</code> | **49 / 49** | 直连 <code>home.html</code>，旧交互回归（版次、搜索、时钟、音频、取书、结局、无重复 id、图片、手机 390） |
| <code>tools/verify_v2.py</code> | **67 / 67** | 直连 <code>home.html</code> + 五个位面：位置触发、痕迹抹除、2741 仍可解、无悬浮提示/toast、暗喻句、手机 |
| <code>tools/verify_shell.py</code> | **53 / 53** | 真实入口 <code>/</code>（index iframe）：地址栏恒定、顶栏刷新全流程（五页） |
| <code>tools/verify_widths.py</code> | 7 档无溢出 | <code>home.html</code> 直连（1920/1280/1024/768/390/360/320） |

<code>verify_shell.py</code> 覆盖的关键路径（全部通过）：

- <code>/</code> 载入 → iframe <code>home.html</code>；顶层地址始终 <code>/</code>；顶层 title 跟子页；无 <code>#riftHint/#traceToast/#soundHint/.sound-dock/.hint-drawer/#hintList/#progressBar</code>。
- 顶栏刷新 6 次：版次 1→2→3→4→5→1，地址栏始终同一个。主页不再含「共 5 版」「五个版次」「提示抽屉」「五声」「四位取书码」；<code>LINLAN_CONTENT.hints === undefined</code>；声音开关 <code>.topline-sound</code> 位于正常流。
- 00:00 的「另一个世界，零点见」邀请在，无横幅。顶栏刷新 → iframe zero，顶层 URL 不变，title 跟到「第 0 位读者 · 未编目区」；再刷新留 zero（来访 2）。
- 零位登记 7 次 →「您的位置在对面…」出现且上膛 mirror → 顶栏刷新 → 对页馆；点「回头看看」→「另一个世界也在看您…」上膛 flesh → 顶栏刷新 → 食书层；翻 7 页 →「『回』字之外，还有一页…」上膛 zero → 顶栏刷新 → 零位。每步 URL 不变。
- 从循环点 <code>a.return</code> 回 home（仍在壳内、URL 不变）→ 仍发生一条痕迹淡去、状态为「从馆外回来以后…」，且页面无 toast。
- 主页 <code>#puzzle</code> 区刷新 → flesh（URL 不变）→ 底部返回 → home；主页 <code>#editorial</code>「我在对面等您」段刷新 → mirror（URL 不变）→ 返回 → home。均有痕迹淡去，都没 error。
- 锚点跳转只在 iframe 内（顶层 URL/ hash 不动）；手机 390 壳无横向溢出；<code>file://</code> 打开 index 外壳，滚到 00:00 刷新也能进 zero，地址仍为 index.html。
- 新增两口与两页：<code>#stats</code> 的楼层缝隙 → stair（夹层，楼梯 17→24 七次）；<code>#contact</code> 的号码旁「我在听筒里等您」→ echo（总机，拨 0 九次；挂断清空后可重拨，再拨九天）；总机门→夹层，夹层门→食书层，返回 home。以上均 URL 不变、无 error（合计 53 项）。
- 每一流程无 pageerror / console error / ≥400 响应。

### 三期截图（screenshots/）

- <code>v3-shell-top.png</code>：入口首屏（无浮窗，声讯开关在顶栏）。
- <code>v3-home-0000.png</code>：「另一个世界，零点见。」
- <code>v3-zero-door.png</code> · <code>v3-mirror-door.png</code> · <code>v3-flesh-door.png</code>：原三个位面的「下一扇门」。
- <code>v4-echo-top.png</code> · <code>v4-echo-door.png</code> · <code>v4-stair-top.png</code> · <code>v4-stair-door.png</code> · <code>v4-mobile-echo.png</code> · <code>v4-mobile-stair.png</code>：补齐的两个页面的首屏、交互与手机。
- <code>v3-mobile-shell.png</code>：390 手机壳。

### 三期边界

- 外壳状态为 sessionStorage：新标签页从主页开始；同一标签页刷新会保持当前 view。
- 位面下一扇门的 <code>linlan-rift</code> 只在邀请句处于视口 25%–75% 带时上膛；滚开会撤销。
- 两条 FAQ 已删（<code>faqs.length === 8</code>）。旧 <code>hints</code> 删除。
- **五页补齐**：RIFTS/VIEWS 均 5；新增 <code>planes/echo.html</code>（总机）与 <code>planes/stair.html</code>（夹层），并增加 <code>inContact → echo</code>、<code>inStats → stair</code> 两个主页位置。主页其他无数字计数原已删；顺带把漏网的「两种声音」「先听音阶」也改为「只以声音」「音阶」。
- 仍未建 GitHub 仓库。


---

## 0 位读者逃出信息题（已实装样题 · 2026-12-17 下午）

按用户确认的「逃出去必须参与解密；题面简单，但线索是从多个子页收集后结合出的派生线索」，先只落地 **0 位读者** 一题。其余四位面的逃出题仍是设计稿，未改行为。

### 改动

- <code>planes/zero.html</code>：7 次登记后不再直接给对页馆邀请；<code>linlan-zero-awake / -named / -solved</code> 三个阶段持久。7 次 + 交名到「0 个字」→ 显示零点放行口。题面「请问，您是第几位？」。错答「查无此位。」；在数字框填对 38 才显示原对页馆邀请与回馆链接。
- 新内页（均若从主页入口进入则在 iframe 中，顶层 URL 不变）：<code>zero-seat.html</code> 空椅间、<code>zero-bind.html</code> 装订室、<code>zero-light.html</code> 留灯处、<code>zero-zero.html</code> 归零处；共享 <code>zero-room.css / zero-room.js</code>。进入子页只靠邀请入视口中带后刷新，未用可点击门签。子页只回零位，不回主页、不设 <code>linlan-returned</code>。
- 新纯模块 <code>assets/js/zero-puzzle.js</code> 统一 38 的写法（38、三十八、第38位、全角等）；<code>plane-door.js</code> 扩展为多个候选 <code>[data-next-world] / [data-inplane-world]</code> 取视口最近者；返回点击设 <code>data-leaving</code>，避免 350ms 门轮询重新上膛（实测曾抓住这个竞态）。
- 四张生成图只放子页：<code>img/zero-seat.jpg</code>、<code>zero-binding.jpg</code>、<code>zero-light.jpg</code>、<code>zero-zero.jpg</code>；装订室图明确四册、留灯处图明确五盏，图注/alt/正文给等值文字。
- 顺手修 lore-scout 抓到的三处旧残留：对页馆「已读 n / 5 版」改「读过的版次：」；夹层平面图去掉与总机「四楼」冲突的「二层·总机室」；第 4 版/日志里的「五个音」「四组」改掉。
- 0 位读者新版可见字里不出现 38 / 三十八；答案只在代码的校验模块里。旧「七次登记→对页馆」路线完全关闭。

### 测试（最终）

| 套件 | 结果 | 说明 |
|---|---|---|
| <code>node --test --test-isolation=none "tests/*.test.mjs"</code> | **37 / 37** | content 13 + audio 12 + rift 8 + zero-puzzle 4 |
| <code>tools/verify_ui.py</code> | **49 / 49** | 主页直接回归，未受影响 |
| <code>tools/verify_v2.py</code> | **72 / 72** | 直连 home：0 位读者加锁、7 次后邀请、交名、错 37、答对第三十八位解锁旧邀请与回馆；其它四处不变 |
| <code>tools/verify_shell.py</code> | **54 / 54** | 五页外壳循环（0 位读者用 solved 状态进旧循环；旧门在未答对时锁着） |
| <code>tools/verify_zero_puzzle.py</code> | **32 / 32** | 全流程在真 Edge iframe 里：00:00→零位；7 次→两邀请；seat→空椅间；bind→装订室；装订室邀请→留灯处；交名→归零处；答错 37；第三十八位→solved；刷新保持；旧门→对页馆；URL 恒不变；4 子页手机无溢出；无 pageerror/console error/≥400 |
| <code>tools/verify_widths.py</code> | 7 档无溢出 | 主页不受影响 |

报告：<code>docs/verification-zero-puzzle.json</code>（32）已写入；<code>verification-v2.json</code>、<code>verification-shell.json</code>、<code>verification-report.json</code>、<code>verification-widths.json</code> 同步刷新。截图：<code>v4-zero-room-seat.png</code>、<code>v4-zero-room-binding.png</code>、<code>v4-zero-room-light.png</code>、<code>v4-zero-puzzle-solved.png</code>、<code>v4-zero-mobile-seat.png</code>、<code>v4-zero-mobile-light.png</code>。

### 本次发现的竞态

0 位读者 solved 后，答题表单与旧门口都能出现在视口中；点回馆链接清掉 <code>linlan-rift</code> 时，<code>plane-door.js</code> 的 350ms 轮询在页面跳转前又把 <code>mirror</code> 写了回去，导致直连 home 的回归卡在 mirror。修复：zero 的 <code>data-return</code> 点击处理器在清除 rift 前先设 <code>document.body.dataset.leaving='1'</code>，plane-door 的 pick 看到 leaving 就不再上膛。修复后 72/72 通过。


---

## 夹层逃出信息题（第二题实装 · 2026-12-17 下午）

用户选定下一题：**夹层的小故事**，沿用「逃出去必须答题；题面简单，线索要从各子页收集后结合成派生线索」的规则。

### 改动

- <code>planes/stair.html</code>：再上一级按 7 次到 24 后不再直接给食书层邀请；门/回馆链接锁住，出现朝下的门：「您该走哪一边？」。四句新邀请（<code>#gaugeInvite #landingInvite #lampInvite #handInvite</code>，data-inplane-world）在 awake 后可见；<code>linlan-stair-awake / linlan-stair-solved</code> 持久。
- 四个内页：<code>stair-gauge.html</code> 刻度阶、<code>stair-landing.html</code> 半级平台、<code>stair-lamp.html</code> 七秒灯罩、<code>stair-hand.html</code> 掌纹扶手；共享 <code>stair-room.css / stair-room.js</code>。同样只靠刷新邀请进入，子页只回夹层。
- 生图四张只在子页（1905 tokens）：landing 四道门框刻痕、lamp 旧荧光灯、hand 掌纹木扶手、gauge 台阶刻痕；精确的 7/4/18/1 秒等数字只在正文和 alt。
- 答案归一 <code>assets/js/stair-puzzle.js</code>：右手边 / 右边 / 右手 / 右侧 / 右面 / 右 等；错答「门没有动。」；答对「您选了右手边。门从右边让开。」并恢复旧食书层邀请及回馆链接。显示隐藏规则 <code>[hidden]</code> 已加入 stair CSS（第一次测试就是这么抓到的：<code>.backlink</code> 的 display 覆盖了 hidden）。
- 初次实装验收 33 项；<code>verify_shell</code> 的旧食书循环用 solved 状态快捷进入（专测覆盖真答题）。

### 最终数字

| 套件 | 结果 | 说明 |
|---|---|---|
| <code>node --test --test-isolation=none "tests/*.test.mjs"</code> | **40 / 40** | content 13 + audio 12 + rift 8 + zero-puzzle 4 + stair-puzzle 3 |
| <code>tools/verify_ui.py</code> | **49 / 49** | 主页未动 |
| <code>tools/verify_v2.py</code> | **72 / 72** | 旧位面/痕迹回归（直连） |
| <code>tools/verify_shell.py</code> | **56 / 56** | 外壳；夹层 gate 与 solved |
| <code>tools/verify_zero_puzzle.py</code> | **32 / 32** | 0 位读者迷题仍通过 |
| <code>tools/verify_stair_puzzle.py</code> | **33 / 33** | 夹层谜题完整真 Edge 流程 |
| <code>tools/verify_widths.py</code> | 7 档无溢出 | 主页 |

报告：<code>docs/verification-stair-puzzle.json</code>。截图：<code>v5-stair-room-landing.png</code>、<code>v5-stair-room-lamp.png</code>、<code>v5-stair-room-hand.png</code>、<code>v5-stair-room-gauge.png</code>、<code>v5-stair-puzzle-solved.png</code>、<code>v5-stair-mobile-landing.png</code>、<code>v5-stair-mobile-gauge.png</code>。


### 补记 · 数字输入 / 夹层改数字题（用户反馈：自由文本会因错字出不去；选项可能被枚举）

- 0 位读者：<code>#gateAnswer</code> 从 text 改为 <code>type="number" inputmode="numeric" min=0 max=999 step=1</code>；玩家只填 38。后台 <code>zero-puzzle.js</code> 仍容错全角/中文写法，但 UI 不再要求。
- 夹层：撤掉方向答案「右手边」，改问「**到门前，左手扶了多久？**」——唯一答案 **35**（秒），同样是 number 输入框；没有选项、没有自由文本。半级平台线索改为「门的锁只认一个数：到门前，左手扶栏的秒数。」推导：18级×4跑=72秒 → 眨点 7…70 共10次 → 起步右手、每眨换手 → 左手 7–14/21–28/35–42/49–56/63–70 =5×7=35秒。
- 测试：unit 40；verify_ui 49；verify_v2 72；verify_shell 56；verify_zero_puzzle 32（改填 38）；verify_stair_puzzle **34**（新增“数字输入框而非自由文本/选项”断言）；widths 7 档。总通过。
- 已知未封口（待下一题实装）：**食书层**（及对页馆、总机）仍保留旧的回馆链接与旧下一站邀请。食书层底部「← 往回爬，回临岚市图书馆」不是设计后门，而是它尚未改造成“必须答题才能出”的旧行为。**先不要只隐藏它**：食书层逃出题尚未实装，单隐藏会把玩家困住（仅浏览器后退/清存储能脱身）。下一步若做食书层题，应同时锁 <code>.endnote .backlink</code> 与 <code>#fleshDoor</code>（以及旧的 <code>#climbBack</code>），像 zero/stair 一样。

### 补记 · 防跳关：跨页重入重置谜题进度

用户指出：从食书层「回」字跳到已解锁的 0 位读者时，会沿用旧的 solved 状态直接显示对页门，仍可跳关。修复：

- <code>RIFTS</code> 为 zero / stair 加 <code>progressKeys</code>：zero 清 <code>linlan-zero-awake/-named/-solved</code>；stair 清 <code>linlan-stair-awake/-solved</code>。
- <code>index.html</code> 在消费 <code>linlan-rift</code> 并装入基础谜题 view（zero / stair）前清这些 key；<code>assets/js/app.js</code> 的直连 <code>home.html</code> pending rift 分支同步。内部子页的 view（zero-seat 等）不清。
- 效果：食书层→回字→零位：旧的 solved 状态失效，回到初始（7 次登记、再交名归零、重答 38）才能过；总机→夹层也会回到 17 级重爬重答 35。内部子页来回仍保留本次进度。
- <code>verify_shell.py</code> 新增两条断言及后续重解快捷设置，**59 / 59** 通过；verify_zero 32、verify_stair 34、verify_v2 72、verify_ui 49、单测 40、widths 7 档全部通过。
- 仍未实装：食书层、对页馆、总机的逃出题；它们的旧回馆/下一站链接还在（食书层底部链接仍是已知未封口，不能只隐藏否则困住）。


---

## 独立小故事改版 + 夜巡路线（2026-12-17 晚）

用户确认：位面各自独立成篇更好；同时反馈在主页找了很久没找到几个入口。

### 改动

- 拆掉所有跨位面 next-world：zero / mirror / flesh / echo / stair 的 <code>data-next-world</code> 属性全部删除，原文邀请改为各自结局（实装的两题在解后出现结局与回馆；未实装的三题在点按动作后出现收束文字）。唯一保留 <code>data-next-world="zero-light"</code> 在 zero-bind.html（同属 0 位读者内部子页）。
- 0 位读者解后：<code>#zeroDoor</code> 改为「您不是第 0 位。您只是从前面的三十七位里，被漏掉的那一位。本馆仍然把您算作 0。可您已经把自己数过了。」；无跨位面 rift，回馆链接正常。
- 夹层解后：<code>#stairDoor</code> 改为「门开了。后面仍是一段下行的楼梯，只是这一次，您知道它有多少级了。它不通向别处。」。
- 新增主页馆内夹页 <b>夜巡路线</b>（导航同名链接 → <code>#night-route</code>；位于 FAQ 与联系我们之间）：五处地点名是锚点，app.js 点击时 <code>scrollIntoView({block:'center'})</code> 滚到对应邀请所在视口中段（preventDefault，不动 hash / 顶层 URL），再由玩家刷新；不是 HUD，不显示数量合计。
- <code>RIFTS.progressKeys</code> 保留：从主页再次进入已解过的零位或夹层，会清掉 awake/named/solved，必须重答。

### 验收（最终）

- <code>verify_shell.py</code>：**57 / 57**。新增夜巡路线断言：页面+导航链接、五个 href 精确匹配、逐个点击后对应区域为 zero/flesh/mirror/stair/echo（等平滑滚动停稳，用 wait_for_function 最多 4 秒）。B 场景改为独立：解后用简写进入 solved（专测覆盖真答题），确认结局无 data-next-world、入带不再上膛 mirror、回馆；C2 同法验证夹层结局、总机九拨结局都不上膛。旧跨位面循环的断言删除。
- <code>verify_zero_puzzle.py</code>：**33 / 33**（新增：解后结局自洽、不上膛 mirror、同停留刷新、回馆）。
- <code>verify_stair_puzzle.py</code>：**34 / 34**（解后结局自洽、不上膛 flesh、回馆）。
- <code>verify_v2.py</code> 72 / 72；<code>verify_ui.py</code> 49 / 49；单测 40 / 40；宽度 7 档无横向溢出（新增夜巡路线段后 docH 变大但不溢出）。

报告：<code>docs/verification-shell.json</code>（57）、<code>verification-zero-puzzle.json</code>（33）、<code>verification-stair-puzzle.json</code>（34）、<code>verification-v2.json</code>（72）、<code>verification-report.json</code>（49）。


---

## 总机扩写：20 句主线 + 两个子页（2026-12-17 夜）

用户决定：**总机不要逃出题，电话随时可以挂断**；子页只保留两个，主要是更详细的对话、关于其它关卡的线索和作品世界观。

### 实装

- `planes/echo.html`：拨 0 对白 9→**20 句**；新增 1998 最后值班员、总机室在四楼而本馆只有三层、借声/回声、空椅与封皮/灯的数量线索、夹层每下一级一秒、对页先开口、食书层「回」没咽等。完成后 `#echoDoor` 仍是本篇收束、`#dial` 禁用；同标签刷新保留 `sessionStorage.linlan-echo-called=1` 的听完状态；`#hang` 只清通话并恢复嘟——；没有 input/form/gate、没有锁回馆。
- 两个内部子页（完成 20 句后显示 `[data-inplane-world]` 邀请，**同一套刷新门**，`index.html` VIEWS 新增 `echo-wire` / `echo-listen`）：
  - `planes/echo-wire.html` 四楼配线槽：五条线路标牌（红→零点线、白→闭架线、绿→对页线、灰→三级半线、黑→本线）、1998 检修单残页、值班员世界观。
  - `planes/echo-listen.html` 慢半拍听音室：录音 01—04（四楼/数椅子的人/对页与食书层/借声的手）＋换台簿。
- `planes/echo-room.css` / `echo-room.js` 为两内页共用；两页底部 `data-echo-back` 回总机（保留听完状态），`data-return` 直接挂断回馆（写 `linlan-returned`、清 `linlan-echo-called`）。所有页面都随时可挂断回馆。
- 新图两张：`echo-listen.jpg`（慢半拍听音室：皮椅、旧耳机、开盘录音机；522 tokens）、`echo-wire.jpg`（楼梯墙上红白绿灰旧线束与琥珀灯泡；519 tokens）。1536×1024，JPEG q82；raw PNG 在 `planes/img/raw/`。

### 验收

- 新 `tools/verify_echo_story.py`：**25 / 25**（20 句、结束/挂断/重拨、刷新保留、两个邀请分别 arm echo-wire / echo-listen、各子页内容与生图、无输入无跨位面、随时挂断、手机 390）。
- 更新 `tools/verify_shell.py`：**58 / 58**（总机循环改 20 句；挂断后重拨 19 句；listenInvite 入带只 arm 内部 echo-listen）。
- 单测新增 `tests/echo-story.test.mjs` 2 条 → **42 / 42**。
- `verify_zero_puzzle.py` 33、`verify_stair_puzzle.py` 34、`verify_v2.py` 72、`verify_ui.py` 49、`verify_widths.py` 7 档全部通过。


---

## 食书层 + 对页馆：数字题全部落地（2026-12-17 深夜 · lead 统一最终验收）

用户确认构思后，lead 把工作拆给六个并行子代理（flesh-core / flesh-rooms / flesh-art / mirror-core / mirror-rooms / mirror-art），lead 负责 index VIEWS、RIFT progressKeys、验收脚本、全回归与打包。构思与接口契约见 [puzzle-brief-flesh-mirror.md](puzzle-brief-flesh-mirror.md)。

### 落地

- **食书层《第一口，几画？》= 11**：flesh.html 加数字门；第 7 页后写 `linlan-flesh-awake`，答对写 `linlan-flesh-solved`；四邀请 `data-inplane-world` 指向 `flesh-bite/pan/tube/sew`。答对显示「十一画。它第一口咽下的，是「啃」。」＋自洽结局/回馆双链接；错答「它还在嚼。」。
- **对页馆《回望的座位》= 3 号椅**：首次 #lookBack 写 `linlan-mirror-awake` 并出现门与四邀请 `mirror-seats/bind/proof/pupil`；答对 3 显示「第三号。回望您的，是校对。」并写 solved；错答「她还在看您。」。旧眼球/眨眼/feed/读数保留。
- 两题：数字输入框（type=number inputmode=numeric min=0 max=999 step=1），无选项无自由文本；解前回馆锁、无跨位面；内部子页 `data-*-back` 只回本页；主页重入清 awake/solved（RIFT.progressKeys）。
- 新增 8 张 AI 图（各 1536×1024，JPEG q82，raw PNG 在 `planes/img/raw/`）与两份生图日志、两个纯逻辑模块与两个单测。

### 最终计数（lead 统一执行，全部通过）

| 套件 | 结果 |
|---|---|
| `tests/*.test.mjs` | **53 / 53**（flesh-puzzle 7、mirror-puzzle 4 新增） |
| `tools/verify_flesh_puzzle.py` | **46 / 46**（独立 Edge，lead 新写） |
| `tools/verify_mirror_puzzle.py` | **46 / 46**（独立 Edge，lead 新写） |
| `tools/verify_shell.py` | **62 / 62**（adapt 新锁门；solved shortcut 后回馆抹痕；仍验 5 入口/夜巡路线/总机/旧流程） |
| `tools/verify_v2.py` | **75 / 75**（flesh/mirror 场景改为答对再解锁，其余原断言保留） |
| `tools/verify_zero_puzzle.py` | 33 / 33 |
| `tools/verify_stair_puzzle.py` | 34 / 34 |
| `tools/verify_echo_story.py` | 25 / 25 |
| `tools/verify_ui.py` | 49 / 49 |
| `tools/verify_widths.py` | 7 档无横向溢出 |

报告：`docs/verification-flesh-puzzle.json`（46）、`verification-mirror-puzzle.json`（46）、`verification-shell.json`（62）、`verification-v2.json`（75）；其余原报告已刷新。截图：`screenshots/v8-flesh-*.png`、`v8-mirror-*.png`、`v8-flesh-puzzle-solved.png`、`v8-mirror-puzzle-solved.png`。

集成时修正：`assets/js/rift.js` 为 flesh / mirror 加 progressKeys，`tests/rift.test.mjs` 相应更新；`index.html` VIEWS 加 8 个内部 view。lead 未改子代理画稿及正文。
