# Day 20 · JMeter + 质量门禁串成一条命令

## 脚本:sandbox/run_products_gate.sh

流程:参数校验 → Bash 数组传 JMeter 参数 → 单次 GET /products(带响应体断言)
→ check_jtl_gate.py 检查 JTL → `exec` 把门禁退出码作为脚本退出码。

```bash
bash ~/qa-lab/sandbox/run_products_gate.sh 3   # 预期 3 个商品
echo $?    # 0 = 通过
bash ~/qa-lab/sandbox/run_products_gate.sh 4   # 预期 4 个商品(实际 3)
echo $?    # 1 = 未达标
```

实测(本地 K8s 环境):预期 3 → 通过,退出码 0;预期 4 → 失败数 1、未达标,退出码 1。

## 退出码三态(流水线就靠它)

| 退出码 | 含义 | CI 行为 |
|---:|---|---|
| 0 | 检查通过 | 放行 |
| 1 | 样本未达标(P95 超限 / 断言失败) | 拦截 |
| 2 | 无法完成检查(参数错、找不到 JMeter、JTL 为空) | 同样拦截,但要排查环境 |

`&&` 链:`命令A && 命令B` 只有 A 返回 0 才执行 B——本地模拟流水线的办法。

## 踩坑:两条命令粘成一行

`echo $?bash ... 4` 被当成一条执行,`$?` 先展开成上次的 0,
后面文字被 bash 当参数——**看到 `0bash` 就是这个原因**。对策:一条一条执行,别拼行。

## 认知

流水线放行的依据是**门禁脚本的退出码**,不是 JMeter 进程是否跑完。
JMeter 正常结束 ≠ 测试通过;退出码才是机器可判定的结论。
