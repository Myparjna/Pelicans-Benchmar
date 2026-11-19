"""1119-1650 用重新抓取的完整帧重建两张异常动画 WebP。

修复对象：
- gpt-6-1-sol：原始备份 7 帧中 #3 为天气切换瞬间全白帧，补帧后长时间淡白；
- gpt-5-6-luna-codex：原始备份 40 帧为 640x360 页面顶部裁剪，未拍到插画。

做法：
1. 读 03-TempScr/1119-1645-重抓两页动图帧.py 产出的 8 张 1280x900 完整截图；
2. 生成规格与旧备份一致的「原始 webp」（1280x900 / 260ms / loop=0 / quality=78），
   覆盖 02-TempFiles/backup-webp-1118-1720/ 下同名文件，避免后续全量重编码回退到坏帧；
3. 复用 03-TempScr/1119-1410-平滑重编码动图.py 的 encode()，把备份编码为
   640x400 / 130ms 的正式动图，覆盖 thumbs/。

静态 png 原本正常，本脚本不改动。不修改任何被展示的页面 HTML。
"""
import importlib.util
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
REGRAB = ROOT / "02-TempFiles" / "regrab"
BACKUP = ROOT / "02-TempFiles" / "backup-webp-1118-1720"
THUMBS = ROOT / "thumbs"
ENCODER = ROOT / "03-TempScr" / "1119-1410-平滑重编码动图.py"

SLUGS = ["gpt-6-1-sol", "gpt-5-6-luna-codex"]
FRAME_MS_RAW = 260
QUALITY_RAW = 78


def load_encoder():
    spec = importlib.util.spec_from_file_location("smooth_encoder", ENCODER)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    BACKUP.mkdir(parents=True, exist_ok=True)
    enc = load_encoder()

    for slug in SLUGS:
        paths = sorted(REGRAB.glob("%s-[0-9][0-9].png" % slug))
        if len(paths) != 8:
            print("!! %s 帧数异常 (%d)，请先运行 1119-1645-重抓两页动图帧.py"
                  % (slug, len(paths)))
            sys.exit(1)

        frames = []
        for p in paths:
            im = Image.open(p).convert("RGB")
            if im.size != (1280, 900):
                print("!! %s 尺寸异常 %s" % (p.name, im.size))
                sys.exit(1)
            frames.append(im)

        raw = BACKUP / (slug + ".webp")
        frames[0].save(
            raw, format="WEBP", save_all=True, append_images=frames[1:],
            duration=FRAME_MS_RAW, loop=0, quality=QUALITY_RAW, method=4,
        )
        print("%-24s 原始备份 %d 帧 %dKB" % (
            slug, len(frames), raw.stat().st_size // 1024))

        before, after, n = enc.encode(raw, THUMBS / (slug + ".webp"))
        print("%-24s 正式动图 %d 帧 %dKB -> %dKB" % (
            slug, n, before // 1024, after // 1024))
        for im in frames:
            im.close()

    print("完成")


if __name__ == "__main__":
    main()
