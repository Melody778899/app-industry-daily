#!/usr/bin/env bash
# 创建 GitHub 仓库、推送代码并启用 Pages（需已安装 gh 且 gh auth login）
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

REPO_NAME="${1:-app-industry-daily}"

if ! command -v gh >/dev/null 2>&1; then
  echo "未检测到 GitHub CLI (gh)。请先安装："
  echo "  https://cli.github.com/"
  echo ""
  echo "或手动操作："
  echo "  1. 在 https://github.com/new 创建仓库 $REPO_NAME"
  echo "  2. git remote add origin git@github.com:<用户名>/$REPO_NAME.git"
  echo "  3. git push -u origin main"
  echo "  4. 仓库 Settings → Pages → Source 选 GitHub Actions"
  exit 1
fi

if ! gh auth status >/dev/null 2>&1; then
  echo "请先登录 GitHub：gh auth login"
  exit 1
fi

python3 scripts/build-viewer.py

if git remote get-url origin >/dev/null 2>&1; then
  echo "已有 remote origin，直接推送..."
else
  echo "创建 GitHub 仓库: $REPO_NAME"
  gh repo create "$REPO_NAME" --public --source=. --remote=origin --push
fi

git push -u origin main

echo ""
echo "启用 GitHub Pages（GitHub Actions）..."
gh api "repos/{owner}/{repo}/pages" -X POST -f build_type=workflow 2>/dev/null || true

OWNER=$(gh repo view --json owner -q .owner.login)
echo ""
echo "部署完成后，公网地址约为："
echo "  https://${OWNER}.github.io/${REPO_NAME}/"
echo ""
echo "可在 Actions 页查看部署进度："
echo "  https://github.com/${OWNER}/${REPO_NAME}/actions"
