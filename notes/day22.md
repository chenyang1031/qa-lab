# Day 22 · 参数化边界矩阵 + Mockito 打桩

## 一、参数化边界矩阵(@ParameterizedTest + @CsvSource)

一个方法 + 7 行数据 = 7 条独立测试,失败会精确报出是哪一行。

| 库存 | 买 | 预期 | 验证的边界 |
|---:|---:|---|---|
| 5 | 5 | true | 恰好相等(变异实验抓过的那侧) |
| 4 | 5 | false | 差 1 件 |
| 100 | 100 | true | 大数相等 |
| 0 | 1 | false | 零库存 |
| 5 | 0 | false | 买 0 件 |
| 5 | -1 | false | 买负数 |
| 6 | 3 | true | 正常购买(作业行) |

全部通过 → `quantity > 0` 和 `stock >= quantity` 两条安检在所有边界上都正确。

## 二、Mockito 打桩(Controller 层)

- `@Mock StockService`:假 Service,不执行真实业务
- `@InjectMocks StockController`:把假对象注入被测的 Controller
- `given(...).willReturn(true)`:预设特定输入的返回值(打桩)
- `verify(stockService).canOrder(5, 5)`:证明 Controller 用正确参数调用了 Service

分层测试思想:Controller 只验"接参数、调依赖、返回结果";业务真假归 StockServiceTest。
哪一层出问题,哪一层的测试就红。

## 三、踩坑

`given` 在 `BDDMockito` 包里,不是 `Mockito`——
第一次编译报 `cannot find symbol: method given`,改导入后解决。

## 四、验证结果

`mvn clean test` → **Tests run: 11, Failures: 0, Errors: 0**(参数化 7 行 + 原有 2 条 + Controller 2 条)
