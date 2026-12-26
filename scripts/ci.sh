#!/usr/bin/env bash
# CI: chay moi testbench tu kiem tra (tb/tb_*.v), pytest va cocotb. Thoat khac 0 neu co loi.
set -u
cd "$(dirname "$0")/.."
PY=${PY:-python3}
[ -x .venv/bin/python ] && PY=.venv/bin/python
TMP=$(mktemp -d)
RTL=$(ls rtl/*.v | grep -v -E 'board_top|cmul_smoke')
fail=0
for tb in tb/tb_*.v; do
  name=$(basename "$tb" .v)
  if ! iverilog -g2012 -o "$TMP/$name.vvp" "$tb" $RTL; then
    echo "[$name] COMPILE FAIL"; fail=1; continue
  fi
  out=$(vvp "$TMP/$name.vvp")
  if echo "$out" | grep -q "FAIL"; then
    echo "[$name] FAIL"; echo "$out" | grep "FAIL" | head -5; fail=1
  elif echo "$out" | grep -q "PASS"; then
    echo "[$name] PASS"
  else
    echo "[$name] NO RESULT"; fail=1
  fi
done
$PY -m pytest -q tests/test_fixedpoint.py || fail=1
$PY tests/cocotb/test_cmul.py || fail=1
rm -rf "$TMP"
if [ $fail -eq 0 ]; then echo "CI: ALL PASS"; else echo "CI: FAILED"; fi
exit $fail
