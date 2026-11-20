"""1120-0940 同步交接文档：`cutoff`（知识截止）整体替换为 `published`（发布时间）。

历史轮次报告与历史部署记录保持原文；只改当前状态描述、字段清单、验收清单并追加本轮记录。
全部替换先在内存校验唯一性，再统一写回。
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

R = [
    # ---------- AGENTS.md ----------
    ("AGENTS.md",
     '3. **登记数据** → 在 `sites-data.js` 对应数组里加/改一条，字段：`file`（指向 `models/...`）、`slug`、`model`、`category`、以及 2D 条目的规格字段。`category` 必须是已有分类名之一，否则会新开一个分类 section。',
     '3. **登记数据** → 在 `sites-data.js` 对应数组里加/改一条，字段：`file`（指向 `models/...`）、`slug`、`model`、`category`、规格字段 `params` 与 `published`（发布时间，见下方「发布时间字段」），以及可选的 `thinking` / `env`。`category` 必须是已有分类名之一，否则会新开一个分类 section。'),
    ("AGENTS.md",
     '线上并发加载 63 张动图时，截图前要显式轮询等待目标',
     '线上并发加载 64 张动图时，截图前要显式轮询等待目标'),
    ("AGENTS.md",
     '（或 9304/9305/9306/9307/9308/9309，其中 9307 为 2026-11-04 与 2026-11-13 两次收录校验所用端口，9308 为 2026-11-19 两张动图修复验收所用端口，9309 为 2026-11-19 Gemini 4 Neon 收录验收所用端口）',
     '（或 9304/9305/9306/9307/9308/9309/9310，其中 9307 为 2026-11-04 与 2026-11-13 两次收录校验所用端口，9308 为 2026-11-19 两张动图修复验收所用端口，9309 为 2026-11-19 Gemini 4 Neon 收录验收所用端口，9310 为 2026-11-20 发布时间徽标验收所用端口）'),
    ("AGENTS.md",
     '- [ ] 已 commit + push',
     '- [ ] `sites-data.js` 的 `published` 与卡片 / 查看器「发布 YYYY-MM-DD」徽标一致，无 `cutoff` / 「截止」残留\n- [ ] 已 commit + push'),

    # ---------- usage.md ----------
    ("01-ProjectDoc/usage.md",
     '顶部显示序号 `n / 50`（3D 模式为 `n / 12`）、模型名、分类、参数、截止与评分控件。',
     '顶部显示序号 `n / 52`（3D 模式为 `n / 12`）、模型名、分类、参数量、发布时间与评分控件。'),
    ("01-ProjectDoc/usage.md",
     '字段 `file/slug/category/model/channel/thumb/src/params/cutoff/released`，可选 `thinking/env`）',
     '字段 `file/slug/category/model/channel/thumb/src/params/published/released`，可选 `thinking/env`。`published` 来源见 ai-services.md，`released` 是历史收录时间戳、界面不渲染）'),

    # ---------- architecture.md ----------
    ("01-ProjectDoc/architecture.md",
     '- **skill `byted-web-search`（豆包搜索）**：检索各模型参数规模/知识截止/发布时间（中文与国内资料）。',
     '- **skill `byted-web-search`（豆包搜索）**：历史用于检索各模型参数规模 `params`（中文与国内资料）。'),
    ("01-ProjectDoc/architecture.md",
     '- **skill `firecrawl`**：抓取 DataLearner 模型页正文，取搜索摘要里没有的精确字段（知识截止等）。',
     '- **skill `firecrawl`**：历史用于抓取 DataLearner 模型页正文。2026-11-20 起发布时间 `published` 不再走检索，统一取 OpenRouter `/api/v1/models` 的 `created` 字段（UTC 日期）；「知识截止」字段已整体下线。'),

    # ---------- ai-services.md ----------
    ("01-ProjectDoc/ai-services.md",
     '元数据（参数规模 `params`、知识截止 `cutoff`、发布时间 `released`）来自联网检索（豆包搜索 + DataLearner 页面抓取），闭源模型查不到时填「未公开」，不臆造数字。',
     '元数据分两路：参数规模 `params` 沿用历史联网检索（豆包搜索 + DataLearner 页面抓取）；发布时间 `published` 统一取 OpenRouter `https://openrouter.ai/api/v1/models` 的 `created`（UTC 日期，2026-11-20 抓取 478 个模型，本地缓存 `02-TempFiles/1120-0850-openrouter-models.json`）。OpenRouter 未收录的型号填「未公开」且界面不渲染该徽标，不臆造日期。`released` 是历史收录时间戳，界面不渲染。'),

    # ---------- known-issues.md ----------
    ("01-ProjectDoc/known-issues.md",
     '- **模型规格字段有部分「未公开」**：闭源模型的 `params`（参数规模）与 `cutoff`（知识截止）检索不到时填「未公开」，只有能查证的才填实数（如 Hy4 preview 770B/A49B、Step 5 Preview 600B/A27B、DeepSeek V4.1 Flash 552B/A8B）。',
     '- **模型规格字段有部分「未公开」**：闭源模型的 `params`（参数规模）检索不到时填「未公开」，只有能查证的才填实数（如 Hy4 preview 770B/A49B、Step 5 Preview 600B/A27B、DeepSeek V4.1 Flash 552B/A8B）。`published`（发布时间）有 3 条 OpenRouter 未收录（`kimi-k2-8`、`seed-2-1-pro-0915`、`doubao-expert`），数据里填「未公开」，卡片与查看器直接不渲染该徽标。'),
    ("01-ProjectDoc/known-issues.md",
     '`index.html` 里的「52 个模型/版本生成效果对比」和「更新至 2026-11-19」是手改的',
     '`index.html` 里的「52 个模型/版本生成效果对比」和「更新至 2026-11-20」是手改的'),

    # ---------- regression-test.md ----------
    ("01-ProjectDoc/regression-test.md", 'updated: 2026-11-19', 'updated: 2026-11-20'),
    ("01-ProjectDoc/regression-test.md",
     '# 2) 数据完整性：两套数据集条目数与资源文件存在性（已执行并通过，52 + 12 条 / 缺失 0；最近一次 2026-11-19）',
     '# 2) 数据完整性：两套数据集条目数与资源文件存在性（已执行并通过，52 + 12 条 / 缺失 0；最近一次 2026-11-20）'),
    ("01-ProjectDoc/regression-test.md",
     '- 执行日期：2026-10-05 至 2026-11-19（多次迭代）。',
     '- 执行日期：2026-10-05 至 2026-11-20（多次迭代）。'),
    ("01-ProjectDoc/regression-test.md",
     '`03-TempScr/1119-1720-Gemini4Neon收录验收.js`）在 Chrome 9303/9306/9307/9308/9309 端口实例上执行并通过',
     '`03-TempScr/1119-1720-Gemini4Neon收录验收.js`、`03-TempScr/1120-0910-发布时间徽标验收.js`）在 Chrome 9303/9306/9307/9308/9309/9310 端口实例上执行并通过'),
    ("01-ProjectDoc/regression-test.md",
     '调试端口：9033/9303/9304/9305/9306/9307/9308/9309（',
     '调试端口：9033/9303/9304/9305/9306/9307/9308/9309/9310（'),
    ("01-ProjectDoc/regression-test.md",
     '9309 为 2026-11-19 Gemini 4 Neon 收录验收所用端口；',
     '9310 为 2026-11-20 发布时间徽标验收所用端口（配 `02-TempFiles/chrome-profile-鹈鹕展厅校验-9310`）；9309 为 2026-11-19 Gemini 4 Neon 收录验收所用端口；'),
    ("01-ProjectDoc/regression-test.md",
     '- [ ] `index.html` 的计数文案与「更新至」日期已同步改',
     '- [ ] `index.html` 的计数文案与「更新至」日期已同步改\n- [ ] 卡片 / 查看器显示「发布 YYYY-MM-DD」，无 `cutoff` 徽标与「截止」字样；未查到发布时间的 3 条不渲染徽标'),
]

APPEND = [
    # AGENTS.md：新增「发布时间字段」小节，插在评分段与 §3 分隔线之间
    ("AGENTS.md",
     '\n---\n\n## 3. 2D / 3D 两套数据集与渲染约定',
     '\n### 发布时间字段（2026-11-20 起）\n\n'
     '- `sites-data.js` 每条都有 `published`（`YYYY-MM-DD`），来源为 OpenRouter `https://openrouter.ai/api/v1/models` 的 `created`（UTC 上架/发布日期）。'
     '抓取缓存 `02-TempFiles/1120-0850-openrouter-models.json`，映射脚本 `03-TempScr/1120-0900-替换为OpenRouter发布时间.py`，逐条依据见 `02-TempFiles/1120-0900-发布时间映射清单.json`。\n'
     '- 64 条中 **55 条精确匹配**、**6 条同系列佐证**（GPT-5.6 Codex 系列取 2026-07-09、Seed 2.1 Pro 取 2026-08-12、MiMo-V2.6 取 2026-09-21）、'
     '**3 条查不到**（`kimi-k2-8`、`seed-2-1-pro-0915`、`doubao-expert`）填「未公开」且卡片与查看器**不渲染**该徽标。\n'
     '- 卡片徽标 `发布 YYYY-MM-DD`（`.published-badge`），查看器同步（`#viewerPublished`）。旧的 `cutoff` / `.cutoff-badge` / 「截止」文案已全部移除，不要恢复。\n'
     '- `released` 字段是历史收录时间戳（部分条目混用了真实发布日期），界面不渲染，勿与 `published` 混淆；`params` 的破折号已于本轮统一成「未公开」。\n'
     '\n---\n\n## 3. 2D / 3D 两套数据集与渲染约定'),

    # known-issues.md：追加已知源页面报错 + 变更记录
    ("01-ProjectDoc/known-issues.md",
     '\n> 更早历史见',
     '\n- **被展示页面自身的 JS 报错不算展厅故障**：`sites/kimi-k3-1-pro.html` 第 838 行读取 `undefined.key` 抛 TypeError，'
     '打开 `kimi-k2-8` 卡片时查看器预加载相邻帧会触发；按「禁止修改原件」规则不修。'
     'CDP 验收脚本需按 `exceptionDetails.url` 是否落在 `sites/*.html` 区分展厅错误与源页面错误。\n'
     '| 2026-11-20 09:30 | 按用户要求去掉「知识截止」，卡片与查看器徽标改为发布时间 `published`：数据源 OpenRouter `/api/v1/models` 的 `created`（UTC，478 个模型），55 条精确 / 6 条同系列 / 3 条未公开（不渲染徽标）；`cutoff` 字段、`.cutoff-badge` 样式与「截止」文案全部移除；`params` 破折号统一「未公开」（15 条）；首页「更新至 2026-11-20」。新增 `03-TempScr/1120-0900-替换为OpenRouter发布时间.py`、`1120-0910-发布时间徽标验收.js`、`1120-0915-控制台异常诊断.js`。部署 `26fca3ff` 已在本地、专属域与生产域三处校验通过 |\n'
     '\n> 更早历史见'),

    # regression-test.md：追加本轮验收行
    ("01-ProjectDoc/regression-test.md",
     '\n\n## 自动化测试',
     '\n| 发布时间徽标替换校验（2026-11-20） | 高 | CDP（端口 9310，禁用磁盘缓存）+ Node 数据完整性 + 线上 curl | '
     '64 条 `published`（55 精确 / 6 同系列 / 3 未公开）、`cutoff` 残留 0、破折号残留 0；2D 52 卡 / 49 个「发布 YYYY-MM-DD」徽标、3 条未公开卡片无徽标；'
     '首卡 `未公开` + `发布 2026-11-18`、legacy `.cutoff-badge` 0、画廊无「截止」字样；查看器有值显示「发布 2026-11-18」/ 无值 `display:none`；'
     '3D 12 卡 / 12 徽标、2D→3D→2D 为 52/12/52；「更新至 2026-11-20」；展厅 console 错误 0、失败请求 0、横向溢出 0；'
     '源页面 `kimi-k3-1-pro.html:838` 的 TypeError 单独归类，不修改原件 | '
     '`03-TempScr/1120-0910-发布时间徽标验收.js`（已执行并通过，CDP 端口 9310）、`03-TempScr/1120-0915-控制台异常诊断.js`、`02-TempFiles/1120-0910-发布时间首屏.png` |\n'
     '\n## 自动化测试'),

    # deployment.md：追加本轮部署记录（追加到文件末尾）
    ("01-ProjectDoc/deployment.md",
     '- 报告见 `01-ProjectDoc/1119-1730-Gemini4Neon收录与分组前置报告.md`，验收脚本 `03-TempScr/1119-1720-Gemini4Neon收录验收.js`，部署日志 `02-TempFiles/1119-1730-Gemini4Neon部署日志.txt`。',
     '- 报告见 `01-ProjectDoc/1119-1730-Gemini4Neon收录与分组前置报告.md`，验收脚本 `03-TempScr/1119-1720-Gemini4Neon收录验收.js`，部署日志 `02-TempFiles/1119-1730-Gemini4Neon部署日志.txt`。\n\n'
     '## 2026-11-20 09:30 知识截止→发布时间部署记录\n\n'
     '- 部署专属域 `https://26fca3ff.peilika.pages.dev`，上传 **4 个文件**（`index.html`、`sites-data.js`、`assets/app.js`、`assets/style.css`）；生产域 `https://peilika.pages.dev` 同步生效（刚部署时无 query 命中边缘旧缓存，用 `?v=<ts>` 回源确认是新版，稍后无 query 也刷新为新版）。\n'
     '- 变更：`sites-data.js` 64 条的 `cutoff` 整体换成 `published`（OpenRouter `created`，UTC 日期）；卡片 / 查看器徽标改为「发布 YYYY-MM-DD」，`.cutoff-badge` → `.published-badge`；`params` 破折号统一「未公开」；首页「更新至 2026-11-20」。\n'
     '- 线上核验：专属域首页 `text/html`、`sites-data.js` `application/javascript`（`"published"` 64 处）、`app.js` `application/javascript`（含 `viewerPublished` 与 `发布 ${escapeHtml(s.published)}`）、`style.css` `text/css`；生产域日期 2026-11-20、`published` 64 处。\n'
     '- 真实浏览器（CDP 9310）本地 8137 与专属域各跑一遍：52 卡 / 49 徽标、3 条未公开不渲染、查看器有值/无值两种状态正确、3D 12 徽标、2D→3D→2D 52/12/52、展厅 console 错误 0、失败请求 0、横向溢出 0。\n'
     '- 报告见 `01-ProjectDoc/1120-0900-发布时间字段替换报告.md`，部署日志 `02-TempFiles/1120-0930-发布时间部署日志.txt`。'),
]


def main():
    cache = {}

    def read(rel):
        if rel not in cache:
            cache[rel] = (ROOT / rel).read_text(encoding="utf-8")
        return cache[rel]

    errors = []
    for rel, old, new in R:
        text = read(rel)
        n = text.count(old)
        if n != 1:
            errors.append("%s: 命中 %d 次（期望 1）: %s" % (rel, n, old[:70]))
        else:
            cache[rel] = text.replace(old, new, 1)
    for rel, anchor, addition in APPEND:
        text = read(rel)
        if text.count(anchor) != 1:
            errors.append("%s: 追加锚点命中 %d 次: %s" % (rel, text.count(anchor), anchor[:40]))
        else:
            cache[rel] = text.replace(anchor, addition, 1)

    if errors:
        print("!! 校验失败，未写入任何文件：")
        for e in errors:
            print(" -", e)
        raise SystemExit(1)

    for rel, text in cache.items():
        (ROOT / rel).write_text(text, encoding="utf-8")
    print("已同步 %d 处替换 + %d 处追加，涉及 %d 个文件" % (len(R), len(APPEND), len(cache)))


if __name__ == "__main__":
    main()
