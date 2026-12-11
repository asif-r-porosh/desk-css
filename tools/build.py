#!/usr/bin/env python3
"""Build dist/ from src/.

Usage:
  python3 tools/build.py
      Writes dist/desk.css, dist/desk.min.css, dist/desk.icons.css and
      dist/desk.icons.min.css, copies src/DESK.md and src/check.py to dist/, copies the two
      paper texture pictures src/paper/*.webp to dist/paper/ (tools/make_paper.py draws them), and
      refreshes the icon cheat sheet in docs.html (and templates/showcase.html
      when present). Needs only Python 3.

  python3 tools/build.py --fonts <open-sans-package> <noto-sans-mono-package>
      Same, after copying the web fonts into dist/fonts/ unchanged. The two arguments are the
      installed npm packages @fontsource/open-sans and @fontsource/noto-sans-mono
      (the folders under node_modules/@fontsource/). Copies the Latin and extended-Latin
      files named by FONT_FILES and FONT_SLICES, and the two licences.

  python3 tools/build.py --icons <symbols-nerd-font.ttf>
      Same, after rebuilding the icon font (needs fonttools and brotli):
        - the icons listed in tools/icons.txt -> src/desk-icons.woff2
        - dist/icons.json (name -> code)

Sources: src/desk.css (hand-edited), src/desk.icons.css (template), src/desk-icons.woff2,
src/DESK.md and src/check.py (the guide and checker for coding agents, copied as they are),
src/paper/*.webp (the paper texture, copied as it is).
"""
import base64
import json
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src")
DIST = os.path.join(ROOT, "dist")
EMBED_LIMIT = 30 * 1024

LAYOUT_FEATURES = "kern,liga,ccmp,locl,mark,mkmk,tnum,case"

# (our file name, Fontsource file name without the subset and extension)
FONT_FILES_SANS = [("OpenSans-Regular", "open-sans-%s-400-normal"), ("OpenSans-Italic", "open-sans-%s-400-italic"),
                   ("OpenSans-Medium", "open-sans-%s-500-normal"), ("OpenSans-SemiBold", "open-sans-%s-600-normal")]
FONT_FILES_MONO = [("NotoSansMono-Regular", "noto-sans-mono-%s-400-normal")]
FONT_SLICES = [("Latin1", "latin"), ("Latin2", "latin-ext")]   # Latin1: basic Latin and common punctuation. Latin2: extended Latin, loaded only when a page needs it.


# ---------- fonts (optional step) ----------

def need_tools():
    if not shutil.which("pyftsubset"):
        sys.exit("pyftsubset not found. The icon font needs fonttools and brotli: pip install fonttools brotli")


def read_text(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def read_bytes(path):
    with open(path, "rb") as fh:
        return fh.read()


def write_text(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def subset(src, out, unicodes=None, glyph_unicodes=None, features=LAYOUT_FEATURES):
    args = ["pyftsubset", src, f"--output-file={out}", "--flavor=woff2",
            f"--layout-features={features}", "--no-hinting", "--desubroutinize"]
    if unicodes:
        args.append(f"--unicodes={unicodes}")
    if glyph_unicodes:
        args.append("--unicodes=" + ",".join(f"U+{c:X}" for c in glyph_unicodes))
    subprocess.run(args, check=True)


def read_icons():
    icons = []
    with open(os.path.join(ROOT, "tools", "icons.txt"), encoding="utf-8") as fh:
        group = ""
        for line in fh:
            line = line.strip()
            if line.startswith("# ") and not line.startswith("# alias"):
                group = line[2:]
            if not line or line.startswith("#"):
                continue
            alias, glyph = line.split()
            icons.append((group, alias, glyph))
    return icons


def copy_fonts(sans_pkg, mono_pkg):
    fonts = os.path.join(DIST, "fonts")
    os.makedirs(fonts, exist_ok=True)
    count = 0
    for pkg, files, licence_name in ((sans_pkg, FONT_FILES_SANS, "LICENSE-Open-Sans.txt"),
                                     (mono_pkg, FONT_FILES_MONO, "LICENSE-Noto-Sans-Mono.txt")):
        for ours, stem in files:
            for tag, subset in FONT_SLICES:
                src = os.path.join(pkg, "files", (stem % subset) + ".woff2")
                if not os.path.exists(src):
                    sys.exit(f"missing {src}")
                shutil.copyfile(src, os.path.join(fonts, f"{ours}-{tag}.woff2"))
                count += 1
        licence = os.path.join(pkg, "LICENSE")
        if not os.path.exists(licence):
            sys.exit(f"missing {licence}")
        shutil.copyfile(licence, os.path.join(fonts, licence_name))
    print(f"fonts: {count} files (Open Sans, Noto Sans Mono), copied unchanged")


def build_icons(symbols):
    from fontTools.ttLib import TTFont

    by_name = {}
    for code, name in TTFont(symbols).getBestCmap().items():
        by_name.setdefault(name, code)
    icons = read_icons()
    missing = [g for _, _, g in icons if g not in by_name]
    if missing:
        sys.exit("icons not in font: " + ", ".join(missing))
    codes = sorted({by_name[g] for _, _, g in icons})
    subset(symbols, os.path.join(SRC, "desk-icons.woff2"), glyph_unicodes=codes, features="")

    data = [{"group": g, "name": a, "code": f"{by_name[n]:X}", "glyph": n} for g, a, n in icons]
    write_text(os.path.join(DIST, "icons.json"), json.dumps(data, indent=1))
    print(f"icons: {len(icons)} icons")


# ---------- css ----------

def minify(css):
    """Drop comments (except /*! banners) and needless whitespace. Strings and url() are kept as they are."""
    keep = []

    def protect(m):
        text = m.group(0)
        if text.startswith("/*") and not text.startswith("/*!"):
            return ""
        keep.append(text)
        return f"\x00{len(keep) - 1}\x00"

    css = re.sub(r'/\*.*?\*/|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|url\([^)]*\)', protect, css, flags=re.S)
    css = re.sub(r"\s+", " ", css)
    css = re.sub(r" ?([{};,]) ?", r"\1", css)       # around braces, semicolons, commas
    css = re.sub(r":\s+", ":", css)                  # after a colon (never before: "a :hover" differs from "a:hover")
    css = css.replace(";}", "}").strip()
    css = re.sub(r"\x00(\d+)\x00", lambda m: keep[int(m.group(1))], css)
    # banners get their own line
    return re.sub(r"(/\*!.*?\*/) ?", r"\1\n", css, flags=re.S)


def write(name, text):
    write_text(os.path.join(DIST, name), text if text.endswith("\n") else text + "\n")


def build_css():
    os.makedirs(DIST, exist_ok=True)
    core = read_text(os.path.join(SRC, "desk.css"))

    font = read_bytes(os.path.join(SRC, "desk-icons.woff2"))
    if len(font) > EMBED_LIMIT:
        sys.exit(f"icon font is {len(font)} bytes; over the {EMBED_LIMIT} byte embed limit")
    face = ("@font-face {\n  font-family: \"DeskIcons\";\n  font-display: block;\n"
            f"  src: url(data:font/woff2;base64,{base64.b64encode(font).decode()}) format(\"woff2\");\n"
            "  unicode-range: U+F0000-F1FFF;\n}")
    icons = read_text(os.path.join(SRC, "desk.icons.css")).replace("/*@@ICON_FONT@@*/", face)

    write("desk.css", core)
    write("desk.min.css", minify(core))
    write("desk.icons.css", icons)
    write("desk.icons.min.css", minify(icons))


# ---------- icon cheat sheet ----------

def build_cheatsheet():
    data = json.loads(read_text(os.path.join(DIST, "icons.json")))
    rows, group = [], None
    for d in data:
        if d["group"] != group:
            if group is not None:
                rows.append('        </div>')
            group = d["group"]
            rows.append(f'        <h3>{group}</h3>')
            rows.append('        <div class="grid cols-6 gap-sm">')
        rows.append(f'          <div class="row nowrap gap-sm" data-code="&amp;#x{d["code"]};" title="{d["glyph"]}">'
                    f'<span class="icon-lg">&#x{d["code"]};</span>'
                    f'<span class="text-sm">{d["name"]}<br><code class="text-xs">&amp;#x{d["code"]};</code></span></div>')
    rows.append('        </div>')
    for page in ("docs.html", "templates/showcase.html"):
        path = os.path.join(ROOT, page)
        if not os.path.exists(path):
            continue
        html = read_text(path)
        html, count = re.subn(r"(<!--@@ICONS-->).*?(<!--@@/ICONS-->)",
                              lambda m: m.group(1) + "\n" + "\n".join(rows) + "\n      " + m.group(2),
                              html, flags=re.S)
        if count != 1:
            print(f"warning: {page} has {count} icon markers (<!--@@ICONS--> ... <!--@@/ICONS-->), expected 1; left unchanged", file=sys.stderr)
            continue
        write_text(path, html)


def copy_paper():
    """src/paper/*.webp (the two paper texture pictures) -> dist/paper/"""
    src = os.path.join(SRC, "paper")
    dst = os.path.join(DIST, "paper")
    os.makedirs(dst, exist_ok=True)
    for name in sorted(os.listdir(src)):
        if name.endswith(".webp"):
            shutil.copyfile(os.path.join(src, name), os.path.join(dst, name))


def copy_agent_files():
    for name in ("DESK.md", "check.py"):
        shutil.copyfile(os.path.join(SRC, name), os.path.join(DIST, name))


def report():
    import gzip
    for name in ("desk.css", "desk.min.css", "desk.icons.css", "desk.icons.min.css"):
        raw = read_bytes(os.path.join(DIST, name))
        print(f"dist/{name}: {len(raw)/1024:.1f} KB, {len(gzip.compress(raw, 9))/1024:.1f} KB gzipped")


def main():
    args = sys.argv[1:]
    if args and args[0] == "--fonts" and len(args) == 3:
        copy_fonts(args[1], args[2])
    elif args and args[0] == "--icons" and len(args) == 2:
        need_tools()
        build_icons(args[1])
    elif args:
        sys.exit(__doc__)
    build_css()
    copy_paper()
    copy_agent_files()
    build_cheatsheet()
    report()


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:   # output piped into head and the like
        sys.stderr.close()
