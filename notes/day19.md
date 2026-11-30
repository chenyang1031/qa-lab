# Day 19 · JMeter 响应体断言:HTTP 200 不代表数据正确

## 背景

之前的门禁只看 HTTP 状态码和样本失败数。今天加 **JSR223 断言**(Groovy + JsonSlurper):
检查响应体必须是 JSON 数组,且商品数量等于 `-Jexpected_product_count` 传入的预期值。

脚本:sandbox/products_assertion_k8s.jmx(单线程,只发一次 GET /products)。

## 对照实验(实测)

| 预期商品数 | HTTP 状态码 | JMeter 判定 | failureMessage |
|---:|---:|---|---|
| 3 | 200 | success=true | (空) |
| 4 | 200 | **success=false** | 预期商品数 4,实际 3 |

两次 JMeter 进程**退出码都是 0**——样本失败记录在 JTL 的 `success` 字段里,
不看进程退出码。要让 CI 拦截,必须用 check_jtl_gate.py 读 JTL 转成退出码。

## 踩坑:行尾反斜杠漏写

一条命令的 `-l "$RUN_DIR/expected-4.jtl"` 行尾漏了 `\`,
后面的 `-j ...` 变成独立命令报 command not found,`-Jexpected_product_count=4` 没传进去,
断言用了默认值 3——**文件名叫 expected-4.jtl,内容测的却是 3 个商品**。

教训:①续行符 `\` 必须在行尾 ②文件名 ≠ 内容,验收要看 JTL 里的实际记录 ③出问题时把 JTL 拿 analyze/grep 核对。

## 与门禁的闭环

check_jtl_gate.py 把 `success=false` 计入失败率 → 预期 4 的 JTL 门禁退出码 `1`,
预期 3 的退出码 `0`——响应体断言的失败成功传导到门禁。
