# 2026-11-19 Gemini 4 Neon 收录与 Gemini 分组前置报告

## 需求

1. 把 `C:\Users\mypra\Desktop\【工作归档】\2025-04-14-江北智慧公厕\1119-1645-鹈鹕骑自行车动画.html` 复制进项目并收录进 2D 展厅，命名「Gemini 4 Neon」，打满分（10 分）。
2. Gemini 分类整体移到第一位，排在 OpenAI ChatGPT（GPT 分类）之前。

展厅职责边界不变：**只做收录 → 缩略图 → 数据登记 → 部署校验**，没有自行编写或改动任何被展示页面的 HTML。

## 一、原件归档

| 项 | 值 |
|---|---|
| 源文件 | `C:\Users\mypra\Desktop\【工作归档】\2025-04-14-江北智慧公厕\1119-1645-鹈鹕骑自行车动画.html`（50,818 B） |
| 原件 | `models/gemini-4-neon.html` |
| 展厅副本 | `sites/gemini-4-neon.html` |
| MD5 | `c4bd4cb2b1b6980e6556a5ebe4209d10`（三个文件一致，内容未改） |
| 页面自带标题 | `鹈鹕骑自行车 · 白日天气漫游` |

## 二、缩略图

- `03-TempScr/10月5日-1815-生成展厅缩略图.py` 的 `SLUGS` 改为 `gemini-4-neon`，8 个虚拟时间点抓帧，输出 `thumbs/gemini-4-neon.png`（1280×900，184 KB）与原始 `thumbs/gemini-4-neon.webp`（1280×900 / 8 帧 / 182 KB）。
- 重编码前逐帧检查：8 帧 mean≈173~175、stddev≈50~51、帧间差 4.69~6.36，**无全白帧、无顶部裁剪**。
- 原始帧备份到 `02-TempFiles/backup-webp-1118-1720/gemini-4-neon.webp`，再用 `03-TempScr/1119-1410-平滑重编码动图.py --slugs gemini-4-neon` 统一为全库规格：**640×400 / 130ms / loop=0 / 24 帧 / 147 KB**。全库动图 64 张合计 **7.46 MB**（原 7.32 MB）。

## 三、数据登记与分组前置

`03-TempScr/1119-1715-Gemini4Neon收录与Gemini分组前置.py` 以 JSON 无损重组 `sites-data.js`（重组前后格式逐字节一致）。新条目：

```json
{
  "file": "models/gemini-4-neon.html",
  "slug": "gemini-4-neon",
  "category": "Gemini",
  "model": "Gemini 4 Neon",
  "channel": "未公开",
  "thumb": "thumbs/gemini-4-neon.png",
  "src": "sites/gemini-4-neon.html",
  "params": "未公开",
  "cutoff": "—",
  "released": 1795079874
}
```

`released` 为 2026-11-19 17:17 +0800，取自 `date +%s`。字段写法与 `gemini-4-argon` / `gemini-4-hydrogen` 一致。

**分组前置**：把 `window.SITES` 里全部 6 条 Gemini 条目连同新条目整体移到数组最前，新条目放该组首位；其余 45 条保持原相对顺序。`window.SITES_3D`（12 条）未改，`CATEGORY_BANDS` 与渲染函数未改。

| 位置 | 改前 | 改后 |
|---|---|---|
| 第 1 个分类 | GPT（8 条） | **Gemini（7 条）** |
| 第 2 个分类 | A/Claude | **GPT** |
| 第 13 个分类 | Gemini（6 条） | MiniMax |
| 首张卡片 | `gpt-6-2-astra` | **`gemini-4-neon`** |

分类顺序完全由数组顺序决定，筛选 chip 与查看器翻页顺序同源，因此三者同步变化。

## 四、评分与首页文案

- `assets/app.js` 的 `DEFAULT_RATINGS` 新增 `'gemini-4-neon': 10`（本机 localStorage 旧值会覆盖基线，验收使用禁用缓存的独立 Chrome profile）。
- `index.html` 四处同步：`<title>` 51→**52**、meta description 51→**52**、`<h1>` 更新至 **2026-11-19**、副标题 51→**52**。

## 五、校验结果

| 项目 | 结果 |
|---|---|
| 数据完整性 | `SITES` **52** 条 / `SITES_3D` **12** 条 / 合计 **64** slug 且唯一；`src`/`thumb`/`webp` 缺失 **0** |
| `node --check assets/app.js` | 通过 |
| 本地 8137 CDP（9309） | 52 张卡片、第一分类 Gemini、第二分类 GPT、首卡 `gemini-4-neon` / 10 分 / 5 满星、chips `全部→Gemini→GPT→A/Claude→DeepSeek`、静态 1280×900 与动图 640×400 均 `complete=true`、查看器当前帧 `sites/gemini-4-neon.html`、2D→3D→2D = 52/12/52、横向溢出 0、console 错误 0、失败请求 0 |
| 部署专属域 `63604b43` | 首页 `text/html`、`sites-data.js` `application/javascript`（slug 64、`'gemini-4-neon': 10`）、新页面 `-L` 200 `text/html`（不带 `-L` 308 属 clean URL 规范化）、PNG `image/png` 188815 B、WebP `image/webp` 150998 B（MD5 与本地一致）；同一 CDP 脚本线上复跑全绿 |
| 生产域 `peilika.pages.dev` | 日期 2026-11-19、计数 52、slug 64 且首个为 `gemini-4-neon`、两张新图 content-type 正确 |

首屏截图：`02-TempFiles/1119-1720-Gemini4Neon首屏.png`（线上验收时覆盖为线上版本），Gemini 7 张卡片两行排布正常，无裂图/重叠/错位。

## 六、部署与文档

- `bash 04-OpsDev/deploy-pages.sh` → 专属域 **https://63604b43.peilika.pages.dev**，上传 6 个文件（191 个已存在），生产域同步生效。日志 `02-TempFiles/1119-1730-Gemini4Neon部署日志.txt`。
- 同步文档：`AGENTS.md`、`01-ProjectDoc/readme.md`、`usage.md`、`architecture.md`、`deployment.md`、`operations.md`、`known-issues.md`、`regression-test.md`、`ai-services.md`（共 45 处当前状态数值 + 1 处回归记录），并补写本轮部署记录、已知问题变更记录与线上回归结果。**历史轮次报告与历史部署记录保持原文不改。**
- 新增一次性脚本：`03-TempScr/1119-1715-Gemini4Neon收录与Gemini分组前置.py`、`1119-1720-Gemini4Neon收录验收.js`、`1119-1725-同步收录与分组前置文档.py`；`10月5日-1815-生成展厅缩略图.py` 的 `SLUGS` 指向本轮新条目。

## 七、Git 状态

本地提交按项目约定执行；**未推送 GitHub**（沿用上一轮「未明确要求就不推」的约定，等 Owner 明确指令）。
