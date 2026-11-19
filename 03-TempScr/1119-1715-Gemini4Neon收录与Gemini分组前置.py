"""1119-1715 收录 Gemini 4 Neon，并把 Gemini 分组整体提到 GPT（OpenAI ChatGPT）之前。

- 只在 window.SITES 里新增一条 + 重排数组顺序；window.SITES_3D 不动。
- 数据文件是标准 JSON 数组文本，按原格式（ensure_ascii=False / indent=2）无损重组。
- 不修改任何被展示的页面 HTML。
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "sites-data.js"

NEW = {
    "file": "models/gemini-4-neon.html",
    "slug": "gemini-4-neon",
    "category": "Gemini",
    "model": "Gemini 4 Neon",
    "channel": "未公开",
    "thumb": "thumbs/gemini-4-neon.png",
    "src": "sites/gemini-4-neon.html",
    "params": "未公开",
    "cutoff": "—",
    "released": 1795079874,  # 2026-11-19 17:17 +0800，取自 date +%s
}


def main():
    text = DATA.read_text(encoding="utf-8")
    m = re.search(
        r"window\.SITES\s*=\s*(\[.*?\]);\s*window\.SITES_3D\s*=\s*(\[.*?\]);",
        text, re.S,
    )
    if not m:
        raise SystemExit("!! sites-data.js 结构不符合预期")
    sites = json.loads(m.group(1))
    sites_3d = json.loads(m.group(2))

    if any(s["slug"] == NEW["slug"] for s in sites):
        raise SystemExit("!! slug 已存在，避免重复收录")

    gemini = [s for s in sites if s["category"] == "Gemini"]
    rest = [s for s in sites if s["category"] != "Gemini"]
    # 新条目放 Gemini 组首位；Gemini 整组放到数组最前（GPT 之前）
    sites = [NEW] + gemini + rest

    out = (
        "window.SITES = " + json.dumps(sites, ensure_ascii=False, indent=2)
        + ";\n\nwindow.SITES_3D = "
        + json.dumps(sites_3d, ensure_ascii=False, indent=2) + ";\n"
    )
    DATA.write_text(out, encoding="utf-8")

    slugs = [s["slug"] for s in sites + sites_3d]
    order = []
    for s in sites:
        if s["category"] not in order:
            order.append(s["category"])
    print("2D=%d  3D=%d  合计=%d  slug 唯一=%s" % (
        len(sites), len(sites_3d), len(slugs), len(slugs) == len(set(slugs))))
    print("分类顺序:", " > ".join(order))
    print("首条:", sites[0]["slug"], "/", sites[0]["model"])


if __name__ == "__main__":
    main()
