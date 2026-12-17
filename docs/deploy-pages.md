# GitHub Pages 部署记录

**状态：已上线。**

- 在线地址：<https://qeggs-dev.github.io/linlan-library/>
- 仓库：<https://github.com/qeggs-dev/linlan-library>（public，默认分支 `main`）
- 部署来源：GitHub Pages 的 `Deploy from a branch` → `main` → `/`（根目录），HTTPS enforced；根目录有 `.nojekyll`，使用 GitHub 自带 Pages build（legacy），无需 GitHub Actions。
- 站点是纯静态、无构建、无运行时依赖；所有资源为相对路径，可部署在 `/<repo>/` 子路径。入口 `index.html` 是 iframe 外壳，`home.html` 与 `planes/` 必须一起部署。

## 仓库信息

- 描述：临岚市图书馆 · 夜间官网｜刷新才翻页的文艺悬疑伪官网：五篇独立小故事、四道数字谜题。
- 主页：<https://qeggs-dev.github.io/linlan-library/>
- 主题：`interactive-fiction`、`arg`、`web-game`、`puzzle-game`、`static-site`、`github-pages`、`chinese-web-novel`、`horror`、`iframe`、`web-experiment`
- 许可：[MIT](../LICENSE)，Copyright (c) 2026 Qeggs。
- 本地入口与可复现验证命令见 [README](../README.md)。

## 发布前核对

- 公开文件无绝对本机路径、本机用户名、内网地址、凭据或令牌。
- 没有把虚拟环境、`__pycache__`、本地构建 zip 或预览服务依赖提交进仓库。
- 站点从仓库根部署；README、LICENSE、`.nojekyll`、`package.json` 的 homepage/repository/keywords 已在首个发布提交中一并完善。

## 上线核验（2026-12-17）

- `https://qeggs-dev.github.io/linlan-library/` 返回 200；`home.html`、五个位面、`assets/js/app.js`、`.nojekyll` 均 200。
- 真 Edge 从线上 URL 加载：iframe 外壳、主页第 1 版、五入口 RIFTS 正常；点夜巡路线「本馆数据」再刷新进入夹层（`stair.html`），`stairGate` 初始隐藏；无 console error / 失败请求。
- Pages 最新构建状态 `built`，其 commit 与 `main` HEAD 一致。

## 以后更新

1. 在仓库根目录修改并执行 `node --test --test-isolation=none "tests/*.test.mjs"` 与所需的浏览器验收。
2. `git add -A && git commit -m "..." && git push origin main`。
3. GitHub Pages 会在 push 后自动重建；从线上地址复核一次即可。

## 其他

- 自定义域名目前不需要。
- Open Graph 预览图是可选增强项，当前未配置。


## 独立攻略站

- 无答案 HTML 攻略与游戏本体分开托管：<https://qeggs-dev.github.io/linlan-library-walkthrough/>
- 攻略源码仓：<https://github.com/qeggs-dev/linlan-library-walkthrough>（public；独立 main 根目录 GitHub Pages、HTTPS）。
- 攻略默认全部收起，点击标题或目录才展开单个小解密板块；本仓库不存攻略正文。


## Cloudflare Pages 同步镜像（2026-12-17）

两站同时直传到 Cloudflare Pages（production branch `main`，HTTPS）：

- 游戏：<https://linlan-library.pages.dev/>（项目 `linlan-library`）
- 无答案攻略：<https://linlan-library-walkthrough.pages.dev/>（项目 `linlan-library-walkthrough`）

部署方式：`wrangler pages deploy <静态目录> --project-name <项目> --branch main`；当前为直接上传（direct upload），不是 Git 自动构建——以后更新需重新执行部署。Cloudflare Pages 默认启用美化 URL：访问 `/home.html`、`/planes/flesh.html` 等会重定向到无扩展名路径（如 `/home`、`/planes/flesh`）；站内相对链接仍正常。

Cloudflare 线上核验：真 Edge 从 `https://linlan-library.pages.dev/` 加载了 iframe 外壳与五入口，点「夜巡路线」→「闭馆之后的钟」并刷新后进入 0 位读者（frame URL 为 `/planes/zero`）；攻略页 `https://linlan-library-walkthrough.pages.dev/` 默认全部收起、点标题或目录才展开、移动端无横向溢出、控制台无错。
