# 验收后上 GitHub Pages（现在还没建仓库）

按用户要求：**先交付本地内容，验收后再考虑建立仓库**。本文件只是就绪清单。

## 现状

- 纯静态、无构建、无依赖；所有资源相对路径，可以放在仓库根或任意子路径。入口 <code>index.html</code> 是 iframe 外壳；必须把 <code>home.html</code> 与 <code>planes/</code> 一起部署。
- 根目录有 <code>.nojekyll</code>，绕过 Jekyll 对下划线文件的忽略。
- 没有绝对路径、没有本机用户名、没有内网地址、没有凭据。

## 验收后 5 步

1. 在 GitHub 新建仓库（例如 <code>linlan-library</code>）。
2. 把 <code>linlan-library/</code> 内的**全部内容**放到仓库根（index.html、assets/、docs/、tests/、tools/、README.md、LICENSE、.nojekyll、.gitignore、package.json）。
3. 仓库 Settings → Pages → Build and deployment → Source 选 **Deploy from a branch** → 分支 main → 目录 <code>/ (root)</code> → Save。
4. 等 Pages 给地址（通常 <code>https://&lt;账号&gt;.github.io/&lt;仓库&gt;/</code>）后，打开验证：首页、五版刷新、声音、取书码 2741、结局 dialog、移动端。
5. 可给 README 顶部加 Pages 链接。别把 <code>?v=</code> 写进公开入口。

## 不要带上去的东西

- <code>assets/img/raw/</code> 的两张 2.3MB PNG 可保留作来源；若想轻量，可删或忽略并把 <code>tools/optimize_art.py</code> 的产物保留即可。
- 截图验收目录 <code>screenshots/</code> 可按需保留或进 .gitignore。
- 本机虚拟环境 <code>.venv</code> 不属于此项目，不会在 <code>linlan-library/</code> 内。
- 别把本地预览端口或本机凭据写进 README。

## 可选（验收通过后再定）

- 把「虚构声明」在首屏 / footer 文案里保留（已存在于 footer）。
- 自定义域名（不需要）。
- 加 Open Graph 预览图（可选：hero JPEG）。
