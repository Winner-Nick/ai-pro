# API Key 验证模块

快速验证多个 AI 服务商的 API 密钥有效性，通过调用各服务的 `/models` 接口进行零成本探测。

## 🎯 支持的服务商

| 服务商 | 验证方式 | 成功标准 | 备注 |
|--------|----------|----------|------|
| **SiliconFlow** | `/v1/models` | 200 + 模型列表 | 免费额度充足 |
| **OpenRouter** | `/v1/models` | 200 + 模型列表 | 统一访问多模型 |
| **Anthropic** | `/v1/models` | 200 + 模型列表 | 官方 Claude API |
| **ARK** | `/v3/openai/models` | 200 + 模型列表 | 字节跳动云服务 |

## 🚀 使用方法

### 基本验证

```powershell
# 从项目根目录运行
.\.venv\Scripts\python .\modules\keycheck\test_keys.py
```

### 输出示例

```
Checking API keys via /models endpoints...

- OpenRouter: OK status=200
- Anthropic: FAIL status=403
- ARK: FAIL status=404
- SiliconFlow: OK status=200

Raw results (truncated where necessary):
{
  "OpenRouter": {
    "status": 200,
    "ok": true,
    "data": {
      "data": [
        {
          "id": "anthropic/claude-3.5-sonnet",
          "name": "Claude 3.5 Sonnet",
          ...
        }
      ]
    }
  },
  ...
}
```

## ⚙️ 配置密钥

在项目根目录创建或编辑 `.env` 文件：

```ini
# SiliconFlow (推荐)
SILICONFLOW_API_KEY=sk-your-siliconflow-key

# OpenRouter
OPENROUTER_API_KEY=sk-or-v1-your-openrouter-key

# Anthropic (官方 Claude)
ANTHROPIC_API_KEY=sk-ant-api03-your-anthropic-key

# ARK (字节跳动)
ARK_API_KEY=your-ark-key
ARK_PROJECT_ID=your-project-id  # ARK 可能需要项目ID
```

## 🔧 自定义验证

### 添加新服务商

在 `test_keys.py` 中添加新的检查函数：

```python
def check_new_provider(api_key: str) -> Tuple[bool, Dict]:
    url = "https://api.newprovider.com/v1/models"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Accept": "application/json",
    }
    return fetch(url, headers)

# 在 main() 函数中添加
providers.append(("NewProvider", get_env("NEW_PROVIDER_API_KEY"), check_new_provider))
```

### 修改请求参数

```python
def fetch(url: str, headers: Dict[str, str]) -> Tuple[bool, Dict]:
    try:
        with httpx.Client(timeout=30) as client:  # 增加超时时间
            resp = client.get(url, headers=headers)
            # ... 其他逻辑
```

### 自定义验证端点

某些服务商可能需要特殊的验证逻辑：

```python
def check_ark(api_key: str) -> Tuple[bool, Dict]:
    # ARK 支持多个端点，尝试不同的 URL
    candidates = [
        "https://ark.cn-beijing.volces.com/api/v3/openai/models",
        "https://ark.cn-beijing.volces.com/api/v3/models",
        f"https://ark.cn-beijing.volces.com/api/v3/{project_id}/models",  # 使用项目ID
    ]
    
    for url in candidates:
        ok, info = fetch(url, headers)
        if ok:
            return ok, info
    
    return False, {"error": "All ARK endpoints failed"}
```

## 🛠️ 高级功能

### 批量密钥验证

```python
# 验证多组密钥
keys_to_test = [
    {"SILICONFLOW_API_KEY": "sk-test1"},
    {"SILICONFLOW_API_KEY": "sk-test2"},
]

for key_set in keys_to_test:
    # 临时设置环境变量
    for k, v in key_set.items():
        os.environ[k] = v
    
    # 运行验证
    main()
```

### 保存验证结果

```python
import json
from datetime import datetime

def save_results(results: Dict[str, Dict]) -> None:
    timestamp = datetime.now().isoformat()
    output = {
        "timestamp": timestamp,
        "results": results
    }
    
    with open("key_validation_results.json", "w") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)
```

## 🐛 常见问题

### 验证失败的原因

**403 Forbidden:**
- 密钥格式错误或已过期
- 服务商限制了 `/models` 接口访问
- 需要特殊请求头或参数

**404 Not Found:**
- API 端点 URL 错误
- 服务商更改了接口路径
- 需要项目 ID 或其他路径参数

**401 Unauthorized:**
- 密钥完全无效
- 请求头格式错误
- 服务商认证方式变更

### ARK 服务特殊配置

ARK 服务可能需要额外配置：

```ini
# .env 文件
ARK_API_KEY=your-ark-key
ARK_PROJECT_ID=your-project-id
ARK_ENDPOINT=https://your-custom-endpoint.volces.com
```

修改验证逻辑：

```python
def check_ark(api_key: str) -> Tuple[bool, Dict]:
    project_id = get_env("ARK_PROJECT_ID")
    endpoint = get_env("ARK_ENDPOINT") or "https://ark.cn-beijing.volces.com"
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Accept": "application/json",
    }
    
    if project_id:
        headers["X-ARK-Project-Id"] = project_id
    
    url = f"{endpoint}/api/v3/openai/models"
    return fetch(url, headers)
```

## 🔗 获取 API 密钥

- **SiliconFlow**: [siliconflow.cn](https://siliconflow.cn) - 注册送免费额度
- **OpenRouter**: [openrouter.ai](https://openrouter.ai) - 统一多模型访问
- **Anthropic**: [console.anthropic.com](https://console.anthropic.com) - Claude 官方
- **ARK**: [console.volcengine.com](https://console.volcengine.com) - 字节跳动云

## 📚 相关文档

- [项目主 README](../../README.md) - 完整项目说明
- [对话 CLI 文档](../../apps/chat-cli/README.md) - 使用验证通过的密钥进行对话

运行后将打印每个服务的 `OK/FAIL` 以及原始响应片段，便于快速排查。
