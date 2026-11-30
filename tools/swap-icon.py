#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""按北京时间「一天换一个图标」：奇数天用图标 A，偶数天用图标 B。

起始日 2026-11-30 记为第 1 天（图标 A）。
由 .github/workflows/daily-icon.yml 每天 00:05(北京) 自动执行；
也可以在本地直接跑，不带参数即按当天日期处理。

用法:
    python3 tools/swap-icon.py            # 按当天
    python3 tools/swap-icon.py 2026-12-01 # 指定日期（调试用）
"""
import datetime
import pathlib
import re
import sys

BASE = "https://gh-proxy.org/https://raw.githubusercontent.com/tao200672/API/main/icons/"
ICON_A = BASE + "kishuto-live.gif"    # 第 1、3、5… 天：白发骑士少女
ICON_B = BASE + "kishuto-live2.gif"   # 第 2、4、6… 天：手绘 Saber
START = datetime.date(2026, 11, 30)

FILES = [
    "Kishuto_API/tvbox.json",
    "test/tvbox.json",
    "Py-Online/tvbox.json",
    "Pure_JAR/tvbox.json",
]

ROOT = pathlib.Path(__file__).resolve().parent.parent


def bj_today():
    """GitHub Actions 跑在 UTC，这里统一换算成北京时间。"""
    return (datetime.datetime.utcnow() + datetime.timedelta(hours=8)).date()


def pick(day=None):
    day = day or bj_today()
    idx = (day - START).days % 2
    return (ICON_A if idx == 0 else ICON_B), idx, day


def patch(path, url):
    p = ROOT / path
    s = p.read_text(encoding="utf-8")
    out = s
    for key in ("logo", "icon"):
        out, n = re.subn(
            r'("%s"\s*:\s*")[^"]+(")' % key,
            lambda m: m.group(1) + url + m.group(2),
            out,
            count=1,
        )
        if n != 1:
            raise SystemExit("!! %s 里找不到 %s 字段" % (path, key))
    if out != s:
        p.write_text(out, encoding="utf-8")
        return True
    return False


def main():
    day = None
    if len(sys.argv) > 1:
        day = datetime.date.fromisoformat(sys.argv[1])
    url, idx, day = pick(day)
    changed = [f for f in FILES if patch(f, url)]
    print("北京时间 %s | 第 %d 天 | 图标 %s" % (day, idx + 1, url.rsplit("/", 1)[-1]))
    print("改动文件:", changed if changed else "无（已经是目标图标）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
