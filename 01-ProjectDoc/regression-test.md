---
document: regression-test.md
generated: 2026-10-06 00:46
updated: 2026-11-20
client_level: developer
---

# 回归测试说明

## 测试现状

- 测试配置: 未检测到（无 jest/vitest/pytest 配置）
- 测试目录: 未检测到
- 测试文件数: 0

项目**没有任何自动化测试**。质量保障全部靠：一次性 CDP 脚本（真实浏览器模拟操作）+ 无头 Chrome 截图 + 线上 `curl` 校验。这些脚本写在 `03-TempScr/`，命名带日期，按需改后运行，不是可持续回归套件。

⚠️ 下文区分「检测到」「已执行」「执行通过」：只有标注**已执行并通过**的才是真跑过的。

## 回归范围

| 业务流程/模块 | 风险 | 验证方式 | 通过标准 | 证据位置 |
|---|---|---|---|---|
| 2D 展厅渲染（52 卡片、分类顺序、并列 band） | 高 | 无头 Chrome dump-dom + 整页截图 | 卡片数=52、section 数=14、merged-band=3、标题顺序与配置一致（首个分类为 Gemini） | `02-TempFiles/reorder-full.png`、`02-TempFiles/reorder-lower.png` |
| **2D/3D 模式切换** | 高 | CDP 点击 `.mode-btn[data-mode="3d"]` 后读 DOM | 卡片数=12、缩略图全部加载、`aria-pressed` 切换、副标题与提示词文案同步、查看器 iframe 指向 `sites/3d-*.html`、计数 `1 / 12` | `03-TempScr/1031-1835-模式切换校验.js`（已执行并通过） |
| 3D 展厅渲染（12 卡片） | 中高 | CDP + 整页截图 | 卡片数=12、无裂图、`thumbs/3d-*.webp` 全部 `image/webp` | `03-TempScr/1031-1835-模式切换校验.js` |
| 缩略图（png/webp） | 高 | 线上逐个校验 `content-type` | 全部 `image/png` / `image/webp`（状态码 200 不可信，见 known-issues） | 部署后 curl 抽查 |
| 打分与卡片同步 | 高 | CDP 合成点击：查看器打分 → 关闭 → 读卡片分数 | 卡片分数与查看器一致，刷新后保持 | `03-TempScr/10月5日-2110-展厅查看器交互校验.js`（已执行并通过） |
| 查看器二次打开 / 连续翻页预加载 | 中高 | CDP 脚本 | 二次打开不串页、翻页命中预加载帧 | `03-TempScr/10月5日-2120-查看器二次打开复测.js`（已执行并通过） |
| 分类筛选与搜索 | 中 | 人工点击 | chip 过滤正确、搜索命中 | 人工验证（无脚本留存） |
| 数据完整性 | 高 | Node 载入 `sites-data.js` 核对文件存在性 | `SITES`=52 条、`SITES_3D`=12 条、缺失文件 0 | `03-TempScr/10月5日-2335-本次改动冒烟.js`（已执行并通过，针对 2D） |
| 部署产物 | 高 | 线上 curl 校验首页计数、数据条数、资源 content-type | 首页计数 52、`"slug"` 出现 64 次、`thumbs/gemini-4-hydrogen.png` 与 `thumbs/gemini-4-hydrogen.webp` 的 content-type 分别为 image/png / image/webp、`sites/gemini-4-hydrogen.html` 200 text/html、`assets/app.js` 含 `'gemini-4-hydrogen': 10` | 部署 `296307a5`（2026-11-04）与 `cd72ad24`（2026-11-13，本次）线上校验已执行并通过；每次部署后执行 |
| 混元 HY4 正式版收录校验（2026-11-04） | 高 | CDP（端口 9307）+ Node 数据完整性脚本 | hy4 卡片在位、显示 10 分、缩略图懒加载后 naturalWidth=1280、副标题 49、日期正确；`SITES`=49 / `SITES_3D`=12 / 缺失 0；`[data-slug]` 每条出现 2 次（卡片 + 查看器槽位） | `03-TempScr/1104-1409-hy4正式版收录校验.js`（已执行并通过，CDP 端口 9307，`userDataDir=02-TempFiles/chrome-profile-鹈鹕展厅校验-9307`） |
| Gemini 4 Hydrogen 收录校验（2026-11-13） | 高 | CDP（端口 9307，含真实鼠标点击）+ Node 数据完整性脚本 | 数据完整性 `SITES`=50 / `SITES_3D`=12 / 缺失 0、`node --check` 通过；去重后 50 张卡片、Gemini 组顺序 argon→hydrogen→3.8、hydrogen 卡片显示 10 分、缩略图懒加载 1280×900、subtitle 与 title 均为 50、日期 2026-11-13、切 3D 后 12 张、控制台 0 报错；查看器打开 `Gemini 4 Hydrogen` / `44 / 50`、当前帧 `sites/gemini-4-hydrogen.html`、三帧预加载为 argon、hydrogen(current)、gemini-3-8；点下一页到 `Gemini 3.8 Flash` / `45 / 50` 并命中预加载帧、Esc 正常关闭 | `03-TempScr/1113-2124-gemini4hydrogen收录校验.js`、`03-TempScr/1113-2128-查看器真实点击补测.js`（均已执行并通过，CDP 端口 9307，`userDataDir=02-TempFiles/chrome-profile-鹈鹕展厅校验-9307`） |
| 两张异常动图修复校验（2026-11-19） | 中高 | CDP（端口 9308，禁用磁盘缓存）+ 逐帧像素统计 + 线上 curl | 本地 8137、部署专属域 `c9fcc8b4`、生产域三处均通过：51 张卡片、`gpt-6-1-sol` 与 `gpt-5-6-luna-codex` 的 `thumb-static` 1280×900 与 `thumb-anim` 640×400 全部 `complete=true`、2D→3D→2D 为 51/12/51、控制台 0 报错、0 失败请求；两张新动图逐帧无全白帧（mean≈204/209、std≈31/36）且鹈鹕插画完整；线上两张 webp 为 `image/webp`（43882B / 52122B），生产域 MD5 与本地一致 | `03-TempScr/1119-1700-两张动图修复验收.js`（已执行并通过，CDP 端口 9308，`userDataDir=02-TempFiles/chrome-profile-鹈鹕展厅校验-9308`）、`02-TempFiles/1119-1700-修复后卡片截图.png`、`02-TempFiles/1119-动图诊断/` 逐帧拼图 |
| 性能优化与交互回归（2026-11-13） | 高 | CDP（端口 9307，禁用磁盘缓存）+ 真实鼠标点击 + 移动端视口模拟 | 50 张卡片 / 14 个空网格槽位 / 11 个 section；eager 6 张 + lazy 44 张、`fetchpriority=high` 6 张、`decoding=async` 50 张、动画 webp 全部未预载；`content-visibility=auto`、`contain-intrinsic-size=auto 340px` 生效、首屏长任务 0 个；排序与导出按钮及 footer 文案均已移除；顶部与查看器提示词均为新版且切 3D 同步；GitHub 图标右上角且不与控件重叠；分类筛选 Gemini=6、搜索防抖后 hydrogen=1；查看器打开/翻页/Esc 正常；打分 7 分同步写入 localStorage；390×844 无横向溢出、图标不压标题；控制台 0 报错 | `03-TempScr/1113-2210-性能优化与交互验收.js`（已执行并通过；`net::ERR_ABORTED` 为 `canceled: true`，属关闭查看器时取消 iframe 请求） |
| Gemini 4 Neon 收录与 Gemini 分组前置校验（2026-11-19） | 高 | CDP（端口 9309，禁用磁盘缓存）+ Node 数据完整性 + 首屏截图 | `SITES`=52 / `SITES_3D`=12 / 缺失 0、`node --check` 通过；52 张 2D 卡片、第一分类 Gemini、第二分类 GPT、首张卡片 `gemini-4-neon`（10 分 / 5 满星）、title 与 subtitle 均为 52、「更新至 2026-11-19」、chips 顺序 全部→Gemini→GPT→A/Claude→DeepSeek；静态 1280×900 与动画 640×400 均 `complete=true`；查看器当前帧 `sites/gemini-4-neon.html`；2D→3D→2D 为 52/12/52；横向溢出 0、console 错误 0、失败请求 0 | `03-TempScr/1119-1720-Gemini4Neon收录验收.js`（已执行并通过，CDP 端口 9309）、`02-TempFiles/1119-1720-Gemini4Neon首屏.png` |
| 发布时间徽标替换校验（2026-11-20） | 高 | CDP（端口 9310，禁用磁盘缓存）+ Node 数据完整性 + 线上 curl | 64 条 `published`（55 精确 / 6 同系列 / 3 未公开）、`cutoff` 残留 0、破折号残留 0；2D 52 卡 / 49 个「发布 YYYY-MM-DD」徽标、3 条未公开卡片无徽标；首卡 `未公开` + `发布 2026-11-18`、legacy `.cutoff-badge` 0、画廊无「截止」字样；查看器有值显示「发布 2026-11-18」/ 无值 `display:none`；3D 12 卡 / 12 徽标、2D→3D→2D 为 52/12/52；「更新至 2026-11-20」；展厅 console 错误 0、失败请求 0、横向溢出 0；源页面 `kimi-k3-1-pro.html:838` 的 TypeError 单独归类，不修改原件 | `03-TempScr/1120-0910-发布时间徽标验收.js`（已执行并通过，CDP 端口 9310）、`03-TempScr/1120-0915-控制台异常诊断.js`、`02-TempFiles/1120-0910-发布时间首屏.png` |

## 自动化测试

```bash
# 无自动化测试套件可跑。下面的命令是「已实际执行过」的等价校验步骤（在项目根目录执行）：

# 1) 静态语法检查（已执行并通过，最近一次 2026-11-19）
"C:/Users/mypra/.workbuddy/binaries/node/versions/22.22.2-6/node.exe" --check assets/app.js

# 2) 数据完整性：两套数据集条目数与资源文件存在性（已执行并通过，52 + 12 条 / 缺失 0；最近一次 2026-11-20）
"C:/Users/mypra/.workbuddy/binaries/node/versions/22.22.2-6/node.exe" -e "
global.window={}; const fs=require('fs');
eval(fs.readFileSync('sites-data.js','utf8'));
for (const key of ['SITES','SITES_3D']) {
  const s = window[key] || [];
  const miss = s.filter(x => !fs.existsSync(x.src) || !fs.existsSync(x.thumb));
  console.log(key, s.length, 'missing=' + miss.length, miss.map(m=>m.slug).join(','));
}
"

# 3) XML/结构校验（未执行）：当前没有 HTML 校验命令，靠浏览器渲染无报错间接保证
```

- 执行日期：2026-10-05 至 2026-11-20（多次迭代）。
- 结果：上述 1、2 通过；第 3 项未执行。
- CDP 校验脚本（`03-TempScr/10月5日-2110/2120/2125/2335-*`、`03-TempScr/1031-1835-模式切换校验.js`、`03-TempScr/1104-1409-hy4正式版收录校验.js`、`03-TempScr/1113-2124-gemini4hydrogen收录校验.js`、`03-TempScr/1113-2128-查看器真实点击补测.js`、`03-TempScr/1113-2210-性能优化与交互验收.js`、`03-TempScr/1119-1700-两张动图修复验收.js`、`03-TempScr/1119-1720-Gemini4Neon收录验收.js`、`03-TempScr/1120-0910-发布时间徽标验收.js`）在 Chrome 9303/9306/9307/9308/9309/9310 端口实例上执行并通过，脚本本身仍在目录里可重跑（需先起本地服务并手动启动带 `--remote-debugging-port=<port>` 的 Chrome）。

## 人工与真实软件验证

| 步骤 | 预期结果 | 实际结果 | 证据 |
|---|---|---|---|
| 本地起服务打开首页 | 52 张卡片、无裂图、分类顺序正确 | 通过 | `02-TempFiles/reorder-full.png`（1440×5600 整页） |
| 点击顶部 3D 按钮 | 切到 12 张体素版本卡片、文案与提示词同步 | 通过 | `03-TempScr/1031-1835-模式切换校验.js` 输出 |
| 点击卡片打开查看器 | iframe 加载原页面；红色关闭按钮；序号 `n / 50`（3D 为 `n / 12`） | 通过 | `02-TempFiles/viewer-open-功能验收.png` |
| 查看器打分 7 → 改 9 → 关闭 | 展厅卡片同步显示 9 | 通过（修复后） | 2110 脚本输出 |
| 连续翻页 3 次 | 命中预加载帧、无白屏 | 通过 | 2120 脚本输出 |
| 移动端竖屏 390×844 | 单列、无横向溢出 | 通过（较早批次验证） | `02-TempFiles/mobile-390x844.png` |
| 线上首页与数据 | 计数 51、`sites-data.js` 含 51 + 12 条（slug 63 个）、「更新至 2026-11-18」 | 通过 | 部署 `cd72ad24`（2026-11-13）线上 curl 输出 |
| 线上首页与数据（2026-11-19 本轮） | 计数 52、`"slug"` 出现 64 次且首个为 `gemini-4-neon`、「更新至 2026-11-19」、新 PNG/WebP content-type 正确 | 通过 | 部署 `63604b43` 专属域 + 生产域 curl 输出、`02-TempFiles/1119-1730-Gemini4Neon部署日志.txt` |

## 测试数据与环境

- 浏览器：系统 Chrome（`C:\Program Files\Google\Chrome\Application\chrome.exe`），无头模式 `--headless=new`。
- 调试端口：9033/9303/9304/9305/9306/9307/9308/9309/9310（本项目惯用；9310 为 2026-11-20 发布时间徽标验收所用端口（配 `02-TempFiles/chrome-profile-鹈鹕展厅校验-9310`）；9309 为 2026-11-19 Gemini 4 Neon 收录验收所用端口；9308 为 2026-11-19 两张动图修复验收所用端口，配 `02-TempFiles/chrome-profile-鹈鹕展厅校验-9308`；9307 为 2026-11-04 hy4 收录校验及 2026-11-13 Gemini 4 Hydrogen 收录校验所用端口，复用 `02-TempFiles/chrome-profile-鹈鹕展厅校验-9307`；9300/9302 常被其他项目占用，用前先探测，每个实例配独立 `userDataDir`）。
- 本地服务：`python -m http.server 8137 --bind 127.0.0.1`（跑脚本前先 curl 探活，临时服务会随终端退出）。
- 运行时：托管 Node 22.22.2-6、托管 Python 3.13（venv 含 Pillow）。
- 测试数据：`sites-data.js`（`window.SITES` 52 条 + `window.SITES_3D` 12 条，合计 64 个 slug）真实数据；评分基线 `C:/Users/mypra/Desktop/peilika-ratings-2026-10-05.json`（不含密钥）。
- 备份：改动前会 `cp sites-data.js 02-TempFiles/sites-data.backup*.js`。

## 发布前最小回归清单

- [ ] `node --check assets/app.js` 通过
- [ ] 数据完整性脚本：`SITES` 52 条、`SITES_3D` 12 条、缺失文件 0
- [ ] 本地起服务，2D 首页卡片数 = 52、无裂图
- [ ] 切到 3D：卡片数 = 12、缩略图全加载、副标题/提示词同步、查看器 `src` 为 `sites/3d-*.html`
- [ ] 分类顺序与并列 band 与 `CATEGORY_BANDS` 配置一致（dump-dom 或截图）
- [ ] 打开任一查看器：能加载、翻页正常、Esc 关闭、红色按钮在位
- [ ] 打分 → 关闭 → 卡片同步；刷新页面评分仍在
- [ ] 移动端视口（390×844）无横向溢出
- [ ] 渐进式渲染：卡片分批插入完成、`loading`/`fetchpriority`/`content-visibility` 生效、控制台无报错
- [ ] 顶部与查看器提示词一致，切换 2D/3D 后同步
- [ ] `index.html` 的计数文案与「更新至」日期已同步改
- [ ] 卡片 / 查看器显示「发布 YYYY-MM-DD」，无 `cutoff` 徽标与「截止」字样；未查到发布时间的 3 条不渲染徽标
- [ ] 部署：`bash 04-OpsDev/deploy-pages.sh` 成功
- [ ] 线上校验：首页计数、`sites-data.js` 条数、`thumbs/*.webp` 的 `content-type`（**不要只看状态码**）
- [ ] 回滚预案：记住上一个正常部署 ID（控制台 Rollback）
- [ ] `git commit` + `git push` 涉及文件

## 已知测试缺口

- **无自动化回归套件**：所有验证都是一次性脚本/人工，改动后不能一键回归。建议补一个统一的 `node 03-TempScr/regress.js`（起服务 + CDP 跑核心流程 + 断言，覆盖 2D 与 3D 两套）。
- **未覆盖**：键盘操作（←/→/Esc 的完整路径）、搜索与筛选的边界（空结果、特殊字符）、iframe 内页面自身报错、`content-visibility` 在超长页面滚动时的布局跳动。
- **3D 模式未做移动端与评分回归**：只验证了切换与查看器，3D 卡片在 390×844 下的表现、3D 条目打分后刷新是否保持，尚未跑过。
- **长任务观测存在偶发抖动**：本地禁用缓存复测为 0 个 >50ms 长任务；线上专属域 `1f47bd49` 偶发 1-2 个（99ms 归因 `iframe`、79ms 归因 `window`），与 CDN 图标字体及查看器 iframe 页面自身脚本相关，非展厅渲染路径的持续开销。
- **无法在本机验证**：Cloudflare 生产环境行为（边缘缓存生效时间、真实用户网络下的 CDN 图标加载）。
- **模型产出页面自身质量**未做自动检查（只人工看截图），各页面可能自带 JS 错误或外链失效。
- **缩略图生成未纳入回归**：重跑脚本后只人工抽查几张，没有批量尺寸/帧数校验。
