"""1120-0900 把 `cutoff`（知识截止）字段整体换成 `published`（发布时间）。

数据来源：`https://openrouter.ai/api/v1/models` 的 `created`（OpenRouter 上架/发布时间，UTC），
本地缓存 `02-TempFiles/1120-0850-openrouter-models.json`（2026-11-20 08:50 抓取，478 个模型）。
缓存被清理时脚本会经代理 `http://127.0.0.1:7897` 自动重新抓取，保证可复现。

映射规则：
- EXACT：模型名与 OpenRouter id 精确对应（含去掉 preview / 日期后缀等轻度归一）。
- SERIES：OpenRouter 未收录该具体变体，取同系列同日上架的代表型号，且展厅原有 `released`
  字段或型号后缀能佐证该日期；清单里单独标注，便于复核。
- None：OpenRouter 与 Hugging Face 都查不到该型号，填「未公开」，UI 不渲染该徽标。

不修改任何被展示页面 HTML；`released` 字段（历史收录时间戳）保持原样。
"""
import json
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OR_JSON = ROOT / "02-TempFiles" / "1120-0850-openrouter-models.json"
DATA = ROOT / "sites-data.js"
OUT_MAP = ROOT / "02-TempFiles" / "1120-0900-发布时间映射清单.json"

# slug -> (OpenRouter id, 匹配类型)。EXACT 精确 / SERIES 同系列 / None 查不到
MAPPING = {
    # Gemini
    "gemini-4-neon": ("google/gemini-4-neon", "EXACT"),
    "gemini-4-argon": ("google/gemini-4-argon", "EXACT"),
    "gemini-4-hydrogen": ("google/gemini-4-hydrogen", "EXACT"),
    "gemini-3-8": ("google/gemini-3.8-flash", "EXACT"),
    "gemini-3-7": ("google/gemini-3.7-flash", "EXACT"),
    "gemini-3-6-flash": ("google/gemini-3.6-flash", "EXACT"),
    "gemini-3-1-pro": ("google/gemini-3.1-pro-preview", "EXACT"),
    # GPT
    "gpt-6-2-astra": ("openai/gpt-6.2-astra", "EXACT"),
    "gpt-6-1-sol": ("openai/gpt-6.1-sol", "EXACT"),
    "gpt-6-1-terra": ("openai/gpt-6.1-terra", "EXACT"),
    "gpt-6": ("openai/gpt-6-astra", "EXACT"),
    "gpt-6-sol": ("openai/gpt-6-sol", "EXACT"),
    "gpt-6-luna": ("openai/gpt-6-luna", "EXACT"),
    "gpt-5-6-codex": ("openai/gpt-5.6-sol", "SERIES"),
    "gpt-5-6-luna-codex": ("openai/gpt-5.6-luna", "SERIES"),
    # Claude
    "claude-sonnet-5-5": ("anthropic/claude-sonnet-5.5", "EXACT"),
    "claude-opus-5-5-zcode": ("anthropic/claude-opus-5.5", "EXACT"),
    "opus-5-relay": ("anthropic/claude-opus-5", "EXACT"),
    # DeepSeek
    "deepseek-v4-1-flash": ("deepseek/deepseek-v4.1-flash", "EXACT"),
    "deepseek-v4-pro-api-0813": ("deepseek/deepseek-v4-pro-0813", "EXACT"),
    "deepseek-v4-flash-api-0731": ("deepseek/deepseek-v4-flash-0731", "EXACT"),
    "deepseek-v4-flash-0731-dsh-minimal": ("deepseek/deepseek-v4-flash-0731", "EXACT"),
    "deepseek-v4-pro-0813-dsh-minimal": ("deepseek/deepseek-v4-pro-0813", "EXACT"),
    "deepseek-v4-pro-0424-wb": ("deepseek/deepseek-v4-pro", "EXACT"),
    "deepseek-v4-flash-0424-wb": ("deepseek/deepseek-v4-flash", "EXACT"),
    # Qwen
    "qwen-3-8-flash-api": ("qwen/qwen3.8-flash", "EXACT"),
    "qwen-3-8-27b": ("qwen/qwen3.8-27b", "EXACT"),
    "qwen-3-8-max": ("qwen/qwen3.8-max-0902", "EXACT"),
    "qwen-3-7-plus": ("qwen/qwen3.7-plus", "EXACT"),
    "qianwen-3-6-flash": ("qwen/qwen3.6-flash", "EXACT"),
    "qwen-3-6-27b": ("qwen/qwen3.6-27b", "EXACT"),
    # GLM / 混元 / Kimi / Grok
    "glm-5-3-flash-zhipu": ("z-ai/glm-5.3-flash", "EXACT"),
    "glm-5-3-wb": ("z-ai/glm-5.3", "EXACT"),
    "glm-5-2-wb": ("z-ai/glm-5.2", "EXACT"),
    "hy4": ("tencent/hy4", "EXACT"),
    "hy4-preview": ("tencent/hy4-preview", "EXACT"),
    "hunyuan-hy3-wb": ("tencent/hy3", "EXACT"),
    "kimi-k3-1-pro": ("moonshotai/kimi-k3.1-pro", "EXACT"),
    "kimi-k2-8": (None, "NONE"),
    "kimi-k3-wb": ("moonshotai/kimi-k3", "EXACT"),
    "grok-4-7": ("x-ai/grok-4.7", "EXACT"),
    "grok-4-6": ("x-ai/grok-4.6", "EXACT"),
    # 豆包 / Step / MiniMax / 小米
    "seed-2-1-pro-0915": (None, "NONE"),
    "seed-2-1-pro-trae": ("bytedance-seed/seed-2-1-turbo", "SERIES"),
    "doubao-expert": (None, "NONE"),
    "step-5-preview": ("stepfun/step-5-preview", "EXACT"),
    "step5preview-1012": ("stepfun/step-5-preview", "EXACT"),
    "minimax-m3-1": ("minimax/minimax-m3.1-flash", "EXACT"),
    "minimax-m3-wb": ("minimax/minimax-m3", "EXACT"),
    "mimo-v2-6": ("xiaomi/mimo-v2.6-pro", "SERIES"),
    "mimo-v2-6-pro": ("xiaomi/mimo-v2.6-pro", "EXACT"),
    "spacebunny": ("minimax/minimax-m3.1-flash", "EXACT"),
    # 3D（与 2D 同名模型复用同一发布日期）
    "3d-glm-5-3": ("z-ai/glm-5.3", "EXACT"),
    "3d-hy4": ("tencent/hy4-preview", "EXACT"),
    "3d-kimi-k3": ("moonshotai/kimi-k3", "EXACT"),
    "3d-deepseek-v4-flash": ("deepseek/deepseek-v4-flash", "EXACT"),
    "3d-deepseek-v4-pro": ("deepseek/deepseek-v4-pro", "EXACT"),
    "3d-deepseek-v4-1-flash": ("deepseek/deepseek-v4.1-flash", "EXACT"),
    "3d-gpt-6": ("openai/gpt-6-astra", "EXACT"),
    "3d-qwen-3-8-max": ("qwen/qwen3.8-max-0902", "EXACT"),
    "3d-deepseek-v4-flash-vision": ("deepseek/deepseek-v4-flash-vision-exp", "EXACT"),
    "3d-gpt-5-6-sol": ("openai/gpt-5.6-sol", "SERIES"),
    "3d-gpt-5-6-luna": ("openai/gpt-5.6-luna", "SERIES"),
    "3d-glm-5-3-scene": ("z-ai/glm-5.3", "EXACT"),
}


def ensure_model_cache():
    """缓存不存在时联网重抓，避免依赖被 .gitignore 排除的临时文件。"""
    if OR_JSON.exists():
        return
    import urllib.request
    proxy = urllib.request.ProxyHandler({
        "http": "http://127.0.0.1:7897",
        "https": "http://127.0.0.1:7897",
    })
    opener = urllib.request.build_opener(proxy)
    with opener.open("https://openrouter.ai/api/v1/models", timeout=60) as r:
        payload = r.read()
    OR_JSON.parent.mkdir(parents=True, exist_ok=True)
    OR_JSON.write_bytes(payload)
    print("已联网抓取 OpenRouter 模型列表：%d B" % len(payload))


def main():
    ensure_model_cache()
    or_models = {m["id"]: m for m in json.loads(OR_JSON.read_text(encoding="utf-8"))["data"]}
    text = DATA.read_text(encoding="utf-8")
    m = re.search(
        r"window\.SITES\s*=\s*(\[.*?\]);\s*window\.SITES_3D\s*=\s*(\[.*?\]);",
        text, re.S,
    )
    if not m:
        raise SystemExit("!! sites-data.js 结构不符合预期")
    sites = json.loads(m.group(1))
    sites_3d = json.loads(m.group(2))

    slugs = {s["slug"] for s in sites + sites_3d}
    if slugs != set(MAPPING):
        raise SystemExit("!! 映射表与数据集不一致：多=%s 少=%s" % (
            sorted(slugs - set(MAPPING)), sorted(set(MAPPING) - slugs)))

    tally = {"EXACT": 0, "SERIES": 0, "NONE": 0}
    rows = []

    for arr in (sites, sites_3d):
        for s in arr:
            or_id, kind = MAPPING[s["slug"]]
            if or_id is None:
                published = "未公开"
            else:
                model = or_models.get(or_id)
                if not model:
                    raise SystemExit("!! OpenRouter 找不到 %s" % or_id)
                published = datetime.fromtimestamp(
                    model["created"], tz=timezone.utc
                ).strftime("%Y-%m-%d")
            tally[kind] += 1
            rows.append({
                "slug": s["slug"], "model": s["model"], "openrouter_id": or_id,
                "kind": kind, "published": published, "old_cutoff": s.get("cutoff"),
            })

            # 字段改名：cutoff -> published，保持原有键顺序
            rebuilt = {}
            for k, v in s.items():
                if k == "cutoff":
                    rebuilt["published"] = published
                else:
                    rebuilt[k] = v
            if "published" not in rebuilt:
                rebuilt["published"] = published
            s.clear()
            s.update(rebuilt)

    out = (
        "window.SITES = " + json.dumps(sites, ensure_ascii=False, indent=2)
        + ";\n\nwindow.SITES_3D = "
        + json.dumps(sites_3d, ensure_ascii=False, indent=2) + ";\n"
    )
    DATA.write_text(out, encoding="utf-8")
    OUT_MAP.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")

    print("2D=%d 3D=%d | EXACT=%d SERIES=%d NONE=%d" % (
        len(sites), len(sites_3d), tally["EXACT"], tally["SERIES"], tally["NONE"]))
    print("查不到（UI 不渲染徽标）:", ", ".join(
        r["slug"] for r in rows if r["kind"] == "NONE"))
    print("同系列佐证:", ", ".join(r["slug"] for r in rows if r["kind"] == "SERIES"))
    print("映射清单:", OUT_MAP)


if __name__ == "__main__":
    main()
