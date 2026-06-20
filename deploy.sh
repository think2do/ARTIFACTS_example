#!/usr/bin/env bash
# 源文件 prd.md 有变化时:重新生成 index.html → commit & push（触发 Vercel 自动部署）。
# 由 Stop hook 每轮调用;无变化必须跳过,否则狂刷 Vercel 部署额度。
set -euo pipefail
cd "$(dirname "$0")"

# 不在 git 仓库 / 没远端时,本机也能跑通（只生成不推送）
if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  python3 generate.py
  echo "[deploy] 非 git 仓库,仅本机生成（连 Vercel 后会自动推送）"
  exit 0
fi

# 以源文件 prd.md 为准判断有无变化;没改就跳过(index.html 含时间戳,不宜直接比对)
if git diff --quiet -- prd.md && git diff --cached --quiet -- prd.md; then
  echo "[deploy] prd.md 无变化,跳过部署"
  exit 0
fi

python3 generate.py
git add prd.md index.html
git commit -q -m "docs: update PRD [auto]"
git push -q
echo "[deploy] 已 push,Vercel 将自动部署"
