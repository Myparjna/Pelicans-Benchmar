---
document: deployment.md
generated: 2026-10-06 00:46
client_level: developer
---

# 部署指南

## 部署方式

**Cloudflare Pages + wrangler CLI（本机手动部署，无 CI/CD）**。项目 `peilika`，生产域名 `https://peilika.pages.dev`，由 `04-OpsDev/deploy-pages.sh` 一键完成「构建 dist → wrangler 推送」。

仓库内没有 GitHub Actions / GitLab CI / Jenkins 配置，也没有 Docker、K8s、Vercel、Netlify 或 VPS 痕迹。

```bash
# 日常部署（在项目根目录，git bash 中执行）
bash 04-OpsDev/deploy-pages.sh
```

脚本内容要点（`04-OpsDev/deploy-pages.sh`）：
1. `rm -rf $ROOT/02-TempFiles/dist` 后重建 `assets/`、`sites/`、`thumbs/` 三个子目录。
2. 复制 `index.html`、`sites-data.js`、`favicon.webp`、`assets/app.js`、`assets/style.css`、`sites/*.html`、`thumbs/*.png`、**`thumbs/*.webp`**（webp 这一行是修线上动图裂图时补的，别删）。
3. `export PATH="/c/Users/mypra/AppData/Roaming/npm:$PATH"` 后执行 `wrangler pages deploy "$DIST" --project-name peilika --commit-dirty=true`。
4. 输出本次部署专属域名 `https://<deployment-id>.peilika.pages.dev`，生产域名随后同步（有边缘缓存延迟）。

## 首次完整部署演练

假设拿到一台全新机器、一个 Cloudflare 账号：

1. 安装 Node LTS 与 Python 3.11+（本项目用托管 Python 3.13）。
2. 安装 wrangler：`npm install -g wrangler`（本项目装在全局 npm，`/c/Users/mypra/AppData/Roaming/npm`）。
3. 登录：`npx wrangler login` → 浏览器用目标 Cloudflare 账号授权（当前为 `905443848@qq.com`，[需向交接人确认: 该账号归属与是否转移]）。
4. 确认项目存在：Cloudflare Dashboard → Workers & Pages → 项目 `peilika` 存在（首次没有则 `wrangler pages project create peilika`）。
5. 准备 Chrome：截图/校验依赖 `C:\Program Files\Google\Chrome\Application\chrome.exe`。
6. 准备缩略图环境：`uv pip install --python <venv> pillow`（仅重生成缩略图时需要）。
7. 起本地服务验证：`python -m http.server 8137 --bind 127.0.0.1`，打开 `http://127.0.0.1:8137/index.html` 确认 52 张卡片（2D 模式；切到 3D 模式为 12 张）、无裂图。
8. 部署：`bash 04-OpsDev/deploy-pages.sh`。
9. 线上验收（**必须校验 content-type，不能只看状态码**）：
   ```bash
   curl -s -o /dev/null -w "%{http_code} %{content_type}\n" -L https://peilika.pages.dev/
   curl -s -o /dev/null -w "%{content_type}\n" -L https://peilika.pages.dev/thumbs/hy4-preview.webp   # 应为 image/webp
   curl -s https://peilika.pages.dev/sites-data.js | grep -c '"slug"'                                  # 应为 64
   ```
10. 提交 git：`git add` 涉及文件后 `git commit -m "..."`；需要远端备份时执行 `git push origin main`（remote `origin` 已指向 `https://github.com/Myparjna/Pelicans-Benchmar.git`）。

## 源码仓库同步（GitHub）

仓库地址 **https://github.com/Myparjna/Pelicans-Benchmar**（公开仓库，默认分支 `main`，本地已配置 remote 别名 `origin`）。

推送要点：
1. 认证走 GitHub CLI（`gh auth login` 后 `gh auth setup-git`）。本机 git 全局 `credential.helper` 为 `helper-selector`（Git Credential Manager），在无人值守场景下会等待弹窗导致推送卡住，需要交互式确认时请改用带令牌的方式：`git -c credential.helper= push https://x-access-token:$(gh auth token)@github.com/Myparjna/Pelicans-Benchmar.git main`。
2. 网络走 Clash 代理 `http://127.0.0.1:7897`（git 的 `http.proxy` 与 `https.proxy` 已配置）。
3. 提交作者邮箱已统一为 GitHub noreply 地址 `48089881+Myparjna@users.noreply.github.com`。若改回私人邮箱，公开仓库推送会被 GitHub 邮箱隐私策略拦截（错误码 `GH007`）。
4. 2026-10-10 首次同步时，8 月 15 日的旧版本历史已单独保留在分支 `backup-2026-08-15`，本地 `main` 以强推方式覆盖远端 `main`。此后按普通 `git push origin main` 即可，无需再强推。

> 详见 [environment.md](./environment.md)：本项目无环境变量需要配置。

## 域名与 DNS

| 域名 | 用途 | 托管 | 说明 |
|---|---|---|---|
| `peilika.pages.dev` | 生产入口 | Cloudflare Pages 自动签发 | 证书由 Cloudflare 自动管理，无需手动续期 |
| `<deployment-id>.peilika.pages.dev` | 每次部署的专属预览域名 | Cloudflare Pages | 验证新版本是否真的上传成功时用它（生产域名有边缘缓存） |

- 未使用自定义域名，注册商/DNS 托管均不涉及。
- `sites/*.html` 用 `curl` 不带 `-L` 时返回 308（Cloudflare clean URL 规范化），**属正常**，不是部署错误。

## 第三方服务账号清单

| 服务 | 用途 | 账号归属 | 交接动作 |
|---|---|---|---|
| Cloudflare Pages（项目 `peilika`） | 静态托管与生产域名 | wrangler OAuth 账号 `905443848@qq.com`，[需向交接人确认: 账号归属/是否转移] | 在 Cloudflare Dashboard 把接手方加为成员，或让对方 `wrangler login` 后自行部署 |
| GitHub `Myparjna/Pelicans-Benchmar` | 源码仓库（公开），2026-10-10 已同步本地 19 个提交 | GitHub 账号 `Myparjna`（本机 `gh` 已登录，令牌含 `repo` 权限） | 让接手方 `gh auth login` 后加入仓库协作者，或把仓库转移到对方账号 |
| jsdelivr CDN（Tabler Icons Webfont） | 图标字体 | 无账号 | 无需交接；若要离线化需自托管字体 |

## 服务器/托管资源

无 VPS、无自建服务器、无数据库：全部使用 Cloudflare Pages 静态托管。不涉及 SSH、容器或 systemd 服务。

## 2026-11-18 部署记录

- 部署专属域 `https://6dc4ca32.peilika.pages.dev`，生产域 `https://peilika.pages.dev` 同步生效（slug 63）。
- 上传 7 个文件（187 个已存在）：新增 GPT-6.2 Astra 条目、右上角 GitHub 图标垂直居中、全部动画 WebP 自动加载播放。
- 线上核验：首页 / sites-data.js / 新页面 / 新 PNG / 新 WebP / app.js / style.css 均 200 且 content-type 正确；真实浏览器 51 张 2D 卡片、51 张动图全部加载完成并可见、图标中心偏差 0、查看器当前帧 `sites/gpt-6-2-astra.html`、console 与请求失败 0。
- 报告见 `01-ProjectDoc/1118-1130-GPT6.2Astra收录与UI调整报告.md`。
- 12:08 顺序调整二次部署：专属域 `https://fe0ad14b.peilika.pages.dev`，上传 1 个文件（`sites-data.js`）；GPT 分类把 `gpt-6` 插到 `gpt-6-sol` 之前，`gpt-6-2-astra` 成为首位。专属域与生产域数据顺序一致，线上真实浏览器验收通过。
- 14:10 图标对齐三次部署：专属域 `https://559427ed.peilika.pages.dev`，上传 2 个文件（`index.html`、`assets/style.css`）；GitHub 图标改为右侧控件组末尾的 40×40 flex 成员，与搜索框顶底齐平。首次部署遇 `fetch failed` 网络抖动，原命令重试成功。专属域与生产域结构、样式一致，双视口真实浏览器验收通过。

## 2026-11-18 17:42 动图重编码部署记录

- 部署专属域 `https://315e75b2.peilika.pages.dev`，上传 64 个文件（63 张重编码 WebP + `assets/style.css`），生产域 `https://peilika.pages.dev` 同步生效。
- 63 张动画统一 640×400 / 18 帧 / 83ms，体积 12.12 MB → 6.75 MB；CSS `thumb-drift` 推镜层上线。
- 线上核验：专属域与生产域首页 / style.css / 新 WebP 均 200 且 content-type 正确，线上 WebP 实测 640×400 / 18 帧 / 83ms / 1.49s；真实浏览器 51 张动图全部加载、CSS 动画运行中、动感采样连续、console 与请求失败 0。
- 报告见 `01-ProjectDoc/1118-1735-动图重编码与卡顿修复报告.md`，证据 JSON 见 `1118-1738-动图优化验收-本地.json` / `-线上.json`。

## 2026-11-19 14:35 动图突变修复与评分更新部署记录

- 部署专属域 `https://8f261524.peilika.pages.dev`，上传 65 个文件（63 张温和重编码 WebP + `assets/app.js` + `assets/style.css`），生产域 `https://peilika.pages.dev` 同步生效。
- 动图改为保留原始帧 + 自适应补帧（`MAX_STEP=2.5`、130ms、640×400），体积 6.75 MB → 7.39 MB；`max>10` 的张数 20 → 6。CSS 推镜减弱为 14s / scale 1.012。`DEFAULT_RATINGS` 新增 `gpt-6-2-astra: 10`。
- 线上核验：专属域与生产域首页 / app.js / style.css / 抽查 WebP 均 200 且 content-type 正确；线上 WebP 实测 640×400 / 26 帧 / 130ms / 3.38s；真实浏览器 51 张动图全部加载、Astra 卡片显示「10 分」5 颗满星、CSS 动画 14s 运行中、四张抽查卡片连续截屏无突变、console 与请求失败 0。
- 报告见 `01-ProjectDoc/1119-1425-动图突变修复与评分更新报告.md`，证据 JSON 见 `1119-1430-评分与动图验收-本地.json` / `-线上.json`。

## 2026-11-19 17:30 Gemini 4 Neon 收录与 Gemini 分组前置部署记录

- 部署专属域 `https://63604b43.peilika.pages.dev`，上传 **6 个文件**（191 个已存在）：`index.html`、`sites-data.js`、`assets/app.js`、`sites/gemini-4-neon.html`、`thumbs/gemini-4-neon.png`、`thumbs/gemini-4-neon.webp`；生产域 `https://peilika.pages.dev` 同步生效。
- 变更：2D 51 → **52** 条、合计 slug 63 → **64**；`DEFAULT_RATINGS` 新增 `gemini-4-neon: 10`；`window.SITES` 把 Gemini 整组（含新条目）提到数组最前，排在 GPT（OpenAI ChatGPT）之前；首页 title/meta/副标题计数 52，「更新至 2026-11-19」。
- 线上核验：专属域首页 `text/html`、`sites-data.js` `application/javascript`（`"slug"` 64 次、首个为 `gemini-4-neon`）、新页面 `-L` 为 200 `text/html`（不带 `-L` 返回 308 属 clean URL 规范化）、新 PNG `image/png`（188815 B）、新 WebP `image/webp`（150998 B，MD5 与本地一致）、`app.js` 含 `'gemini-4-neon': 10`。生产域日期 2026-11-19、计数 52、slug 64、两张新图 content-type 正确。
- 真实浏览器（CDP 9309，禁用缓存，本地 8137 与专属域各跑一遍）：52 张 2D 卡片、第一分类 Gemini / 第二分类 GPT、首张卡片 `gemini-4-neon`（10 分 / 5 满星）、chips 顺序 全部→Gemini→GPT→A/Claude→DeepSeek、静态 1280×900 与动图 640×400 均加载完成、查看器当前帧 `sites/gemini-4-neon.html`、2D→3D→2D 为 52/12/52、横向溢出 0、console 错误 0、失败请求 0。
- 报告见 `01-ProjectDoc/1119-1730-Gemini4Neon收录与分组前置报告.md`，验收脚本 `03-TempScr/1119-1720-Gemini4Neon收录验收.js`，部署日志 `02-TempFiles/1119-1730-Gemini4Neon部署日志.txt`。

## 2026-11-20 09:30 知识截止→发布时间部署记录

- 部署专属域 `https://26fca3ff.peilika.pages.dev`，上传 **4 个文件**（`index.html`、`sites-data.js`、`assets/app.js`、`assets/style.css`）；生产域 `https://peilika.pages.dev` 同步生效（刚部署时无 query 命中边缘旧缓存，用 `?v=<ts>` 回源确认是新版，稍后无 query 也刷新为新版）。
- 变更：`sites-data.js` 64 条的 `cutoff` 整体换成 `published`（OpenRouter `created`，UTC 日期）；卡片 / 查看器徽标改为「发布 YYYY-MM-DD」，`.cutoff-badge` → `.published-badge`；`params` 破折号统一「未公开」；首页「更新至 2026-11-20」。
- 线上核验：专属域首页 `text/html`、`sites-data.js` `application/javascript`（`"published"` 64 处）、`app.js` `application/javascript`（含 `viewerPublished` 与 `发布 ${escapeHtml(s.published)}`）、`style.css` `text/css`；生产域日期 2026-11-20、`published` 64 处。
- 真实浏览器（CDP 9310）本地 8137 与专属域各跑一遍：52 卡 / 49 徽标、3 条未公开不渲染、查看器有值/无值两种状态正确、3D 12 徽标、2D→3D→2D 52/12/52、展厅 console 错误 0、失败请求 0、横向溢出 0。
- 报告见 `01-ProjectDoc/1120-0900-发布时间字段替换报告.md`，部署日志 `02-TempFiles/1120-0930-发布时间部署日志.txt`。
