---
name: shiju-dev-cargo
description: 在本机 macOS ARM 用 `cargo dev-cargo-gateway` 和 `cargo dev-cargo-desktop` 启动或重启 ShiJu 开发网关与桌面端，并修复启动时遇到的编译错误。
---

从当前 ShiJu 仓库根目录执行。Relax JIT 开发命令由 `shiju-dev` 处理。

## 启动与重启

重启时按可执行文件路径识别当前检出目录的开发进程。网关默认监听 `127.0.0.1:42617`，开发桌面使用 `/tmp/shiju-relax-desktop-<uid>/instance.lock`。使用 `SIGTERM` 停止已确认的旧进程，等它退出并释放端口或锁。

按请求启动对应目标。两端都需要时，在独立会话中并行发起，各自编译并启动。网关固定使用 `target/dev-cargo-gateway`，桌面固定使用 `target/dev-cargo-desktop`，各自复用自己的构建缓存。

```sh
cargo dev-cargo-gateway
cargo dev-cargo-desktop
```

每条命令使用独立的后台会话并记录 PID 和本地日志，让进程在当前任务结束后继续运行。启动时若编译失败，从第一条实际错误定位源码，修复后重跑同一命令。额外验证按用户要求执行。
