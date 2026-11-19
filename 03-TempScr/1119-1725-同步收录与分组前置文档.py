"""1119-1725 同步交接文档：51→52（2D）、63→64（合计）、日期 2026-11-19、
动图 7.32→7.46 MB，并补 Gemini 分类前置说明与回归清单。

约定：历史轮次报告（1118-*、1119-*）与明确标注历史部署的记录保持原文不改，
只改「当前状态」描述与发布前最小回归清单。全部替换先在内存校验唯一性，再统一写回。
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "01-ProjectDoc"

# (相对路径, 原文精确片段, 新文)
R = [
    ("AGENTS.md",
     'index.html            展厅首页（计数文案「51 个模型/版本生成效果对比」+「更新至 YYYY-MM-DD」需手工维护）',
     'index.html            展厅首页（计数文案「52 个模型/版本生成效果对比」+「更新至 YYYY-MM-DD」需手工维护）'),
    ("AGENTS.md",
     'sites-data.js         唯一数据源：window.SITES（51 条 2D）+ window.SITES_3D（12 条 3D），合计 63 个 slug',
     'sites-data.js         唯一数据源：window.SITES（52 条 2D）+ window.SITES_3D（12 条 3D），合计 64 个 slug'),
    ("AGENTS.md",
     'sites/                部署用的页面副本（63 个 = 51 + 12），命名 <slug>.html',
     'sites/                部署用的页面副本（64 个 = 52 + 12），命名 <slug>.html'),
    ("AGENTS.md",
     '- 默认基线在 `assets/app.js` 的 `DEFAULT_RATINGS`（2D 51 条，其中 `hy4`=10 分、`hy4-preview`=8 分、`gemini-4-hydrogen`=10 分；3D 暂未设基线）。',
     '- 默认基线在 `assets/app.js` 的 `DEFAULT_RATINGS`（2D 52 条，其中 `hy4`=10 分、`hy4-preview`=8 分、`gemini-4-hydrogen`=10 分、`gemini-4-neon`=10 分；3D 暂未设基线）。'),
    ("AGENTS.md",
     '- `window.SITES`（51 条，平面动画版）与 `window.SITES_3D`（12 条，体素场景版）',
     '- `window.SITES`（52 条，平面动画版）与 `window.SITES_3D`（12 条，体素场景版）'),
    ("AGENTS.md",
     '63 张动画 WebP 统一 **640×400 / 130ms / loop=0**',
     '64 张动画 WebP 统一 **640×400 / 130ms / loop=0**'),
    ("AGENTS.md", '合计 **7.32 MB**（原始 12.12 MB）', '合计 **7.46 MB**（原始 12.12 MB）'),
    ("AGENTS.md",
     '评分预置表 `DEFAULT_RATINGS` 含 `gpt-6-2-astra: 10`；',
     '评分预置表 `DEFAULT_RATINGS` 含 `gpt-6-2-astra: 10`、`gemini-4-neon: 10`；'),
    ("AGENTS.md",
     '被配对的分类合并进同一行网格（`.band-group`），标题各在自己卡片上方。要改分组就改这个常量，不要动渲染函数。',
     '被配对的分类合并进同一行网格（`.band-group`），标题各在自己卡片上方。要改分组就改这个常量，不要动渲染函数。\n'
     '- **2026-11-19 起数组首个分类为 `Gemini`**（排在 `GPT` / OpenAI ChatGPT 之前），组内首位为 `gemini-4-neon`。'
     '分类展示顺序完全由 `sites-data.js` 数组里对象出现的先后决定，筛选 chip 与查看器翻页顺序同源；'
     '改分类顺序只重排数组即可，不必动 `CATEGORY_BANDS`。'),

    ("01-ProjectDoc/readme.md",
     '[需向交接人确认: 63 个模型产出（51 个 2D + 12 个 3D）',
     '[需向交接人确认: 64 个模型产出（52 个 2D + 12 个 3D）'),
    ("01-ProjectDoc/readme.md",
     '把 63 个国内外大模型/平台生成的「鹈鹕白天骑自行车」主题单页 HTML（51 个平面动画版 + 12 个体素场景版）',
     '把 64 个国内外大模型/平台生成的「鹈鹕白天骑自行车」主题单页 HTML（52 个平面动画版 + 12 个体素场景版）'),
    ("01-ProjectDoc/readme.md",
     '2D 模式为 51 个平面动画版本，3D 模式为 12 个体素建模版本',
     '2D 模式为 52 个平面动画版本，3D 模式为 12 个体素建模版本'),
    ("01-ProjectDoc/readme.md",
     '- 分类陈列：2D 模式 14 个分类按指定顺序展示，指定的小分类成对并列（共用一行网格，标题各在自己卡片上方）。',
     '- 分类陈列：2D 模式 14 个分类按指定顺序展示，指定的小分类成对并列（共用一行网格，标题各在自己卡片上方）。'
     '2026-11-19 起 Gemini 为首个分类，排在 GPT（OpenAI ChatGPT）之前，新收录的 Gemini 4 Neon 为该组第一张卡片。'),
    ("01-ProjectDoc/readme.md", '63 张动画合计 7.32 MB。', '64 张动画合计 7.46 MB。'),
    ("01-ProjectDoc/readme.md",
     '`window.SITES` 51 条 + `window.SITES_3D` 12 条，合计 63 个 slug',
     '`window.SITES` 52 条 + `window.SITES_3D` 12 条，合计 64 个 slug'),

    ("01-ProjectDoc/usage.md",
     '`sites-data.js` 51 条数据（另 12 条 3D）',
     '`sites-data.js` 52 条数据（另 12 条 3D）'),
    ("01-ProjectDoc/usage.md",
     '`sites/` 当前 63 个（51 个 2D + 12 个 3D）',
     '`sites/` 当前 64 个（52 个 2D + 12 个 3D）'),
    ("01-ProjectDoc/usage.md",
     '`window.SITES` 51 条与 `window.SITES_3D` 12 条，合计 63 个 slug',
     '`window.SITES` 52 条与 `window.SITES_3D` 12 条，合计 64 个 slug'),
    ("01-ProjectDoc/usage.md",
     '当前 126 个文件（63 组 png + 63 组 webp），63 张动画合计 7.32 MB。',
     '当前 128 个文件（64 组 png + 64 组 webp），64 张动画合计 7.46 MB。'),

    ("01-ProjectDoc/architecture.md",
     'PAGE[sites/&lt;slug&gt;.html 63份原始产出]',
     'PAGE[sites/&lt;slug&gt;.html 64份原始产出]'),
    ("01-ProjectDoc/architecture.md",
     'window.SITES 51 条与 window.SITES_3D 12 条（合计 63 个 slug；数组顺序 = 展厅与查看器翻页顺序）',
     'window.SITES 52 条与 window.SITES_3D 12 条（合计 64 个 slug；数组顺序 = 展厅与查看器翻页顺序，2026-11-19 起 Gemini 排在 GPT 之前）'),
    ("01-ProjectDoc/architecture.md",
     '# 63 个 ASCII 命名干净副本（51 个 2D + 12 个 3D，部署用，查看器 iframe 直接加载）',
     '# 64 个 ASCII 命名干净副本（52 个 2D + 12 个 3D，部署用，查看器 iframe 直接加载）'),
    ("01-ProjectDoc/architecture.md",
     '# 126 个缩略图：每个 slug 一份 png（静态）+ 一份 webp（640×400 / 130ms / 自适应帧数），共 63 组',
     '# 128 个缩略图：每个 slug 一份 png（静态）+ 一份 webp（640×400 / 130ms / 自适应帧数），共 64 组'),
    ("01-ProjectDoc/architecture.md", '| 数据层 | 51 + 12 条站点元数据', '| 数据层 | 52 + 12 条站点元数据'),
    ("01-ProjectDoc/architecture.md", '| 脚本已生成 63 组，产物人工抽查 |', '| 脚本已生成 64 组，产物人工抽查 |'),
    ("01-ProjectDoc/architecture.md",
     "- **改分类顺序 / 并列组合**：改两处——`sites-data.js` 数组顺序（组内顺序跟着走），与 `assets/app.js` 的 `CATEGORY_BANDS`（并列配对，如 `['智谱 · GLM','腾讯 · 混元']`）。",
     "- **改分类顺序 / 并列组合**：改两处——`sites-data.js` 数组顺序（组内顺序跟着走），与 `assets/app.js` 的 `CATEGORY_BANDS`（并列配对，如 `['智谱 · GLM','腾讯 · 混元']`）。"
     "2026-11-19 把 Gemini 整组提到数组最前（GPT 之前）时只重排了数组，`CATEGORY_BANDS` 与渲染函数均未改动。"),

    ("01-ProjectDoc/deployment.md",
     '确认 51 张卡片（2D 模式；切到 3D 模式为 12 张）',
     '确认 52 张卡片（2D 模式；切到 3D 模式为 12 张）'),
    ("01-ProjectDoc/deployment.md", '# 应为 63', '# 应为 64'),
    ("01-ProjectDoc/operations.md", '应为 63，首页计数文案同步', '应为 64，首页计数文案同步'),

    ("01-ProjectDoc/known-issues.md",
     '`DEFAULT_RATINGS` 只覆盖 2D 的 51 条',
     '`DEFAULT_RATINGS` 只覆盖 2D 的 52 条'),
    ("01-ProjectDoc/known-issues.md",
     '`index.html` 里的「51 个模型/版本生成效果对比」和「更新至 2026-11-18」是手改的',
     '`index.html` 里的「52 个模型/版本生成效果对比」和「更新至 2026-11-19」是手改的'),
    ("01-ProjectDoc/known-issues.md",
     '任何人可访问全部 63 个模型产出页面',
     '任何人可访问全部 64 个模型产出页面'),

    ("01-ProjectDoc/regression-test.md",
     '| 2D 展厅渲染（51 卡片、分类顺序、并列 band） | 高 | 无头 Chrome dump-dom + 整页截图 | 卡片数=51、section 数=14、merged-band=3、标题顺序与配置一致 |',
     '| 2D 展厅渲染（52 卡片、分类顺序、并列 band） | 高 | 无头 Chrome dump-dom + 整页截图 | 卡片数=52、section 数=14、merged-band=3、标题顺序与配置一致（首个分类为 Gemini） |'),
    ("01-ProjectDoc/regression-test.md",
     '| `SITES`=51 条、`SITES_3D`=12 条、缺失文件 0 |',
     '| `SITES`=52 条、`SITES_3D`=12 条、缺失文件 0 |'),
    ("01-ProjectDoc/regression-test.md",
     '首页计数 51、`"slug"` 出现 63 次、',
     '首页计数 52、`"slug"` 出现 64 次、'),
    ("01-ProjectDoc/regression-test.md",
     '# 2) 数据完整性：两套数据集条目数与资源文件存在性（已执行并通过，51 + 12 条 / 缺失 0；最近一次 2026-11-19）',
     '# 2) 数据完整性：两套数据集条目数与资源文件存在性（已执行并通过，52 + 12 条 / 缺失 0；最近一次 2026-11-19）'),
    ("01-ProjectDoc/regression-test.md",
     '`03-TempScr/1119-1700-两张动图修复验收.js`）在 Chrome 9303/9306/9307/9308 端口实例上执行并通过',
     '`03-TempScr/1119-1700-两张动图修复验收.js`、`03-TempScr/1119-1720-Gemini4Neon收录验收.js`）在 Chrome 9303/9306/9307/9308/9309 端口实例上执行并通过'),
    ("01-ProjectDoc/regression-test.md",
     '| 本地起服务打开首页 | 51 张卡片、无裂图、分类顺序正确 |',
     '| 本地起服务打开首页 | 52 张卡片、无裂图、分类顺序正确 |'),
    ("01-ProjectDoc/regression-test.md",
     '调试端口：9033/9303/9304/9305/9306/9307/9308（',
     '调试端口：9033/9303/9304/9305/9306/9307/9308/9309（'),
    ("01-ProjectDoc/regression-test.md",
     '9308 为 2026-11-19 两张动图修复验收所用端口',
     '9309 为 2026-11-19 Gemini 4 Neon 收录验收所用端口；9308 为 2026-11-19 两张动图修复验收所用端口'),
    ("01-ProjectDoc/regression-test.md",
     '`window.SITES` 51 条 + `window.SITES_3D` 12 条，合计 63 个 slug）真实数据',
     '`window.SITES` 52 条 + `window.SITES_3D` 12 条，合计 64 个 slug）真实数据'),
    ("01-ProjectDoc/regression-test.md",
     '- [ ] 数据完整性脚本：`SITES` 51 条、`SITES_3D` 12 条、缺失文件 0',
     '- [ ] 数据完整性脚本：`SITES` 52 条、`SITES_3D` 12 条、缺失文件 0'),
    ("01-ProjectDoc/regression-test.md",
     '- [ ] 本地起服务，2D 首页卡片数 = 50、无裂图',
     '- [ ] 本地起服务，2D 首页卡片数 = 52、无裂图'),

    ("01-ProjectDoc/ai-services.md",
     '`gemini-4-hydrogen`、`seed-2-1-pro-0915` 等 63 个',
     '`gemini-4-hydrogen`、`gemini-4-neon`、`seed-2-1-pro-0915` 等 64 个'),
    ("01-ProjectDoc/ai-services.md",
     '被评测的 63 个模型各自在哪些平台/账号下生成',
     '被评测的 64 个模型各自在哪些平台/账号下生成'),
]

# 追加本轮回归记录（放在「性能优化与交互回归」行之后）
APPEND = [
    ("01-ProjectDoc/regression-test.md",
     '\n\n## 自动化测试',
     '\n| Gemini 4 Neon 收录与 Gemini 分组前置校验（2026-11-19） | 高 | CDP（端口 9309，禁用磁盘缓存）+ Node 数据完整性 + 首屏截图 | '
     '`SITES`=52 / `SITES_3D`=12 / 缺失 0、`node --check` 通过；52 张 2D 卡片、第一分类 Gemini、第二分类 GPT、'
     '首张卡片 `gemini-4-neon`（10 分 / 5 满星）、title 与 subtitle 均为 52、「更新至 2026-11-19」、chips 顺序 全部→Gemini→GPT→A/Claude→DeepSeek；'
     '静态 1280×900 与动画 640×400 均 `complete=true`；查看器当前帧 `sites/gemini-4-neon.html`；2D→3D→2D 为 52/12/52；'
     '横向溢出 0、console 错误 0、失败请求 0 | '
     '`03-TempScr/1119-1720-Gemini4Neon收录验收.js`（已执行并通过，CDP 端口 9309）、'
     '`02-TempFiles/1119-1720-Gemini4Neon首屏.png` |\n'
     '\n## 自动化测试'),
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
            errors.append("%s: 追加锚点命中 %d 次: %s" % (rel, text.count(anchor), anchor[:30]))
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
