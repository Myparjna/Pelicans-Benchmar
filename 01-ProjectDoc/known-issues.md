---
document: known-issues.md
generated: 2026-10-06 00:46
client_level: developer
---

# 已知问题与技术债

> 这是交接中最有价值的文档。宁可多写，不可隐瞒。

## 已知 Bug

- **Cloudflare Pages 会让缺失文件返回 200**（SPA fallback 行为）→ 缩略图/页面 404 时浏览器拿到 HTML 当图片渲染，表现为「裂图」，而 `curl` 状态码是 200。
  - 影响：曾据此误判部署成功；实际是 `04-OpsDev/deploy-pages.sh` 只复制了 `*.png`，`*.webp` 从未上传。
  - 绕过：验证一律校验 `content-type`（`image/png` / `image/webp`），不要只看状态码。脚本已补齐 `cp thumbs/*.webp`。
  - 相关文件：`04-OpsDev/deploy-pages.sh:17-18`。
- **评分在查看器里改了、展厅卡片不更新**（已修）→ 根因是同步函数查询 `.rating`，实际类名是 `.star-rating`，永远查不到；另有一次绑定丢失导致卡片星星刷新后点不动。
  - 影响：表现为「打分没保存」，其实 localStorage 已写入。
  - 已修：统一 `applyRating/saveRating/refreshCardRating` 入口。
  - 相关文件：`assets/app.js`（评分模块）。
- **`wrangler pages deploy` 偶发 `fetch failed`** → 本机网络瞬断，非配置问题。
  - 影响：部署中断，输出里只有 wrangler 的报错提示，容易误判为凭据失效。
  - 绕过：直接重跑 `bash 04-OpsDev/deploy-pages.sh`（历史多次重试即成功）。日志在 `~/.wrangler/logs/wrangler-*.log`。
- **SVG `clip-path` 跟随自身 `transform`**（模型产出页面内的坑，非展厅代码）→ 给滚动组加 `clip-path` 会导致内容整体消失。
  - 绕过：把 `clip` 放到外层无位移的 `<g>` 上。
  - 相关文件：`hy4preview-10月5日-1715-鹈鹕白天骑自行车动画.html`。
- **无头 Chrome 截图会冻结 CSS 过渡**：验证天气切换等过渡态时，截图看到的是过渡中间态（如半透明伞、未变灰的天空），不代表真实浏览器行为。
  - 绕过：生成一份禁用 transition 的副本来截最终态。

## 未完成功能

- **5 个新模型的 `channel` 元数据未确认**：`grok-4-7`、`deepseek-v4-1-flash`、`mimo-v2-6`、`mimo-v2-6-pro`、`minimax-m3-1` 的渠道值暂为 `未公开`（界面已隐藏渠道标签，数据仍留占位）。
- **3D 模式条目无默认评分基线**：`DEFAULT_RATINGS` 只覆盖 2D 的 52 条，12 条 3D 条目首次打开时为未打分态，需人工打分。
- **模型规格字段有部分「未公开」**：闭源模型的 `params`（参数规模）检索不到时填「未公开」，只有能查证的才填实数（如 Hy4 preview 770B/A49B、Step 5 Preview 600B/A27B、DeepSeek V4.1 Flash 552B/A8B）。`published`（发布时间）有 3 条 OpenRouter 未收录（`kimi-k2-8`、`seed-2-1-pro-0915`、`doubao-expert`），数据里填「未公开」，卡片与查看器直接不渲染该徽标。
- **评分只在本机生效**：无后端，换浏览器/设备看不到评分；展厅的排序与导出入口已下线，无跨设备同步手段。

## 技术债

- **渠道标签代码残留**：界面已移除 `channel-badge` 渲染与查看器徽章，但 `channelClass()`（app.js:43）与 `.channel-badge.ch-*`（style.css 约 340-353 行的十余条配色）仍是无引用死代码，未清理。
- **临时目录重复**：`TempScr/`、`TempFiles/`（早期）与 `03-TempScr/`、`02-TempFiles/`（现行）并存，旧目录里的 `.mjs` 脚本（如 `build-sites-copies.mjs`、`shot-one.mjs`）已不再使用，且旧文档仍在引用它们，容易误导。
- **`02-TempFiles/chrome-profile-*`**：Chrome 调试 user data dir 留在项目内，体积大且被扫描器误判为项目内容（误报 Make/Ninja/Arduino/局域网绑定等线索）。
- **~~根目录堆积大量中文名原始 HTML~~**（2026-10-31 已整理）：原件统一收进 `models/`（按条目标识命名）、3D 原件收进 `models/3d/`，`Trash/`、`3D鹈鹕测试/` 等旁支目录已合并为编号目录。`02-TempFiles/`、`99-Trash/` 已进 `.gitignore`，不参与推送。
- **无自动化测试**：全部依赖人工 + 一次性 CDP 脚本，脚本命名带日期且散在 `03-TempScr/`，没有统一入口（见 regression-test.md）。
- **首页计数与日期文案手工维护**：`index.html` 里的「52 个模型/版本生成效果对比」和「更新至 2026-11-20」是手改的，增删条目时必须同步改计数 + 日期 + 排序，否则与数据不一致（已因此被返工过一次）。
- **缩略图脚本用绝对路径且改一次动一次**：`03-TempScr/10月5日-1815-生成展厅缩略图.py` 的 `SLUGS` 是硬编码列表，每次新增都要往里塞 slug。
- **两套数据集各自独立、无去重**：3D 条目是独立数组 `window.SITES_3D`，与 2D 的同名模型条目不共享评分与元数据；若之后要「同一模型 2D/3D 对照」，需要额外建关联字段。
- **原始抓帧备份质量参差**：`02-TempFiles/backup-webp-1118-1720/` 中曾存在两类坏帧 —— 天气切换瞬间的全白帧（`gpt-6-1-sol` 原始 7 帧的 #3）与错误视口导致只拍到页面顶部的裁剪帧（`gpt-5-6-luna-codex` 原始 40 帧均为 640×360 顶部文字）。2026-11-19 已用 `03-TempScr/1119-1645-重抓两页动图帧.py` 与 `03-TempScr/1119-1650-重建两张异常动图.py` 重抓并覆盖备份与正式动图。后续全量重跑 `1119-1410-平滑重编码动图.py` 前，须先逐帧检查源帧并确认备份目录里这两个文件仍是 1280×900 / 8 帧的新版本。该备份目录已被 `.gitignore` 排除，不在版本控制内，修复的复现路径依赖上述两个脚本。
- **评分会被本机旧基线覆盖**：`loadRatings()` 是 `Object.assign({}, DEFAULT_RATINGS, localStorage)`，浏览器里存过的旧值会盖掉新基线。改 `DEFAULT_RATINGS` 后本机看不到变化属正常，需清 `localStorage` 键 `peilika_ratings_v1` 或用无痕窗口验证。
- **交接文档验收基线版本落后**：`01-ProjectDoc/.handoff/analysis-report.json` 的 `schema_version` 为 3（2026-10-05 生成），当前 project-handoff 技能脚本 3.4.0 的 `require_schema` 要求 ≥4。用 `verify_handoff.py --check-only` 可完成静态验收；若要走标准验收并推进基线，需先重跑一次完整扫描升级报告。2026-11-13 增量更新采用 `--check-only`，`analysis-report.verified.json` 的文档摘要未推进。

## 安全注意项

- 站点完全公开、无鉴权，任何人可访问全部 64 个模型产出页面（这是设计如此）。
- 仓库与部署包内**无密钥、无 token、无 `.env`**；部署凭据仅在本机 `~/.wrangler/`。
- 各模型产出的页面内引用了第三方 CDN（three.js 等，见 architecture.md 外部资源表），展厅以 iframe 加载它们且**未设 `sandbox` 属性**，被对比页面可执行自身脚本。
- 未做专业安全审计。

## 变更记录（近期）

| Git | 内容 |
|---|---|
| `be2f843` | 替换 Kimi K3 页面为 `kimik3.html`；下架 4 个 DeepSeek (0424) 旧条目 → 45 个；按导出 JSON 更新默认评分基线 |
| `eb4a790` | 网格 `auto-fill` → `auto-fit`（后已被用户否掉并撤回） |
| `95f8605` | 撤回 auto-fit；新增相邻小分类合并成一行（后改为显式配置） |
| `836a0d1` | 合并 band 标题改为随组占位，标题落在自己卡片上方 |
| `e7dad11` | 移除卡片与查看器的渠道标签、搜索中的渠道字眼 |
| `6b67e47` | 按方案 A 重排 14 个分类顺序；并列改为 `CATEGORY_BANDS` 显式配置 |
| `07daafa` | 首页「更新至」日期修正为 2026-10-31 |
| `dff5806` | `Space Bunny` 条目更名为 `MiniMax M3.1 Flash` 并归入 MiniMax 分类（原「Space Bunny」为内部代号，已下线） |
| `8016eff` | 仓库结构整理：模型原件统一收进 `models/` 按条目标识命名，3D 原件归入 `models/3d/`；重复目录合并为编号目录 |
| `e0666bf` | 新增 3D 展示模式：`window.SITES_3D` 12 条独立数据集 + 顶部 2D/3D 切换，卡片/缩略图/分类/提示词/查看器同步切换 |
| `1f75832` | 完善交接文档并新增 `AGENTS.md`：同步 48+12 数据集与 2D/3D 模式说明、修正各处旧计数、补 3D 模式回归项与变更记录 |
| `a4aa4b1` | 收录「混元 HY4 正式版」（slug `hy4`，`DEFAULT_RATINGS` 10 分）置于「腾讯 · 混元」分类首位，`hy4-preview`（8 分）保留；`window.SITES` 49 条、`window.SITES_3D` 12 条，slug 合计 61 个；首页计数 49 与「更新至 2026-11-04」同步；部署 `296307a5` 已线上校验 |
| `825cde2` | 增量更新交接文档：同步 `window.SITES` 49 条 + `window.SITES_3D` 12 条（合计 61 个 slug）与混元 HY4 正式版条目、10 分评分基线、CDP 9307 校验证据及部署 `296307a5` 线上校验记录；修正架构文档过时行号与路径、首页标题与描述的模型计数 |
| `a1f337b` | 收录「Gemini 4 Hydrogen」（slug `gemini-4-hydrogen`，`DEFAULT_RATINGS` 10 分），置于 Gemini 分类 `gemini-4-argon` 之后，`channel` 与 `params` 为「未公开」；原件 `models/gemini-4-hydrogen.html`、展厅副本 `sites/gemini-4-hydrogen.html`、8 帧缩略图 `thumbs/gemini-4-hydrogen.png` 与 `.webp` 已生成；`window.SITES` 50 条、`window.SITES_3D` 12 条、slug 合计 62 个；首页 title、meta description、副标题 50 个模型与「更新至 2026-11-13」同步；部署 `cd72ad24` 已线上校验 |
| 2026-11-13 晚间 | 替换 2D 提示词为带 agent 约束的新版本（顶部与查看器四处静态文案 + `MODE_META` 同步）；下线「按评分排序」「导出评分」入口与相关死代码/样式；GitHub 图标移至 Header 右上角；实现渐进式分批渲染、图片 eager/lazy + fetchpriority + decoding、卡片 `content-visibility`、事件委托、搜索防抖、chip 状态更新、CDN `preconnect`。CDP 验收见 `03-TempScr/1113-2210-性能优化与交互验收.js` |
| `f71b9eb` | 修复 `gpt-6-1-sol`（原始帧含天气切换全白帧，补帧后长时间淡白）与 `gpt-5-6-luna-codex`（原始帧为 640×360 页面顶部裁剪，未拍到插画）两张动画缩略图：从 `sites/` 重抓 8 帧完整截图，覆盖 `02-TempFiles/backup-webp-1118-1720/` 备份并按既有规格重建 640×400 / 130ms 动图；静态 PNG 未改动。新增 `03-TempScr/1119-1645-重抓两页动图帧.py`、`03-TempScr/1119-1650-重建两张异常动图.py`、`03-TempScr/1119-1700-两张动图修复验收.js`。63 张动图合计由 7.39 MB 降至 7.32 MB；数据集计数不变（51 条 2D + 12 条 3D）。部署 `c9fcc8b4` 已在本地、部署专属域与生产域三处 CDP 校验通过 |
| 2026-11-19 17:30 | 收录「Gemini 4 Neon」（slug `gemini-4-neon`，`DEFAULT_RATINGS` 10 分）：原件 `C:\Users\mypra\Desktop\【工作归档】\2025-04-14-江北智慧公厕\1119-1645-鹈鹕骑自行车动画.html` 原样复制为 `models/gemini-4-neon.html` 与 `sites/gemini-4-neon.html`（MD5 一致，未改内容）；8 帧抓图 + `1119-1410-平滑重编码动图.py` 生成 640×400 / 130ms / 24 帧动图，原始帧备份进 `02-TempFiles/backup-webp-1118-1720/`。按用户要求把 Gemini 整组（含新条目）提到 `window.SITES` 数组最前，排在 GPT（OpenAI ChatGPT）之前，未改 `CATEGORY_BANDS` 与渲染函数。2D 51→52、slug 63→64、动图 7.32→7.46 MB，首页计数与「更新至 2026-11-19」同步。新增 `03-TempScr/1119-1715-Gemini4Neon收录与Gemini分组前置.py`、`1119-1720-Gemini4Neon收录验收.js`、`1119-1725-同步收录与分组前置文档.py`。部署 `63604b43` 已在本地、部署专属域与生产域三处校验通过 |

- **被展示页面自身的 JS 报错不算展厅故障**：`sites/kimi-k3-1-pro.html` 第 838 行读取 `undefined.key` 抛 TypeError，打开 `kimi-k2-8` 卡片时查看器预加载相邻帧会触发；按「禁止修改原件」规则不修。CDP 验收脚本需按 `exceptionDetails.url` 是否落在 `sites/*.html` 区分展厅错误与源页面错误。
| 2026-11-20 09:30 | 按用户要求去掉「知识截止」，卡片与查看器徽标改为发布时间 `published`：数据源 OpenRouter `/api/v1/models` 的 `created`（UTC，478 个模型），55 条精确 / 6 条同系列 / 3 条未公开（不渲染徽标）；`cutoff` 字段、`.cutoff-badge` 样式与「截止」文案全部移除；`params` 破折号统一「未公开」（15 条）；首页「更新至 2026-11-20」。新增 `03-TempScr/1120-0900-替换为OpenRouter发布时间.py`、`1120-0910-发布时间徽标验收.js`、`1120-0915-控制台异常诊断.js`。部署 `26fca3ff` 已在本地、专属域与生产域三处校验通过 |

> 更早历史见 [legacy/PROJECT_HANDOFF.md](./legacy/PROJECT_HANDOFF.md)（24 卡时代记录，计数已过时）。
