"""按给定阈值检查 JMeter CSV 结果。退出码 0 通过、1 未达标、2 无法评估。"""

import argparse
import csv
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path


def read_samples(path: Path) -> tuple[list[int], int]:
    elapsed_times = []
    failed_samples = 0
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source, strict=True)
        if not {"elapsed", "success"}.issubset(reader.fieldnames or []):
            raise ValueError("CSV 必须包含 elapsed 和 success 两列")
        for row in reader:
            try:
                elapsed = int(row["elapsed"])
            except (ValueError, TypeError) as exc:
                raise ValueError(f"第 {reader.line_num} 行 elapsed 不是整数") from exc
            success = (row["success"] or "").strip().lower()
            if elapsed < 0 or success not in {"true", "false"}:
                raise ValueError(f"第 {reader.line_num} 行 elapsed 或 success 无效")
            elapsed_times.append(elapsed)
            failed_samples += success == "false"

    if not elapsed_times:
        raise ValueError("结果文件中没有请求样本")
    return elapsed_times, failed_samples


def main() -> int:
    parser = argparse.ArgumentParser(description="检查 JMeter CSV 的 P95 和样本失败率")
    parser.add_argument("result", type=Path, help="带表头的 CSV 格式 JTL 文件")
    parser.add_argument("--max-p95-ms", type=int, required=True, help="允许的最大 P95，单位毫秒")
    parser.add_argument(
        "--max-error-rate-pct", required=True, help="允许的最大样本失败率，单位百分比"
    )
    args = parser.parse_args()

    try:
        max_error_rate = Decimal(args.max_error_rate_pct)
    except InvalidOperation:
        parser.error("允许的最大失败率必须是数字")
    if args.max_p95_ms < 0 or not max_error_rate.is_finite() or not 0 <= max_error_rate <= 100:
        parser.error("P95 上限须大于等于 0，失败率上限须在 0 到 100 之间")

    try:
        elapsed_times, failed_samples = read_samples(args.result)
    except (OSError, ValueError, csv.Error) as exc:
        print(f"无法评估：{exc}", file=sys.stderr)
        return 2

    elapsed_times.sort()
    total = len(elapsed_times)
    # 与 Day 18 报告一致：排序后取向上取整的第 95 百分位。
    p95_rank = (95 * total + 99) // 100
    p95 = elapsed_times[p95_rank - 1]
    error_rate = Decimal(failed_samples * 100) / total
    p95_ok = p95 <= args.max_p95_ms
    error_ok = failed_samples * 100 <= max_error_rate * total

    print(f"请求数 {total}，失败数 {failed_samples}")
    print(f"P95 {p95} ms（上限 {args.max_p95_ms} ms）{'通过' if p95_ok else '未达标'}")
    print(
        f"失败率 {error_rate:.2f}%（上限 {max_error_rate}%）"
        f"{'通过' if error_ok else '未达标'}"
    )
    passed = p95_ok and error_ok
    print(f"综合结果：{'通过' if passed else '未达标'}")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
