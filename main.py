# main.py — entrypoint for THE DAY'S WORLD, Saturday 5 December 2026
# (news-image-20261205, stage 2). The finished page was rendered at
# build time by render.py from content.py and is held in the repo as
# page.png; this program copies it to the required output path.
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "page.png")


def main():
    out_dir = sys.argv[1] if len(sys.argv) > 1 else "/output"
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SRC, dst)
    size = os.path.getsize(dst)
    if size > 1024 * 1024:
        raise SystemExit(f"entry.png is {size} bytes, over the 1 MiB limit")
    print(f"entry.png written: {size} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
