#!/usr/bin/env bash
# 运行一次商品列表断言，再用 JTL 判定本地门禁。
set -euo pipefail

if [[ $# -ne 1 || ! ${1-} =~ ^[0-9]+$ ]]; then
    printf '用法：bash %s 预期商品数（非负整数）
' "$0" >&2
    exit 2
fi
expected_count=$1

script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
jmeter_bin=${JMETER_BIN:-"$HOME/tools/apache-jmeter-5.6.3/bin/jmeter"}
if ! command -v "$jmeter_bin" >/dev/null; then
    printf '找不到 JMeter：%s
' "$jmeter_bin" >&2
    exit 2
fi

mkdir -p "$script_dir/load"
run_dir=$(mktemp -d "$script_dir/load/day20_XXXXXXXX")
result="$run_dir/results.jtl"
printf '预期商品数：%s
结果目录：%s
' "$expected_count" "$run_dir"

# 数组中的每一项都作为一个完整参数传给 JMeter。
jmeter_args=(
    -n
    -t "$script_dir/products_assertion_k8s.jmx"
    -l "$result"
    -j "$run_dir/jmeter.log"
    "-Jexpected_product_count=$expected_count"
    -Jjmeter.save.saveservice.output_format=csv
    -Jjmeter.save.saveservice.print_field_names=true
    -Jjmeter.save.saveservice.assertion_results_failure_message=true
)

if "$jmeter_bin" "${jmeter_args[@]}"; then
    printf '
检查 JTL 门禁
'
else
    printf 'JMeter 运行失败（退出码 %s）。日志：%s
' "$?" "$run_dir/jmeter.log" >&2
    exit 2
fi

# 单次请求练习用 5 秒延迟上限，重点验证失败率为 0 的条件。
gate_args=(
    "$result"
    --max-p95-ms 5000
    --max-error-rate-pct 0
)
exec python3 "$script_dir/check_jtl_gate.py" "${gate_args[@]}"
