# Backend

Python + FastAPI 后端，用于英语口语训练 MVP。

## 环境要求

- Python 3.11+

## 安装

在项目根目录进入 `backend/`（路径按你的机器调整）：

```bash
cd ~/Desktop/research/code/AI-ENRobort/backend
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

若已激活 conda `(base)`，建议用 `python -m pip` / `python -m pytest`，避免调用到 conda 里的旧包。

## 配置

复制环境变量模板并按需填写（B1 阶段可不填供应商 Key）：

```bash
cp .env.example .env
```

## 启动

在 `backend/` 目录下执行：

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

健康检查：

```bash
curl http://127.0.0.1:8000/health
```

解析剧本：

```bash
curl -X POST http://127.0.0.1:8000/scripts/parse \
  -H "Content-Type: application/json" \
  -d '{"raw_text": "A: Good morning.\nB: Hello."}'
```

开始练习 session（`user_role` 选 `B` 时，第一句由 AI 说）：

```bash
curl -X POST http://127.0.0.1:8000/scripts/session/start \
  -H "Content-Type: application/json" \
  -d '{
    "script": {
      "roles": ["A", "B"],
      "turns": [
        {"index": 0, "role": "A", "line": "Good morning."},
        {"index": 1, "role": "B", "line": "Hello."}
      ]
    },
    "user_role": "B"
  }'
```

推进到下一句（将上一步返回的 `session_id` 代入）：

```bash
curl -X POST http://127.0.0.1:8000/scripts/session/<session_id>/advance
```

## 发音评分（B4）

默认 `PRONUNCIATION_PROVIDER=mock`，无需 Azure 或 ffmpeg。

```bash
curl -X POST http://127.0.0.1:8000/pronunciation/score \
  -F "audio=@sample.m4a" \
  -F "reference_text=I'd like to make a reservation."
```

使用 Azure 时，在 `.env` 设置：

```text
PRONUNCIATION_PROVIDER=azure
AZURE_SPEECH_KEY=your_key
AZURE_SPEECH_REGION=your_region
```

并安装 `ffmpeg`（用于 `.m4a` 转 `.wav`）。

## 自由对话文本（B5-stage1）

默认 `LLM_PROVIDER=mock`，无需外部 API Key。

```bash
curl -X POST http://127.0.0.1:8000/free-talk/text \
  -H "Content-Type: application/json" \
  -d '{"text": "I want practice English.", "scenario": "daily_conversation"}'
```

使用 OpenAI 兼容 API 时，在 `.env` 设置：

```text
LLM_PROVIDER=openai_compatible
LLM_BASE_URL=https://api.deepseek.com
LLM_API_KEY=your_key
LLM_MODEL=deepseek-chat
```

`LLM_BASE_URL` 可带或不带 `/v1` 后缀，例如 `https://api.openai.com/v1` 或 `https://api.deepseek.com`。

## 自由对话语音（B5-stage3 / A7-stage2）

默认 `STT_PROVIDER=mock`，无需真实 Whisper。

```bash
curl -X POST http://127.0.0.1:8000/free-talk/turn \
  -F "audio=@sample.m4a" \
  -F "scenario=daily_conversation"
```

使用 OpenAI Whisper 兼容 STT 时：

```text
STT_PROVIDER=openai_compatible
STT_BASE_URL=https://api.openai.com/v1
STT_API_KEY=your_key
STT_MODEL=whisper-1
```

说明：

- 优先直接上传 Android 录制的 `.m4a`（`audio/mp4`）
- 若供应商不支持 m4a，后续可再加 ffmpeg 转换（代码中已留 TODO）
- 未设置 `STT_*` 时会回退使用 `LLM_BASE_URL` / `LLM_API_KEY`

## 语音合成 TTS（B6）

默认 `TTS_PROVIDER=mock`，将内置占位 mp3 复制到 `static/audio/` 并返回 URL。

```bash
curl -X POST http://127.0.0.1:8000/tts/speak \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello, how are you?", "voice": "default"}'
```

响应示例：

```json
{"audio_url": "/static/audio/tts_1717056000123_a1b2c3d4.mp3"}
```

Provider 选项：

| Provider | 说明 |
| --- | --- |
| `mock` | 默认，返回占位 mp3 |
| `openai_compatible` | 占位结构，尚未实现真实调用 |
| `custom_http` | 占位结构，返回 501 |

环境变量：

```text
TTS_PROVIDER=mock
TTS_API_KEY=
TTS_BASE_URL=
TTS_MODEL=
TTS_VOICE=
```

播放生成的文件（将 URL 拼到后端根地址）：

```bash
curl -I http://127.0.0.1:8000/static/audio/<filename>.mp3
```

## 测试

在 `backend/` 目录、且已 `source .venv/bin/activate` 后：

```bash
pytest tests/ -v
```

或直接指定 venv 里的 Python（推荐，避免 conda 干扰）：

```bash
.venv/bin/python -m pytest tests/ -v
```

若报 `No module named 'app'`，请确认在 `backend/` 目录执行；项目已配置 `pytest.ini` 将当前目录加入 Python 路径。
