# AI-ENRobort

英语口语训练 MVP（Android + FastAPI）。

## 功能概览（MVP）

- **剧本练习**：解析对话 → 选择扮演角色 → session 推进 → 录音 → 发音评分（默认 mock）
- **自由对话**：文本/语音输入 → LLM 回复 → TTS 播放（默认 mock 占位音频）

## 目录结构

```text
AI-ENRobort/
├── backend/   FastAPI 后端（API + services + tests）
└── android/   Kotlin + Jetpack Compose App
```

更多约束与任务拆分见：
- `AGENTS.md`
- `技术手册.md`
- `开发日志.md`

## 快速开始（后端）

进入后端目录安装依赖并启动：

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

健康检查：

```bash
curl http://127.0.0.1:8000/health
```

运行测试：

```bash
cd backend
source .venv/bin/activate
pytest tests/ -q
```

## 快速开始（Android）

- 打开 `android/` 目录（Android Studio）
- 真机联调请修改 `android/app/src/main/java/com/ai/enrobort/network/ApiConfig.kt` 的 `BASE_URL` 为你电脑局域网 IP，例如：
  - `http://192.168.x.x:8000/`
- 确保后端用 `--host 0.0.0.0` 启动，手机与电脑在同一 Wi‑Fi

## 环境变量与安全

- **不要提交** `backend/.env`（已在 `.gitignore` 忽略）
- `.env.example` 只保留变量名与占位符
- 默认 provider（无需外部 Key）：
  - `PRONUNCIATION_PROVIDER=mock`
  - `STT_PROVIDER=mock`
  - `LLM_PROVIDER=mock`（可改为 openai_compatible）
  - `TTS_PROVIDER=mock`

各子模块更详细说明：
- 后端：`backend/README.md`
- Android：`android/README.md`
