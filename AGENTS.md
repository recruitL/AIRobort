# AI Agent 协作规则

本文件用于约束 Codex、Cursor 或其他 AI 编程助手在本项目中的开发行为。开始任何开发任务前，应先阅读：

1. `AGENTS.md`
2. `技术手册.md`
3. `开发日志.md`，如果该文件已经存在

## 项目目标

本项目是一个英语口语训练 MVP。

第一版只做两个核心模式：

1. 剧本练习模式：
   - 用户粘贴教材对话。
   - 后端解析角色和台词。
   - 用户选择自己扮演的角色。
   - AI 严格播放或展示其他角色的原始台词。
   - 用户朗读自己的台词。
   - 后端根据参考文本进行发音评分。
   - App 展示 pronunciation、accuracy、fluency、completeness 和词级反馈。
2. 自由对话模式：
   - 用户自由说英语。
   - 后端转写语音。
   - LLM 用英文回复。
   - LLM 返回纠错、自然表达和中文解释。

第一版不做 OCR、PDF 导入、实时语音通话、复杂用户系统、会员支付、课程体系、排行榜、社交功能、本地大模型和多语言界面。

## 技术路线

后端：

- Python + FastAPI
- Pydantic / pydantic-settings
- MVP 阶段优先使用内存状态或 SQLite
- Azure Speech Pronunciation Assessment 用于发音评分
- LLM、STT、TTS 必须通过 service 层封装

Android：

- Kotlin
- Jetpack Compose
- Material 3
- Navigation Compose
- Retrofit + OkHttp
- MediaRecorder 录音
- ExoPlayer 播放音频
- `compileSdk` 和 `targetSdk` 使用 35 或更高

安全要求：

- API Key 只能存在后端 `.env`。
- Android 代码中不得写入任何供应商 API Key。
- `.env` 不得提交到 Git。
- `.env.example` 只保留变量名和空值示例。

## 开发原则

1. 先做可运行闭环，再做体验优化。
2. 每次只实现一个明确任务，不要一次性生成完整 App。
3. 优先后端最小闭环：
   - `/health`
   - `/scripts/parse`
   - `/scripts/session/start`
   - `/scripts/session/{session_id}/advance`
4. 后端核心逻辑必须有基础测试，尤其是：
   - 剧本解析
   - session 状态推进
   - 错误输入处理
5. 不要改动与当前任务无关的文件。
6. 不要做大范围重构，除非当前任务无法干净完成。
7. 接口字段要尽量稳定，Android 和后端必须保持 schema 对齐。
8. 供应商 SDK 代码要集中在 service 层，不要散落在 router 或 UI 里。

## 开发日志要求

开发过程中必须维护 `开发日志.md`。

每完成一个任务，都要追加一条记录。日志用于记录 AI 协作过程和上下文，不替代 Git commit。

每条日志至少包含：

```md
## YYYY-MM-DD

### Task ID 或任务名称

状态：完成 / 部分完成 / 阻塞

修改文件：
- path/to/file

完成内容：
- 做了什么

验证：
- 运行了哪些测试
- 做了哪些手动检查
- 如果没有验证，必须说明原因

注意事项：
- 已知问题
- 后续任务
- 设计取舍
```

日志规则：

1. 不要把完整代码或大段 diff 复制进日志。
2. 不要把密钥、token、账号信息写入日志。
3. 如果任务失败或只完成一部分，也必须记录原因。
4. 如果修改了接口字段，必须在日志中说明影响范围。
5. GitHub commit message 负责正式版本历史，`开发日志.md` 负责开发上下文和 AI 交接。

## Git 使用规则

1. Git 是正式版本历史，`开发日志.md` 不是 Git 的替代品。
2. 完成一个可验证的小任务后再提交 commit。
3. commit message 应清晰描述结果，例如：
   - `feat: add script parser endpoint`
   - `test: cover script session advancing`
   - `chore: add backend config skeleton`
4. 不要把未验证的大量生成代码一次性提交。
5. 不要提交：
   - `.env`
   - 本地缓存
   - 构建产物
   - 临时音频文件
   - IDE 私有配置
6. 如果工作区已有用户改动，不得擅自回滚。

## 推荐文件体系

MVP 初期推荐使用 monorepo：

```text
AI-ENRobort/
├── AGENTS.md
├── 技术手册.md
├── 开发日志.md
├── README.md
├── .gitignore
│
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── schemas.py
│   │   ├── models.py
│   │   ├── routers/
│   │   │   ├── __init__.py
│   │   │   ├── scripts.py
│   │   │   ├── pronunciation.py
│   │   │   ├── free_talk.py
│   │   │   └── tts.py
│   │   └── services/
│   │       ├── __init__.py
│   │       ├── script_parser.py
│   │       ├── pronunciation.py
│   │       ├── stt.py
│   │       ├── llm.py
│   │       └── tts.py
│   ├── tests/
│   │   ├── test_script_parser.py
│   │   └── test_script_session.py
│   ├── static/
│   │   └── audio/
│   ├── requirements.txt
│   ├── .env.example
│   └── README.md
│
└── android/
    ├── app/
    │   ├── build.gradle.kts
    │   └── src/main/java/...
    │       ├── ui/
    │       ├── audio/
    │       ├── network/
    │       ├── data/
    │       └── model/
    ├── settings.gradle.kts
    └── README.md
```

说明：

1. `AGENTS.md` 放 AI 协作规则。
2. `技术手册.md` 放产品目标、架构、接口和任务拆分。
3. `开发日志.md` 放每次 AI 任务完成后的简要记录。
4. `README.md` 放人类快速启动说明，后期再写。
5. `backend/README.md` 放后端启动、测试和环境变量说明。
6. `android/README.md` 放 Android 构建、运行和本地后端地址配置说明。
7. `backend/static/audio/` 用于 TTS 临时产物，后续应在 `.gitignore` 中忽略生成的音频文件。

## 后端 API 约定

第一版 API：

| 功能 | 方法 | 路径 |
| --- | --- | --- |
| 健康检查 | GET | `/health` |
| 解析剧本 | POST | `/scripts/parse` |
| 开始剧本练习 | POST | `/scripts/session/start` |
| 推进下一句 | POST | `/scripts/session/{session_id}/advance` |
| 发音评分 | POST | `/pronunciation/score` |
| 自由对话 | POST | `/free-talk/turn` |
| 语音合成 | POST | `/tts/speak` |

接口设计规则：

1. JSON 字段使用 snake_case。
2. 音频上传接口使用 `multipart/form-data`。
3. 错误返回要清晰，不要直接暴露供应商 SDK 的原始异常。
4. Android 依赖的 response schema 变更时，必须同步更新 Android model。

## 推荐任务顺序

第一阶段只做后端：

1. B1 FastAPI 骨架和 `/health`
2. B2 剧本解析 `/scripts/parse`
3. B3 剧本 session 状态机
4. 后端测试和 curl 验证

第二阶段再做 Android：

1. A1 Android Compose 骨架
2. A2 Retrofit 网络层
3. A4 剧本输入页
4. A3 录音模块
5. A5 剧本练习页

第三阶段补齐语音和自由对话：

1. B4 Azure 发音评分
2. B5 自由对话接口
3. B6 TTS 接口
4. A6 音频播放
5. A7 自由对话页面

## AI 执行任务时的输出要求

每次任务完成后，AI 应说明：

1. 修改了哪些文件。
2. 实现了什么。
3. 运行了什么测试或检查。
4. 是否更新了 `开发日志.md`。
5. 是否存在未完成事项或风险。

如果无法完成任务，AI 应说明：

1. 阻塞原因。
2. 已经完成的部分。
3. 需要用户提供什么信息或环境。
4. 是否已经记录到 `开发日志.md`。

