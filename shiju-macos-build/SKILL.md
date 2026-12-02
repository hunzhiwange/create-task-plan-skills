---
name: shiju-macos-build
description: "为 ShiJu 生成本地 macOS 安装包。先检查本机 macOS 架构并修复错误，再构建和验证本机 DMG。"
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
2. 通过 Cargo 槽位运行原生打包脚本，生成本机架构的 DMG。脚本默认只生成 `.app`，安装包需要开启 `CREATE_DMG=1`。

   ```bash
   MODE=app PROFILE=release SKIP_BUILD=0 TARGET= OUT_DIR=dist/macos \
     MACOS_SIGN_MODE=adhoc MACOS_NOTARIZE=0 PACKAGE_APP=0 CREATE_DMG=1 \
     python3 scripts/cargo_slot.py ./scripts/bundle_macos.sh
   ```

3. 打包失败时，定位并修复构建、签名或镜像生成错误，然后重跑打包。如果修复改动了代码或发布配置，先重跑第 1 步的本机架构检查。遇到当前环境无法解决的问题时，报告具体阻塞。
4. 从本次打包日志的 `DMG package:` 取出实际产物路径，确认文件存在且非空，再运行 `hdiutil verify` 验证镜像。向用户提供 DMG 的绝对路径及检查结果。
