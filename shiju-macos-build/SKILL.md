---
name: shiju-macos-build
description: "为 ShiJu 生成本机 macOS 架构的 .app。先通过本机发布检查，再构建并验证应用签名。"
---

# ShiJu 本地 macOS 打包

在 macOS 上从 ShiJu 仓库根目录依次执行。

1. 仅检查本机 macOS 架构。每次都显式覆盖 `RELEASE_CHECK_TARGETS`，避免默认检查涉及其他架构和平台。定位并修复检查发现的错误，用同一命令重跑直到通过。

   ```bash
   case "$(uname -m)" in
     arm64) make release-check RELEASE_CHECK_TARGETS=aarch64-apple-darwin ;;
     x86_64) make release-check RELEASE_CHECK_TARGETS=x86_64-apple-darwin ;;
     *) echo "不支持的 macOS 架构" >&2; false ;;
   esac
   ```
2. 通过 Cargo 槽位运行原生打包脚本，只生成本机架构的 `.app`。仅为本次本地打包启用增量编译，保留 release 优化。首次构建会写入缓存，后续复用同一槽位时可加快重编译。

   ```bash
   CARGO_INCREMENTAL=1 MODE=app PROFILE=release SKIP_BUILD=0 TARGET= \
     MACOS_SIGN_MODE=adhoc MACOS_NOTARIZE=0 PACKAGE_APP=0 CREATE_DMG=0 \
     python3 scripts/cargo_slot.py ./scripts/bundle_macos.sh
   ```

3. 打包失败时，定位并修复构建或签名错误，然后重跑打包。如果修复改动了代码或发布配置，先重跑第 1 步的本机架构检查。遇到当前环境无法解决的问题时，报告具体阻塞。
4. 从本次打包日志的 `Done! App bundle is ready at:` 取出实际产物路径，确认应用目录存在且 `codesign --verify --deep --strict` 已通过。向用户提供 `.app` 的绝对路径及检查结果。
