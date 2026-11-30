# Day 21 · Java 第一课:Spring Boot 最小服务 + JUnit 边界用例 + 变异实验

## 环境

- WSL 有 Java 17 JRE,补装了 Corretto 17 JDK(`~/tools/java17-corretto`,含 javac)
- Maven 用 `-gs ~/tools/qa-lab-maven-settings.xml` 指定干净配置,
  绕开 E 盘旧 settings.xml 的仓库地址问题(本课依赖从 Maven 中央仓库下载)
- 项目:~/qa-lab/java-shop(Spring Boot 3.5.16 + web starter,Maven 标准 layout)

## 项目结构(对照 FastAPI 版分层)

| 文件 | 职责 | 对应 Python 版 |
|---|---|---|
| ShopApplication.java | 入口,@SpringBootApplication | main.py |
| StockService.java(@Service) | 业务:canOrder(stock, quantity) = quantity>0 && stock>=quantity | order_service.py |
| StockController.java(@RestController) | GET /api/stock/check 接口 | routers |
| StockServiceTest.java | JUnit 5 单测,不起 Spring、不发请求,直接调方法 | pytest 用例 |

## 两条边界用例

```java
@Test
void allowsOrderWhenStockExactlyMatchesQuantity() {
    assertTrue(service.canOrder(5, 5));      // 库存刚好够:允许
}

@Test
void rejectsOrderWhenStockIsInsufficient() {
    assertFalse(service.canOrder(4, 5));     // 库存不足:拒绝
}
```

## 学到的

- `mvn test` 跑测试;`clean` 删 target 强制全量重编译
- **Error** = 代码编译不过/没编译好;**Failure** = 代码能跑但断言不满足
- VS Code Java 插件会把带编译错误的 class 编进 target,Maven 增量编译跳过它——
  出现 "Unresolved compilation problem" 且 "Nothing to compile" 时,用 `mvn clean test` 解决

## 变异实验(白盒核心)

把 `stock >= quantity` 故意改成 `stock > quantity`(边界 bug):
- **(5,5) 那条立即失败** —— 只有卡在边界的用例能抓到它
- (4,5) 那条不受影响 —— 单测"库存不足"抓不住这个错误
还原后恢复全绿。

**结论:测试只有能在注入缺陷时变红,才是有效测试;边界用例是白盒测试的核心。**
