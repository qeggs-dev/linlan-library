> 设计史注：以下为一期/二期制作时的记录；v3 已去掉提示、改用 iframe 外壳与刷新邀请，当前口径见 docs/planes.md。

# 临岚市图书馆夜间官网 · 施工契约（内部）

> 虚构的市级图书馆「伪官网」：恐怖网页，但不含鬼、血、怪物、jump scare。
> 所有文件在 linlan-library/，纯静态、零依赖、相对路径，可放 GitHub Pages。

## 一句话概念
临岚市图书馆官网。越往下滚越像夜里还开着的一间阅览室：它不统计数据、不登记、不答复，也不记得你来过。
「恐怖」来自被彻底无视——不是被注视。

## 五版轮换（刷新即换版，顺序 1→2→3→4→5→1）
每版头条的第一个字（巨大的题花/首字）依次：1 听 · 2 班 · 3 请 · 4 铃 · 5 值。
- 版 1：听　「听取读者意见 共建书香临岚——2026 年度读者满意度调查启动」
- 版 2：班　「班车发车时间调整通知」
- 版 3：请　「请配合本馆夜间消杀作业」
- 版 4：铃　「铃声调整通知」（必须字面以「铃」开头；写明 do=1 re=2 mi=3 fa=4 sol=5、闭馆音乐五个音、每日 21:00 播；并说明值班铃是短响=点、长响=划、每夜四组）
- 版 5：值　「值班安排表（12 月 14 日—12 月 20 日）」（值班员全是 000，值班电话 0000-000000）

## 谜题链（数字以最终定稿为准）
1. 五版头条首字 = 听 班 请 铃 值。
2. 闭馆音乐（声音线索 1）五音 = mi do sol re fa → 数字 3 1 5 2 4 → 按此顺序取五版首字 = 请 听 值 班 铃。
3. 这句话让玩家去听「值班铃」（声音线索 2）。
4. 值班铃 = 摩斯码，四位数字。**取书码 = 2741**（已定）。全站可见文本不得出现 2741；1958 只作建馆年背景。
5. 到「闭架书库 · 夜间自助取书」输入四位取书码 2741 → 开启第 2741 号柜 → 弹出《夜间阅览须知》结局。

## 「被无视」的 meta（不出现监视/被看/摄像头一类的表达）
- 今日到馆 0 人次、在馆阅读 0 人、本日借出 0、在线咨询 0 —— 不会因你来而变。
- 本馆不统计读者、不登记、不保存借阅记录；统计说明写进折叠块。
- 站内搜索：有结果（可搜馆藏/公告/问答），但脚注永远写「本次检索未被记录」。
- 意见箱：可以写、可以投 → 「已投入。该意见箱自 2003 年 10 月 1 日起不再开启，本馆不会阅读您的留言。」
- 公告、须知、值班日志全用冰冷公文腔，不明说“恐怖”。
- 页脚「网站访问量：0」。
- 不要出现「我们看见你了」「你被监视」「有人在看你」之类的表达。

## 版式动线（typesetter 提案，lead 已接受）
hero → 通知公告 → 本馆数据 → 本期荐读 → [无字暗场转场] → 闭馆之后（+夜间声讯：闭馆广播试听、值班铃试听、提示抽屉）→ 夜间阅览须知（公开节录＋取书码表单；成功展开《夜间阅览须知》原文）→ 常见问题 → 联系我们 → 页脚 → 始终存在的编务手记（值班日志，五版不同）。
不写「本站不留任何记录」；只写「不统计、不登记读者」——轮版会用 sessionStorage/localStorage 计数/记版次。

## 文件分工（正式工）
- curator → assets/js/content.js（全部文案与数据）
- puzzler → assets/js/audio.js + tests/audio.test.mjs（Web Audio 五音/摩斯/环境声/默认开可关）
- typesetter → assets/css/site.css（视觉系统；可改 index.html 的 class 与装饰，但不得改契约 id / data-* hooks）
- lead（监工）→ index.html、assets/js/core.js、assets/js/app.js、assets/img、tools、tests、README、docs、集成与验收。

## index.html 钩子（app.js 会用到；id 不能改名）
top、hero、heroTitle、heroSub、editionNo、heroEditionNo、searchForm、searchInput、searchPanel、searchResults、searchNote、searchClose、
notices、leadChar、leadRest、leadMeta、leadBody、noticeList、stats、books、bookGrid、night、hoursClock、hoursLine、hoursDots、rules、ruleList、
log、dutyLog、faq、faqList、feedbackForm、feedbackText、feedbackStatus、music、playScale、playClosing、stopAudio、musicStatus、
contact、playBell、bellStatus、morseTable、puzzle、codeForm、codeInput、codeSubmit、codeStatus、receipt、receiptCode、receiptTitle、openEnding、endingDialog、endingClose、endingBody、
colophon、editorial、soundToggle、soundHint、progressBar。
（可以自由加其它 class；data-bind 由 lead 绑定。）

## 声音接口（puzzler 与 lead 的约定）
window.LINLAN_AUDIO = {
  isEnabled(), setEnabled(bool), toggle(), unlock(), startAmbience(), stopAmbience(),
  playScale(), playClosingMusic(), playBell(), stopAll(),
  DEBUG: { closingNumbers:[3,1,5,2,4], closingNotes:['mi','do','sol','re','fa'], bellCode:'...', morseDigits:{...} }
}
- 默认开启；localStorage 键 'linlan-sound' 仅在用户关闭时写 'off'。
- 浏览器不允许无手势自动出声：unlock() 在首次 pointerdown/keydown/touchstart 后调用，淡入极轻环境声；不能假装已响。
- 三条播放：音阶（do re mi fa sol 上行）、闭馆音乐（mi do sol re fa）、值班铃（四组摩斯，组间停顿够长，可重听）。
- 所有音用 WebAudio 合成（不依赖外部音频文件）；音色干净、不要太响；可被 stopAll 立即停止。

## 验收（lead 最后会跑）
1) 连续刷新 5 次看到 5 个不同版次，版次号/头条首字/头条/书单/值班日志均不同；
2) 音序 3,1,5,2,4 取首字得「请听值班铃」；
3) 摩斯→取书码成功→结局出现，错误码有回应；
4) 声音开关默认开可关；
5) 桌面 1440 宽 / 手机 390 宽无横向滚动；
6) 所有本地路径相对、无外链依赖、无本机绝对路径。