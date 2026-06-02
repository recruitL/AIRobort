# Android

Kotlin + Jetpack Compose 客户端。

## 环境要求

- Android Studio Ladybug 或更新版本
- JDK 17
- Android SDK 35

## 打开项目

1. Android Studio → **Open** → 选择本目录 `android/`
2. 等待 Gradle Sync 完成
3. 连接真机或启动模拟器，点击 **Run**

## 构建（命令行）

首次需由 Android Studio 完成 Gradle Sync，或在本目录执行：

```bash
./gradlew assembleDebug
```

若缺少 `gradlew`，在 Android Studio 中打开项目后会自动生成。

## 当前功能（A1 + A2）

- Material 3 + Navigation Compose
- Retrofit + OkHttp 网络层（`network/ApiConfig.kt` 配置 Base URL）
- Kotlin data class 与后端 JSON schema 对齐
- Settings 页可测试 `/scripts/parse` 连通性

## 配置后端地址

修改 `app/src/main/java/com/ai/enrobort/network/ApiConfig.kt`：

| 场景 | BASE_URL |
| --- | --- |
| 模拟器 | `http://10.0.2.2:8000/` |
| 真机 | `http://<电脑局域网IP>:8000/` |

真机与电脑须在同一 Wi‑Fi。Mac 查看 IP：`ipconfig getifaddr en0`

修改后重新 Run App，在 **Settings → Test Backend** 验证。
