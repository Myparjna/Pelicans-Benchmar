"""1119-1710 增量同步交接文档。

两部分：
1. 记录 2026-11-19 两张异常动画缩略图的修复、根因、验收证据与运维约束；
2. 顺带修正 2026-11-18 收录 GPT-6.2 Astra 后漏同步的过期计数
   （50→51 条 2D、62→63 个 slug、首页日期 2026-11-13→2026-11-18）。

历史事实行（变更记录中描述当时状态的行、2026-11-13 的性能回归结果）
按保留原则不改写。全部替换带出现次数断言，避免误改或漏改。
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

EDITS = {
    "01-ProjectDoc/ai-services.md": [
        ("等 62 个 |", "等 63 个 |"),
        ("被评测的 62 个模型", "被评测的 63 个模型"),
    ],
    "01-ProjectDoc/known-issues.md": [
        ("`DEFAULT_RATINGS` 只覆盖 2D 的 50 条", "`DEFAULT_RATINGS` 只覆盖 2D 的 51 条"),
        ("「50 个模型/版本生成效果对比」和「更新至 2026-11-13」",
         "「51 个模型/版本生成效果对比」和「更新至 2026-11-18」"),
        ("任何人可访问全部 62 个模型产出页面", "任何人可访问全部 63 个模型产出页面"),
    ],
    "01-ProjectDoc/regression-test.md": [
        ("updated: 2026-11-13", "updated: 2026-11-19"),
        ("| 2D 展厅渲染（50 卡片、分类顺序、并列 band） | 高 | 无头 Chrome dump-dom + 整页截图 | 卡片数=50、",
         "| 2D 展厅渲染（51 卡片、分类顺序、并列 band） | 高 | 无头 Chrome dump-dom + 整页截图 | 卡片数=51、"),
        ("`SITES`=50 条、`SITES_3D`=12 条、缺失文件 0",
         "`SITES`=51 条、`SITES_3D`=12 条、缺失文件 0"),
        ("首页计数 50、`\"slug\"` 出现 62 次", "首页计数 51、`\"slug\"` 出现 63 次"),
        ("（已执行并通过，50 + 12 条 / 缺失 0；最近一次 2026-11-13）",
         "（已执行并通过，51 + 12 条 / 缺失 0；最近一次 2026-11-19）"),
        ("# 1) 静态语法检查（已执行并通过，最近一次 2026-11-13）",
         "# 1) 静态语法检查（已执行并通过，最近一次 2026-11-19）"),
        ("执行日期：2026-10-05 至 2026-11-13（多次迭代）。",
         "执行日期：2026-10-05 至 2026-11-19（多次迭代）。"),
        ("| 本地起服务打开首页 | 50 张卡片、", "| 本地起服务打开首页 | 51 张卡片、"),
        ("| 线上首页与数据 | 计数 50、`sites-data.js` 含 50 + 12 条（slug 62 个）、「更新至 2026-11-13」",
         "| 线上首页与数据 | 计数 51、`sites-data.js` 含 51 + 12 条（slug 63 个）、「更新至 2026-11-18」"),
        ("- 调试端口：9033/9303/9304/9305/9306/9307（本项目惯用；",
         "- 调试端口：9033/9303/9304/9305/9306/9307/9308（本项目惯用；9308 为 2026-11-19 两张动图修复验收所用端口，配 `02-TempFiles/chrome-profile-鹈鹕展厅校验-9308`；"),
        ("`window.SITES` 50 条 + `window.SITES_3D` 12 条，合计 62 个 slug",
         "`window.SITES` 51 条 + `window.SITES_3D` 12 条，合计 63 个 slug"),
        ("- [ ] 数据完整性脚本：`SITES` 50 条", "- [ ] 数据完整性脚本：`SITES` 51 条"),
    ],
    "AGENTS.md": [
        ("合计 **7.39 MB**（原始 12.12 MB）", "合计 **7.32 MB**（原始 12.12 MB）"),
        ("（或 9304/9305/9306/9307，其中 9307 为 2026-11-04 与 2026-11-13 两次收录校验所用端口）",
         "（或 9304/9305/9306/9307/9308，其中 9307 为 2026-11-04 与 2026-11-13 两次收录校验所用端口，9308 为 2026-11-19 两张动图修复验收所用端口）"),
    ],
}

# 追加内容：定位锚点 -> 在其后插入的文本
INSERTS = {
    "01-ProjectDoc/known-issues.md": [
        (
            "- **评分会被本机旧基线覆盖**：",
            "- **原始抓帧备份质量参差**：`02-TempFiles/backup-webp-1118-1720/` 中曾存在两类坏帧 —— "
            "天气切换瞬间的全白帧（`gpt-6-1-sol` 原始 7 帧的 #3）与错误视口导致只拍到页面顶部的裁剪帧"
            "（`gpt-5-6-luna-codex` 原始 40 帧均为 640×360 顶部文字）。2026-11-19 已用 "
            "`03-TempScr/1119-1645-重抓两页动图帧.py` 与 `03-TempScr/1119-1650-重建两张异常动图.py` 重抓并覆盖备份与正式动图。"
            "后续全量重跑 `1119-1410-平滑重编码动图.py` 前，须先逐帧检查源帧并确认备份目录里这两个文件仍是 1280×900 / 8 帧的新版本。"
            "该备份目录已被 `.gitignore` 排除，不在版本控制内，修复的复现路径依赖上述两个脚本。\n",
        ),
    ],
    "01-ProjectDoc/regression-test.md": [
        (
            "| 性能优化与交互回归（2026-11-13） |",
            "| 两张异常动图修复校验（2026-11-19） | 中高 | CDP（端口 9308，禁用磁盘缓存）+ 逐帧像素统计 + 线上 curl | "
            "本地 8137、部署专属域 `c9fcc8b4`、生产域三处均通过：51 张卡片、`gpt-6-1-sol` 与 `gpt-5-6-luna-codex` 的 "
            "`thumb-static` 1280×900 与 `thumb-anim` 640×400 全部 `complete=true`、2D→3D→2D 为 51/12/51、控制台 0 报错、0 失败请求；"
            "两张新动图逐帧无全白帧（mean≈204/209、std≈31/36）且鹈鹕插画完整；线上两张 webp 为 `image/webp`（43882B / 52122B），"
            "生产域 MD5 与本地一致 | `03-TempScr/1119-1700-两张动图修复验收.js`（已执行并通过，CDP 端口 9308，`userDataDir=02-TempFiles/chrome-profile-鹈鹕展厅校验-9308`）、"
            "`02-TempFiles/1119-1700-修复后卡片截图.png`、`02-TempFiles/1119-动图诊断/` 逐帧拼图 |\n",
        ),
    ],
    "AGENTS.md": [
        (
            "- 排序与导出入口已于 2026-11-13 下线",
            "- 原始抓帧备份质量参差：重编码前须逐帧检查源帧，剔除天气切换瞬间的全白帧，并确认抓帧区域包含主体插画。"
            "`gpt-6-1-sol` 与 `gpt-5-6-luna-codex` 的坏帧已于 2026-11-19 用 `1119-1645`（重抓帧）+ `1119-1650`（重建备份与正式动图）修复；"
            "备份目录 `02-TempFiles/backup-webp-1118-1720/` 不在版本控制内，全量重编码前需确认这两个备份仍是 1280×900 / 8 帧的新版本。\n",
        ),
        (
            "# 历史版本（按变化量重采样，已弃用，会放大帧间跳变）",
            "# 修复单张异常动图：先跑 1119-1645 重抓完整帧到 02-TempFiles/regrab/，再跑 1119-1650 重建备份与 thumbs/\n"
            "\"C:/Users/mypra/.workbuddy/binaries/python/envs/default/Scripts/python.exe\" \"03-TempScr/1119-1645-重抓两页动图帧.py\"\n"
            "\"C:/Users/mypra/.workbuddy/binaries/python/envs/default/Scripts/python.exe\" \"03-TempScr/1119-1650-重建两张异常动图.py\"",
        ),
    ],
}


def main():
    errors = []
    buffers = {}

    for rel, pairs in EDITS.items():
        text = (ROOT / rel).read_text(encoding="utf-8")
        for old, new in pairs:
            c = text.count(old)
            if c != 1:
                errors.append("%s 替换锚点出现 %d 次: %s" % (rel, c, old[:60]))
                continue
            text = text.replace(old, new, 1)
        buffers[rel] = text
        print("替换校验通过:", rel, len(pairs), "处")

    for rel, pairs in INSERTS.items():
        text = buffers.get(rel)
        if text is None:
            text = (ROOT / rel).read_text(encoding="utf-8")
        lines = text.split("\n")
        for anchor, addition in pairs:
            hits = [i for i, line in enumerate(lines) if anchor in line]
            if len(hits) != 1:
                errors.append("%s 插入锚点匹配 %d 行: %s" % (rel, len(hits), anchor[:60]))
                continue
            idx = hits[0]
            lines[idx:idx] = addition.rstrip("\n").split("\n")
        buffers[rel] = "\n".join(lines)
        print("插入校验通过:", rel, len(pairs), "处")

    if errors:
        print("!! 存在问题，未写入任何文件：")
        for e in errors:
            print("  ", e)
        sys.exit(1)

    for rel, text in buffers.items():
        (ROOT / rel).write_text(text, encoding="utf-8", newline="\n")
        print("已写入:", rel)
    print("全部完成")


if __name__ == "__main__":
    main()
