"""1119-1645 诊断并重新抓取两个异常条目的动画帧。

背景：
- gpt-6-1-sol 原始帧含天气切换瞬间的全白帧，补帧后展开为长时间淡白画面；
- gpt-5-6-luna-codex 原始帧为 640x360 的页面顶部裁剪，未拍到鹈鹕插画。

本脚本只用 sites/ 里的展厅副本做无头 Chrome 截图，输出到 02-TempFiles/regrab/，
不修改任何被展示的页面 HTML，也不直接覆盖 thumbs/。
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageStat

ROOT = Path(__file__).resolve().parents[1]
SITES = ROOT / "sites"
OUT = ROOT / "02-TempFiles" / "regrab"
TMP = Path(r"C:\Users\mypra\AppData\Local\Temp\pel-regrab-1119")
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

SLUGS = ["gpt-6-1-sol", "gpt-5-6-luna-codex"]
BUDGETS = [900, 1150, 1400, 1650, 1900, 2150, 2400, 2650]
SIZE = (1280, 900)


def shoot(html_path, out_png, budget):
    subprocess.run(
        [
            CHROME,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            "--no-first-run",
            "--window-size=%d,%d" % SIZE,
            "--virtual-time-budget=%d" % budget,
            "--screenshot=%s" % out_png,
            "file:///" + str(html_path).replace("\\", "/"),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        timeout=90,
    )


def frame_stats(im):
    small = im.convert("RGB").resize((160, 100))
    st = ImageStat.Stat(small)
    mean = sum(st.mean) / 3
    stddev = sum(st.stddev) / 3
    return mean, stddev


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir(parents=True, exist_ok=True)
    TMP.mkdir(parents=True, exist_ok=True)

    for slug in SLUGS:
        src = SITES / (slug + ".html")
        tmp_html = TMP / (slug + ".html")
        shutil.copyfile(src, tmp_html)

        frames = []
        for i, budget in enumerate(BUDGETS):
            p = OUT / ("%s-%02d.png" % (slug, i))
            shoot(tmp_html, p, budget)
            if p.exists() and p.stat().st_size > 1000:
                im = Image.open(p)
                mean, stddev = frame_stats(im)
                print("%-24s #%02d %s mean=%.1f std=%.1f" % (
                    slug, i, im.size, mean, stddev))
                frames.append((p, mean, stddev))
            else:
                print("%-24s #%02d FAILED" % (slug, i))
        sys.stdout.flush()

        if not frames:
            print("!! 无可用帧:", slug)
            continue

        cols = 4
        tw, th = 320, 225
        rows = (len(frames) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * tw, rows * (th + 18)), (245, 245, 245))
        d = ImageDraw.Draw(sheet)
        for i, (p, mean, stddev) in enumerate(frames):
            fr = Image.open(p).convert("RGB").resize((tw, th))
            x, y = (i % cols) * tw, (i // cols) * (th + 18)
            sheet.paste(fr, (x, y))
            d.text((x + 4, y + th + 2), "#%02d mean=%.0f std=%.0f" % (i, mean, stddev),
                   fill=(0, 0, 0))
        contact = OUT / ("%s-regrab-contact.png" % slug)
        sheet.save(contact)
        print("  拼图 ->", contact)

    shutil.rmtree(TMP, ignore_errors=True)
    print("完成")


if __name__ == "__main__":
    main()
