# AI Pro - OpenRouter AI 对话工具

基于 OpenRouter API 的 Python 对话工具，统一访问 Claude、GPT、Gemini 等多种 AI 模型。

## 🚀 快速开始

### 1. 环境准备

```powershell
# 克隆或下载项目
cd ai-pro

# 创建虚拟环境
python -m venv .venv

# 激活虚拟环境并安装依赖
.\.venv\Scripts\python -m pip install --upgrade pip
.\.venv\Scripts\python -m pip install -r requirements.txt
```

### 2. 配置 OpenRouter API 密钥

在项目根目录创建 `.env` 文件：

```ini
# OpenRouter API 密钥 (必需)
OPENROUTER_API_KEY=sk-or-v1-your-openrouter-key

# 默认模型 (可选，默认为 Claude 3.5 Sonnet)
OPENROUTER_MODEL=anthropic/claude-3.5-sonnet

# 对话参数 (可选)
MAX_TOKENS=500
TEMPERATURE=0.7
```

**获取 API 密钥**: 访问 [OpenRouter 控制台](https://openrouter.ai) 注册并获取免费的 API 密钥。

### 3. 验证密钥

```powershell
.\.venv\Scripts\python .\modules\keycheck\test_keys.py
```

### 4. 开始对话

```powershell
# 单次对话
.\.venv\Scripts\python .\apps\chat-cli\chat.py --text "你好，介绍一下你自己"

# 交互模式
.\.venv\Scripts\python .\apps\chat-cli\chat.py
```

## 📁 项目结构

```
ai-pro/
├── .env                    # API 密钥配置文件
├── requirements.txt        # Python 依赖
├── README.md              # 项目说明
├── modules/               # 功能模块
│   └── keycheck/          # 密钥验证模块
│       ├── test_keys.py   # 密钥验证脚本
│       └── README.md      # 模块说明
└── apps/                  # 应用程序
    └── chat-cli/          # 命令行对话工具
        ├── chat.py        # 主程序
        └── README.md      # 应用说明
```

## 🔧 自定义配置

### 切换默认模型

通过环境变量设置：

```ini
# .env 文件中设置
OPENROUTER_MODEL=openai/gpt-4o
```

或在代码中直接指定：

```python
# 调用特定模型
reply = chat_once(messages, model="anthropic/claude-3.5-sonnet")
```

### 推荐模型列表

**免费模型:**
- `meta-llama/llama-3.2-3b-instruct:free` (免费，性能较好)
- `meta-llama/llama-3.2-1b-instruct:free` (免费，速度快)
- `mistralai/mistral-7b-instruct:free` (免费)

**付费模型 (推荐):**
- `anthropic/claude-3.5-sonnet` (最推荐，综合能力强)
- `openai/gpt-4o` (OpenAI 最新模型)
- `openai/gpt-4o-mini` (便宜，性能好)
- `google/gemini-1.5-pro` (多模态支持)

### 自定义对话参数

通过环境变量调整：

```ini
# .env 文件中设置
MAX_TOKENS=1000        # 最大输出长度
TEMPERATURE=0.8        # 创造性 (0-1)
SYSTEM_PROMPT=你是一个专业的编程助手，请用中文回答问题。
```

## 🛠️ 高级用法

### 修改对话参数

```python
completion = client.chat.completions.create(
    model=model_name,
    messages=messages,
    max_tokens=500,        # 增加输出长度
    temperature=0.7,       # 调整创造性 (0-1)
    top_p=0.9,            # 核采样参数
    frequency_penalty=0.1, # 减少重复
)
```

### 自定义系统提示

修改 `run_once()` 和 `run_interactive()` 中的 system prompt：

```python
system_prompt = {
    "role": "system",
    "content": "你是一个专业的 Python 编程助手，请用中文回答问题。"
}
```

### 错误处理和重试

```python
import time
from openai import RateLimitError, APITimeoutError

def chat_once_with_retry(messages, model=None, max_retries=3):
    for attempt in range(max_retries):
        try:
            return chat_once(messages, model)
        except (RateLimitError, APITimeoutError) as e:
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)  # 指数退避
                continue
            raise e
```

## 📚 环境变量参考

| 变量名 | 说明 | 默认值 | 示例 |
|--------|------|--------|------|
| `OPENROUTER_API_KEY` | OpenRouter API 密钥 (必需) | - | `sk-or-v1-xxxx` |
| `OPENROUTER_MODEL` | 默认模型 | `anthropic/claude-3.5-sonnet` | `openai/gpt-4o` |
| `MAX_TOKENS` | 最大输出长度 | `500` | `1000` |
| `TEMPERATURE` | 温度参数 (0-1) | `0.7` | `0.8` |
| `SYSTEM_PROMPT` | 系统提示词 | 默认助手提示 | `你是专业的编程助手` |

## 🤝 获取 API 密钥

- **OpenRouter**: [https://openrouter.ai](https://openrouter.ai) - 统一访问多种 AI 模型

## 📖 更多文档

- [密钥验证模块说明](modules/keycheck/README.md)
- [对话 CLI 说明](apps/chat-cli/README.md)

## 🐛 常见问题

**Q: 提示 "未找到 OpenRouter API 密钥"**
A: 检查 `.env` 文件是否在项目根目录，且包含 `OPENROUTER_API_KEY`。

**Q: OpenRouter 返回 401/403 错误**
A: 检查密钥是否正确，或访问 [OpenRouter 控制台](https://openrouter.ai) 重新获取密钥。

**Q: 想要使用免费模型**
A: 设置 `OPENROUTER_MODEL=meta-llama/llama-3.2-3b-instruct:free`。

**Q: 如何查看支持的模型列表**
A: 访问 [OpenRouter 模型页面](https://openrouter.ai/models) 查看所有可用模型。

**Q: 回复内容被截断**
A: 在 `.env` 中设置 `MAX_TOKENS=1000` 或更大值。
