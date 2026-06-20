#!/usr/bin/env python3
"""把 prd.md 渲染成排版漂亮、自包含的 index.html（内置轻量 markdown 渲染，无外部依赖）。"""
import datetime
import html
import pathlib
import re

ROOT = pathlib.Path(__file__).parent
SRC = ROOT / "prd.md"
md = SRC.read_text(encoding="utf-8")


def inline(text):
    """行内：转义后处理 代码 / 粗体 / 斜体 / 链接。"""
    out, codes = text, []

    def stash(m):
        codes.append(m.group(1))
        return f"\x00{len(codes)-1}\x00"

    out = re.sub(r"`([^`]+)`", stash, out)          # 先抠出 `code`，避免被转义影响
    out = html.escape(out)
    out = re.sub(r"\[([^\]]+)\]\(([^)]+)\)",
                 lambda m: f'<a href="{html.escape(m.group(2))}" target="_blank">{m.group(1)}</a>', out)
    out = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", out)
    out = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", out)
    out = re.sub(r"\x00(\d+)\x00",
                 lambda m: f"<code>{html.escape(codes[int(m.group(1))])}</code>", out)
    return out


def render(md_text):
    lines = md_text.split("\n")
    out, i = [], 0
    while i < len(lines):
        line = lines[i]

        # 代码块 ```
        if line.startswith("```"):
            buf, i = [], i + 1
            while i < len(lines) and not lines[i].startswith("```"):
                buf.append(lines[i]); i += 1
            i += 1
            out.append(f"<pre><code>{html.escape(chr(10).join(buf))}</code></pre>")
            continue

        # 标题
        m = re.match(r"(#{1,6})\s+(.*)", line)
        if m:
            lv = len(m.group(1))
            out.append(f"<h{lv}>{inline(m.group(2))}</h{lv}>"); i += 1
            continue

        # 分隔线
        if re.match(r"^---+\s*$", line):
            out.append("<hr>"); i += 1
            continue

        # 引用
        if line.startswith(">"):
            buf = []
            while i < len(lines) and lines[i].startswith(">"):
                buf.append(lines[i].lstrip(">").strip()); i += 1
            out.append(f"<blockquote>{inline(' '.join(buf))}</blockquote>")
            continue

        # 表格
        if "|" in line and i + 1 < len(lines) and re.match(r"^\s*\|?[\s:|-]+\|?\s*$", lines[i + 1]):
            header = [c.strip() for c in line.strip().strip("|").split("|")]
            i += 2
            rows = []
            while i < len(lines) and "|" in lines[i]:
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")]); i += 1
            th = "".join(f"<th>{inline(c)}</th>" for c in header)
            trs = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in rows)
            out.append(f"<table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table>")
            continue

        # 列表（- * 或 1.，支持 [ ]/[x] 复选框）
        if re.match(r"^\s*([-*]|\d+\.)\s+", line):
            ordered = bool(re.match(r"^\s*\d+\.", line))
            tag = "ol" if ordered else "ul"
            items = []
            while i < len(lines) and re.match(r"^\s*([-*]|\d+\.)\s+", lines[i]):
                content = re.sub(r"^\s*([-*]|\d+\.)\s+", "", lines[i])
                cb = re.match(r"\[([ xX])\]\s+(.*)", content)
                if cb:
                    checked = cb.group(1).lower() == "x"
                    mark = "☑" if checked else "☐"
                    items.append(f'<li class="task">{mark} {inline(cb.group(2))}</li>')
                else:
                    items.append(f"<li>{inline(content)}</li>")
                i += 1
            out.append(f"<{tag}>{''.join(items)}</{tag}>")
            continue

        # 空行
        if line.strip() == "":
            i += 1
            continue

        # 段落（连续非空行合并）
        buf = []
        while i < len(lines) and lines[i].strip() and not re.match(r"^(#{1,6}\s|>|```|---+\s*$|\s*([-*]|\d+\.)\s)", lines[i]):
            buf.append(lines[i]); i += 1
        out.append(f"<p>{inline(' '.join(buf))}</p>")

    return "\n".join(out)


title_m = re.search(r"^#\s+(.*)", md, re.M)
title = html.escape(title_m.group(1)) if title_m else "PRD"
ver_m = re.search(r"版本\s*(v[\d.]+)", md)
version = ver_m.group(1) if ver_m else ""
updated = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
body = render(md)

HTML = f"""<!doctype html>
<html lang="zh">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="refresh" content="30">
<title>{title}</title>
<style>
  :root {{ color-scheme: light dark; }}
  * {{ box-sizing: border-box; }}
  body {{ font: 16px/1.75 -apple-system, "PingFang SC", system-ui, sans-serif;
         margin: 0; background: #0f1115; color: #d7dbe0;
         display: flex; justify-content: center; padding: 5vh 16px 12vh; }}
  .doc {{ width: 100%; max-width: 760px; }}
  .meta {{ display: flex; gap: 8px; align-items: center; flex-wrap: wrap;
          font-size: 13px; color: #9aa3af; margin-bottom: 28px; }}
  .badge {{ background: #1f2530; border: 1px solid #2c3340; border-radius: 999px;
           padding: 3px 12px; }}
  .badge.live::before {{ content: "● "; color: #22c55e; }}
  h1 {{ font-size: 30px; margin: 0 0 14px; line-height: 1.3; }}
  h2 {{ font-size: 22px; margin: 36px 0 12px; padding-bottom: 8px;
       border-bottom: 1px solid #232834; }}
  h3 {{ font-size: 17px; margin: 24px 0 8px; color: #c2c8d0; }}
  p {{ margin: 12px 0; }}
  a {{ color: #60a5fa; }}
  strong {{ color: #f1f3f5; }}
  code {{ background: #1c2129; border: 1px solid #2a313c; border-radius: 5px;
         padding: 1px 6px; font-size: .88em; font-family: ui-monospace, Menlo, monospace; }}
  pre {{ background: #14181f; border: 1px solid #232834; border-radius: 10px;
        padding: 16px; overflow-x: auto; }}
  pre code {{ background: none; border: none; padding: 0; color: #9fd3ff; }}
  blockquote {{ margin: 16px 0; padding: 10px 16px; border-left: 3px solid #6366f1;
               background: #161a21; border-radius: 0 8px 8px 0; color: #aeb6c2; }}
  ul, ol {{ padding-left: 22px; }}
  li {{ margin: 6px 0; }}
  li.task {{ list-style: none; margin-left: -22px; }}
  hr {{ border: none; border-top: 1px solid #232834; margin: 28px 0; }}
  table {{ border-collapse: collapse; width: 100%; margin: 16px 0; font-size: 14px; }}
  th, td {{ border: 1px solid #2a313c; padding: 8px 12px; text-align: left; }}
  th {{ background: #1a1f28; color: #e6e8eb; }}
  footer {{ margin-top: 48px; font-size: 12px; color: #5b6472; text-align: center; }}
</style>
</head>
<body>
  <div class="doc">
    <div class="meta">
      <span class="badge live">实时同步</span>
      {f'<span class="badge">{version}</span>' if version else ''}
      <span class="badge">最后更新 {updated}</span>
    </div>
    {body}
    <footer>页面每 30s 自动刷新 · 内容更新后约 30~60s 上线 · 由 generate.py 渲染</footer>
  </div>
</body>
</html>
"""

(ROOT / "index.html").write_text(HTML, encoding="utf-8")
print(f"generated index.html  ({title} {version})")
