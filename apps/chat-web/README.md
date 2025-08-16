# Chat Web - OpenRouter 对话工具 Web 版

基于 Flask 的现代化 Web 对话界面，支持通过 OpenRouter API 访问 Claude、GPT、Gemini 等多种 AI 模型。

## ✨ 特性

- 🌐 **现代化 Web 界面**: 响应式设计，支持桌面和移动设备
- 🤖 **多模型支持**: 通过 OpenRouter 访问 Claude、GPT、Gemini 等主流 AI 模型
- 💬 **实时对话**: 流畅的聊天体验，支持对话历史和流式响应
- ⚙️ **灵活配置**: 可视化配置界面，支持模型切换和参数调整
- 🎨 **美观界面**: 现代化 UI 设计，支持深色主题
- 📱 **移动优化**: 完美适配手机和平板设备
- 🚀 **优化加速**: 使用中国大陆 CDN，加载速度更快

## 🚀 快速开始

### 1. 环境准备

确保已安装 Python 3.8+ 和相关依赖：

```bash
# 从项目根目录安装依赖
pip install -r requirements.txt
```

### 2. 配置 API 密钥

在项目根目录创建 `.env` 文件（可以复制 `env.example`）：

```ini
# OpenRouter API 密钥 (必需)
OPENROUTER_API_KEY=sk-or-v1-your-openrouter-key-here

# 默认模型 (可选)
OPENROUTER_MODEL=anthropic/claude-3.5-sonnet

# 对话参数 (可选)
MAX_TOKENS=500
TEMPERATURE=0.7

# Flask 配置 (生产环境建议设置)
FLASK_SECRET_KEY=your-secret-key-here
```

获取 API 密钥：[https://openrouter.ai](https://openrouter.ai)

### 3. 启动应用

```bash
# 方式一：从项目根目录启动
python apps/chat-web/app.py

# 方式二：使用启动脚本 (Windows)
cd apps/chat-web
start.bat

# 方式三：从 chat-web 目录启动
cd apps/chat-web
python app.py
```

### 4. 访问应用

打开浏览器访问：**http://localhost:5000**

## 📖 使用说明

### 基本功能

1. **发送消息**: 在输入框中输入问题，点击发送按钮或按回车键
2. **查看历史**: 所有对话记录会保存在当前会话中
3. **清空对话**: 点击头部的"清空对话"按钮
4. **配置设置**: 点击"配置"按钮查看和调整设置
5. **流式回复**: AI 回复支持实时流式显示，体验更流畅

### 快捷键

- `Enter`: 发送消息
- `Shift + Enter`: 换行
- `Esc`: 关闭配置窗口

### 配置选项

点击头部的"配置"按钮可以查看：

- **API 状态**: 检查 OpenRouter API 密钥是否配置正确
- **模型选择**: 查看可用的 AI 模型（配置需在 .env 文件中修改）
- **对话参数**: 查看当前的最大输出长度和创造性参数

## 🌐 CDN 优化说明

为了提升中国大陆用户的访问速度，本项目使用了以下优化措施：

### 使用的 CDN 服务

1. **Google Fonts → 中科大镜像**: `https://fonts.lug.ustc.edu.cn`
   - 替代 Google Fonts，提供 Inter 字体
   - 中科大镜像在国内访问速度快且稳定

2. **Font Awesome → BootCDN**: `https://cdn.bootcdn.net`
   - 替代 Cloudflare CDN，提供图标字体
   - BootCDN 是国内知名的免费公共 CDN

### CDN 备选方案

如果当前 CDN 出现问题，可以考虑以下备选方案：

**Google Fonts 替代**:
```html
<!-- 360 镜像 -->
<link href="https://fonts.googleapis.cnpmjs.org/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">

<!-- 字节跳动 CDN -->
<link href="https://lf3-cdn-tos.bytecdntp.com/cdn/expire-1-M/google-fonts/latest/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
```

**Font Awesome 替代**:
```html
<!-- jsDelivr 镜像 -->
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@fortawesome/fontawesome-free@6.0.0/css/all.min.css">

<!-- 七牛云 CDN -->
<link rel="stylesheet" href="https://cdn.staticfile.org/font-awesome/6.0.0/css/all.min.css">
```

## 🔧 高级配置

### 1. 自定义模型

在 `.env` 文件中设置不同的模型：

```ini
# Claude 3.5 Sonnet (推荐，性能最佳)
OPENROUTER_MODEL=anthropic/claude-3.5-sonnet

# GPT-4o (OpenAI 最新模型)
OPENROUTER_MODEL=openai/gpt-4o

# GPT-4o Mini (性价比高)
OPENROUTER_MODEL=openai/gpt-4o-mini

# Gemini Pro (Google 模型)
OPENROUTER_MODEL=google/gemini-pro

# 免费模型 (测试用)
OPENROUTER_MODEL=meta-llama/llama-3.2-3b-instruct:free
```

### 2. 调整对话参数

```ini
# 最大输出长度 (50-2000)
MAX_TOKENS=1000

# 创造性参数 (0.0-1.0，越高越有创造性)
TEMPERATURE=0.8

# 自定义系统提示
SYSTEM_PROMPT=你是一个专业的编程助手，请用中文回答问题并提供详细的代码示例。
```

### 3. 服务器配置

编辑 `app.py` 文件底部的服务器配置：

```python
app.run(
    host='0.0.0.0',  # 监听所有 IP (外网访问)
    port=5000,       # 端口号
    debug=False,     # 生产环境建议关闭调试模式
    threaded=True    # 支持多线程
)
```

### 4. 安全配置

生产环境建议配置：

```ini
# 设置强密钥 (必需)
FLASK_SECRET_KEY=your-very-secure-secret-key-here

# 关闭调试模式
FLASK_DEBUG=False

# 设置环境变量
FLASK_ENV=production
```

## 🌐 部署到公网

### 1. 使用 Gunicorn (推荐)

```bash
# 安装 Gunicorn
pip install gunicorn

# 启动服务 (4个工作进程)
gunicorn -w 4 -b 0.0.0.0:5000 --timeout 120 apps.chat-web.app:app

# 后台运行
nohup gunicorn -w 4 -b 0.0.0.0:5000 --timeout 120 apps.chat-web.app:app > gunicorn.log 2>&1 &
```

### 2. 使用 Nginx 反向代理

创建 Nginx 配置文件：

```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    # 静态文件缓存
    location /static/ {
        alias /path/to/apps/chat-web/static/;
        expires 7d;
        add_header Cache-Control "public, immutable";
    }
    
    # 代理到 Flask 应用
    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # 流式响应支持
        proxy_buffering off;
        proxy_cache off;
    }
}
```

### 3. Docker 部署

创建 `Dockerfile`：

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# 安装依赖
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制应用代码
COPY . .

# 暴露端口
EXPOSE 5000

# 启动应用
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "--timeout", "120", "apps.chat-web.app:app"]
```

构建和运行：

```bash
# 构建镜像
docker build -t ai-pro-chat-web .

# 运行容器
docker run -d -p 5000:5000 --env-file .env ai-pro-chat-web
```

### 4. 使用 PM2 管理进程

```bash
# 安装 PM2
npm install -g pm2

# 创建 ecosystem.config.js
cat > ecosystem.config.js << EOF
module.exports = {
  apps: [{
    name: 'ai-pro-chat-web',
    script: 'gunicorn',
    args: '-w 4 -b 0.0.0.0:5000 --timeout 120 apps.chat-web.app:app',
    cwd: '/path/to/your/project',
    instances: 1,
    autorestart: true,
    watch: false,
    max_memory_restart: '1G',
    env: {
      NODE_ENV: 'production'
    }
  }]
}
EOF

# 启动应用
pm2 start ecosystem.config.js

# 设置开机自启
pm2 startup
pm2 save
```

## 📁 项目结构

```
apps/chat-web/
├── app.py              # Flask 主应用
├── start.bat           # Windows 启动脚本
├── templates/
│   └── index.html      # 主页模板 (已优化 CDN)
├── static/
│   ├── css/
│   │   └── style.css   # 样式文件 (现代化设计)
│   └── js/
│       └── app.js      # 前端逻辑 (支持流式响应)
└── README.md           # 本文档
```

## 🔧 API 端点

### 聊天 API

```http
POST /api/chat
Content-Type: application/json

{
    "message": "你好",
    "history": [
        {"role": "user", "content": "之前的消息"},
        {"role": "assistant", "content": "AI的回复"}
    ]
}
```

### 流式聊天 API

```http
POST /api/chat/stream
Content-Type: application/json

{
    "message": "你好",
    "history": [...]
}
```

响应格式 (Server-Sent Events):
```
data: {"type": "start", "content": ""}
data: {"type": "content", "content": "你"}
data: {"type": "content", "content": "好"}
data: {"type": "end", "content": ""}
```

### 配置 API

```http
GET /api/config        # 获取当前配置
GET /api/models        # 获取可用模型列表
```

## 🐛 故障排除

### 常见问题

**问题: 页面无法加载**
- 检查 Flask 服务是否正常启动
- 确认端口 5000 未被占用：`netstat -an | grep 5000`
- 检查防火墙设置

**问题: "未配置 OpenRouter API 密钥"**
- 检查项目根目录是否有 `.env` 文件
- 确认 `OPENROUTER_API_KEY` 是否正确设置
- 验证 API 密钥格式：应以 `sk-or-v1-` 开头

**问题: AI 回复错误或超时**
- 检查 API 密钥是否有效：访问 [OpenRouter 控制台](https://openrouter.ai)
- 检查网络连接是否正常
- 尝试切换到免费模型测试：`meta-llama/llama-3.2-3b-instruct:free`
- 检查 API 配额是否用完

**问题: 样式显示异常**
- 检查 CDN 是否可访问
- 清除浏览器缓存后重试：`Ctrl+F5`
- 检查控制台是否有 CSS 加载错误
- 尝试切换 CDN 备选方案

**问题: 字体加载失败**
- 检查 fonts.lug.ustc.edu.cn 是否可访问
- 尝试切换到备选字体 CDN
- 检查网络是否屏蔽了字体请求

**问题: 流式响应不工作**
- 检查代理服务器配置（Nginx 需要关闭缓冲）
- 确认浏览器支持 EventSource
- 检查网络是否稳定

### 性能优化

**加载速度优化**:
1. 使用国内 CDN（已配置）
2. 启用 Gzip 压缩
3. 配置静态文件缓存
4. 使用 HTTP/2

**服务器性能**:
1. 调整 Gunicorn 工作进程数
2. 配置适当的超时时间
3. 使用负载均衡
4. 监控内存使用

### 调试模式

启用调试模式查看详细错误信息：

```python
# 在 app.py 中设置
app.run(debug=True)
```

查看详细日志：

```bash
# Gunicorn 日志
gunicorn --log-level debug -w 4 -b 0.0.0.0:5000 apps.chat-web.app:app

# Python 调试
export FLASK_DEBUG=1
python apps/chat-web/app.py
```

## 📊 监控和维护

### 健康检查

创建健康检查端点：

```python
@app.route('/health')
def health_check():
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'api_key_configured': bool(os.getenv("OPENROUTER_API_KEY"))
    })
```

### 日志记录

配置详细日志：

```python
import logging

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)
```

### 性能监控

使用工具监控应用性能：

```bash
# 使用 htop 监控系统资源
htop

# 使用 iotop 监控磁盘 I/O
iotop

# 监控网络连接
netstat -an | grep :5000
```

## 🔗 相关链接

- **OpenRouter 平台**
  - [OpenRouter 控制台](https://openrouter.ai) - 获取 API 密钥
  - [OpenRouter 模型列表](https://openrouter.ai/models) - 查看可用模型
  - [OpenRouter 文档](https://openrouter.ai/docs) - API 使用指南

- **CDN 服务**
  - [中科大源](https://mirrors.ustc.edu.cn/) - Google Fonts 镜像
  - [BootCDN](https://www.bootcdn.cn/) - 公共 CDN 服务
  - [jsDelivr](https://www.jsdelivr.com/) - 免费 CDN

- **技术文档**
  - [Flask 文档](https://flask.palletsprojects.com/) - Flask 框架文档
  - [Gunicorn 文档](https://gunicorn.org/) - WSGI 服务器
  - [Nginx 文档](https://nginx.org/en/docs/) - 反向代理配置

- **项目文档**
  - [项目主 README](../../README.md) - 完整项目说明
  - [CLI 版本](../chat-cli/README.md) - 命令行版本

## 📄 许可证

本项目基于 CLI 版本扩展，继承相同的开源许可证。

## 🤝 贡献

欢迎提交 Issue 和 Pull Request 来改进本项目！

### 贡献指南

1. Fork 本项目
2. 创建特性分支：`git checkout -b feature/amazing-feature`
3. 提交更改：`git commit -m 'Add amazing feature'`
4. 推送到分支：`git push origin feature/amazing-feature`
5. 提交 Pull Request

### 开发环境

```bash
# 克隆项目
git clone <repository-url>
cd ai-pro/apps/chat-web

# 安装开发依赖
pip install -r requirements.txt

# 启动开发服务器
python app.py
```

---

**享受与 AI 的对话！** 🚀

*版本: v2.0 | 更新日期: 2024年12月 | CDN优化版*