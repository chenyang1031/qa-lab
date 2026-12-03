# 在 Windows 原生运行 Java 商城

在 OpenIDEA 中打开 Windows 工作副本里的 `qa-lab\java-shop`，不要打开 WSL 的 `/home/chenyang/qa-lab`。以下命令在 **Windows PowerShell**（提示符 `PS …>`）执行，不需要启动 WSL、Docker、MySQL 或 Redis。

## 运行测试并打包

这个电脑可以复用 IntelliJ 内带的 Windows JDK 17。以下环境变量只影响当前终端，不改变 Windows 全局 Java 设置；其他电脑可以把它换成自己的 Windows JDK 17 路径。

```powershell
$env:JAVA_HOME = 'E:\IntelliJ IDEA 2023.1.2\jbr'
if (-not (Test-Path -LiteralPath "$env:JAVA_HOME\bin\javac.exe" -PathType Leaf)) { throw 'Windows JDK 17 is missing.' }
$env:Path = "$env:JAVA_HOME\bin;$env:Path"
java -version
mvn -version
```

确认两个命令都显示 Java 17 后再运行：

```powershell
Set-Location -LiteralPath "$HOME\qa-lab\java-shop"
$settings = "$HOME\qa-lab-tools\maven-settings.xml"
mvn -gs $settings -s $settings -B -ntp clean verify
```

该配置使用独立的 Windows Maven 缓存，不读取旧的全局或用户 Maven 配置。当前已迁移这批测试所需的缓存，可以先用 `mvn -o -gs $settings -s $settings -B -ntp clean verify` 离线运行；以后新增依赖时去掉 `-o`。

迁移验证：在 Windows 原生 Java 17 和 Maven 下，14 条测试通过，独立启动 JAR 后库存接口返回 HTTP 200 和 `{"allowed":true}`。JaCoCo 配置已保留，但这次 Windows 构建提示没有覆盖率执行数据，未生成 HTML 报告；不能用 `BUILD SUCCESS` 代替覆盖率报告验收。

## 启动并访问库存接口

测试打包成功后，在当前终端运行：

```powershell
java -jar .\target\java-shop-0.0.1-SNAPSHOT.jar
```

看到 `Started ShopApplication` 后保持服务运行。在另一个 Windows PowerShell 中执行：

```powershell
curl.exe -i --max-time 8 'http://127.0.0.1:8011/api/stock/check?stock=5&quantity=5'
```

预期返回 HTTP 200 和 `{"allowed":true}`。如果 `8011` 已被另一个实例使用，不要直接结束陌生进程；可以启动 JAR 时附加 `--server.port=18011`，并用相同端口请求。
