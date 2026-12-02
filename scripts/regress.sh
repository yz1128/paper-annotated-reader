#!/usr/bin/env bash
# 一键回归：四张样张必跑（2 批注 + 2 mini），真件与 PDF 可选。
# 用法: bash scripts/regress.sh [输出目录] [真件.html] [真件_data.js] [真件.pdf]
# 例:   bash scripts/regress.sh /c/Users/Yanz/Desktop/out "C:/Users/Yanz/Desktop/x-annotated.html" /path/x_data.js "C:/Users/Yanz/Desktop/x-annotated.pdf"
set -u
DIR="$(cd "$(dirname "$0")/.." && { pwd -W 2>/dev/null || pwd; })"
BASE="${LOCALAPPDATA:-$HOME/AppData/Local}/hermes/cache/scratch/par-regress"
OUT="${1:-$BASE}"
mkdir -p "$OUT"
fail=0

# run <名字> <data.js> <out.html> [--sample]
run() {
  local name="$1" data="$2" out="$3" sample="${4:-}"
  rm -f "$out"   # 先删旧件：build 失败不写文件，prerender 会对旧件静默 SKIP
  if ! node "$DIR/scripts/build-from-data.js" "$data" "$out" >/dev/null 2>&1; then
    echo "✗ $name：build 失败"; return 1
  fi
  if ! node "$DIR/scripts/prerender.js" "$out" >/dev/null 2>&1; then
    echo "✗ $name：prerender 失败"; return 1
  fi
  local line
  line=$(timeout 180 python "$DIR/scripts/verify.py" "$out" "$data" $sample 2>&1 | tail -1)
  echo "$name: $line"
  case "$line" in *"0 fail / 0 warn"*) return 0 ;; *) return 1 ;; esac
}

run "样张·双语" "$DIR/templates/example-data.js"    "$OUT/ex.html" --sample || fail=1
run "样张·中文" "$DIR/templates/example-data-zh.js" "$OUT/zh.html" --sample || fail=1

# mini 模板（单页）：三布局样张 + 纯文字样张
run_mini() {
  local name="$1" data="$2" out="$3"
  rm -f "$out"
  if ! node "$DIR/scripts/build-mini.js" "$data" "$out" >/dev/null 2>&1; then
    echo "✗ $name：build 失败"; return 1
  fi
  if ! node "$DIR/scripts/prerender-mini.js" "$out" >/dev/null 2>&1; then
    echo "✗ $name：prerender 失败"; return 1
  fi
  local line
  line=$(timeout 180 python "$DIR/scripts/verify-mini.py" "$out" "$data" --sample 2>&1 \
         | grep -E "fail" | grep -vE "人眼" | tail -1)
  echo "$name: $line"
  case "$line" in *"0 fail / 0 warn"*) return 0 ;; *) return 1 ;; esac
}
run_mini "样张·mini 三布局" "$DIR/templates/example-mini.js"       "$OUT/mini1.html" || fail=1
run_mini "样张·mini 纯文字" "$DIR/templates/example-mini-plain.js" "$OUT/mini2.html" || fail=1

if [ $# -ge 3 ]; then
  run "真件" "$3" "$2" || fail=1
fi

if [ $# -ge 4 ]; then
  pdf_line=$(timeout 180 python "$DIR/scripts/verify.py" --pdf "$4" 2>&1 | tail -1)
  echo "PDF: $pdf_line"
  case "$pdf_line" in *"0 fail"*) : ;; *) fail=1 ;; esac
fi

if [ $fail -eq 0 ]; then echo "全部通过"; else echo "有失败项，别交付"; fi
exit $fail
