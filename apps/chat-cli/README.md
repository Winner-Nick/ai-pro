# Chat CLI - OpenRouter 对话工具

基于 OpenRouter API 的命令行对话工具，统一访问 Claude、GPT、Gemini 等多种 AI 模型。

## 🚀 快速开始

### 基本用法

```powershell
# 从项目根目录运行

# 单次对话
.\.venv\Scripts\python .\apps\chat-cli\chat.py --text "你的问题"

# 交互模式（输入 exit 退出）
.\.venv\Scripts\python .\apps\chat-cli\chat.py
```

### OpenRouter 优势

OpenRouter 是一站式 AI 模型访问平台：
- **无地域限制**: 全球可用，无需担心封锁问题
- **统一接口**: OpenAI 兼容 API，轻松集成
- **模型丰富**: Claude、GPT、Gemini、Llama 等主流模型
- **透明计费**: 按使用付费，无月费

## ⚙️ 配置选项

### 1. 环境变量配置

在项目根目录的 `.env` 文件中设置：

```ini
# OpenRouter API 密钥 (必需)
OPENROUTER_API_KEY=sk-or-v1-your-key

# 默认模型 (可选)
OPENROUTER_MODEL=anthropic/claude-3.5-sonnet

# 对话参数 (可选)
MAX_TOKENS=500
TEMPERATURE=0.7
```

### 2. 推荐模型列表

**免费模型:**
```ini
# Llama 3.2 (免费)
OPENROUTER_MODEL=meta-llama/llama-3.2-1b-instruct:free
OPENROUTER_MODEL=meta-llama/llama-3.2-3b-instruct:free

# Mistral (免费)
OPENROUTER_MODEL=mistralai/mistral-7b-instruct:free
```

**付费模型 (推荐):**
```ini
# Claude 3.5 Sonnet (最推荐)
OPENROUTER_MODEL=anthropic/claude-3.5-sonnet

# GPT-4o
OPENROUTER_MODEL=openai/gpt-4o

# Gemini 1.5 Pro
OPENROUTER_MODEL=google/gemini-1.5-pro

# GPT-4o Mini (便宜)
OPENROUTER_MODEL=openai/gpt-4o-mini
```

## 🔧 高级自定义

### 1. 自定义系统提示

通过环境变量设置：

```ini
# 在 .env 文件中设置自定义系统提示
SYSTEM_PROMPT=你是一个专业的编程助手，请用中文回答问题并提供详细的代码示例。
```

### 2. 调整生成参数

通过环境变量设置：

```ini
# 在 .env 文件中调整参数
MAX_TOKENS=1000        # 最大输出长度
TEMPERATURE=0.8        # 创造性 (0-1)
```

或直接修改代码：

```python
completion = client.chat.completions.create(
    model=model_name,
    messages=messages,
    max_tokens=1000,       # 更长的回复
    temperature=0.8,       # 更有创造性
    top_p=0.9,            # 核采样参数
    frequency_penalty=0.1, # 减少重复
)
```

### 3. 使用不同模型

通过参数直接指定模型：

```python
# 在代码中调用特定模型
reply = chat_once(messages, model="openai/gpt-4o")
```

## 📝 命令行参数

| 参数 | 说明 | 示例 |
|------|------|------|
| `--text` | 单次对话模式 | `--text "你好"` |
| 无参数 | 交互模式 | 连续对话直到输入 `exit` |

## 🐛 故障排除

**问题: "未找到 OpenRouter API 密钥"**
- 解决: 检查项目根目录是否有 `.env` 文件且包含 `OPENROUTER_API_KEY`

**问题: OpenRouter 返回 401/403 错误**
- 解决: 检查密钥是否正确，或访问 [OpenRouter 控制台](https://openrouter.ai) 重新获取

**问题: 某个模型不可用**
- 解决: 检查模型名称是否正确，或在 OpenRouter 查看可用模型列表

**问题: 回复被截断**
- 解决: 在 `.env` 中设置 `MAX_TOKENS=1000` 或更大值

**问题: 想要使用免费模型**
- 解决: 设置 `OPENROUTER_MODEL=meta-llama/llama-3.2-3b-instruct:free`

## 🔗 相关链接

- [OpenRouter 控制台](https://openrouter.ai) - 获取 API 密钥
- [OpenRouter 模型列表](https://openrouter.ai/models) - 查看可用模型
- [OpenRouter 文档](https://openrouter.ai/docs) - API 使用指南
- [项目主 README](../../README.md) - 完整项目说明
