"""
AI Pro Chat Web - OpenRouter 对话工具 Web 版

基于 Flask 的 Web 应用，提供简洁美观的聊天界面，
支持 OpenRouter API 访问多种 AI 模型。

运行方式:
    python app.py

环境变量配置（在项目根目录的 .env 文件中）:/
    OPENROUTER_API_KEY=sk-or-v1-your-key
    OPENROUTER_MODEL=anthropic/claude-3.5-sonnet
"""

import os
import sys
import json
from typing import List, Dict, Any
from datetime import datetime

from flask import Flask, render_template, request, jsonify, session, Response

# 添加项目根目录到 Python 路径，以便导入 chat.py 中的函数
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

# 导入 CLI 版本的核心功能
try:
    # 尝试导入相对路径的模块
    import importlib.util
    spec = importlib.util.spec_from_file_location("chat_cli", "apps/chat-cli/chat.py")
    chat_cli = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(chat_cli)
    
    _robust_load_env = chat_cli._robust_load_env
    get_openrouter_client = chat_cli.get_openrouter_client
    extract_content = chat_cli.extract_content
    chat_once = chat_cli.chat_once
except (ImportError, FileNotFoundError):
    # 如果导入失败，复制核心功能到此文件
    from dotenv import load_dotenv, find_dotenv, dotenv_values
    from openai import OpenAI

    def _robust_load_env() -> None:
        """强健的环境变量加载函数"""
        env_paths = [".env", find_dotenv()]
        values = {}
        
        for env_path in env_paths:
            if env_path and os.path.exists(env_path):
                try:
                    load_dotenv(env_path, override=True)
                    values.update(dotenv_values(env_path))
                    break
                except Exception as e:
                    print(f"Debug: Failed to load {env_path}: {e}")
                    continue
        
        # 处理 BOM 和空值，规范化环境变量
        normalized = {}
        for k, v in values.items():
            if k and v:  # 跳过空键或空值
                nk = k.lstrip("\ufeff") if isinstance(k, str) else k  # 移除 BOM
                normalized[nk] = str(v).strip()
        
        # 强制设置到系统环境变量中
        for k, v in normalized.items():
            os.environ[k] = v

    def get_openrouter_client() -> OpenAI:
        """获取 OpenRouter 客户端实例"""
        api_key = os.getenv("OPENROUTER_API_KEY")
        
        if not api_key:
            raise ValueError("未找到 OpenRouter API 密钥")
        
        return OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=api_key,
            default_headers={
                "HTTP-Referer": "https://github.com/ai-pro-openrouter",
                "X-Title": "AI Pro OpenRouter Chat Web",
            }
        )

    def extract_content(choice) -> str:
        """从 OpenAI API 响应中提取文本内容"""
        try:
            message = getattr(choice, "message", None) or choice["message"]
            content = getattr(message, "content", None)
            if content is None and isinstance(message, dict):
                content = message.get("content")
            return content if isinstance(content, str) else str(content)
        except Exception:
            return str(choice)

    def chat_once(messages: List[dict], model: str | None = None) -> str:
        """执行一次 OpenRouter 对话请求"""
        client = get_openrouter_client()
        
        # 选择模型（优先使用参数，然后环境变量，最后默认值）
        model_name = model or os.getenv("OPENROUTER_MODEL", "anthropic/claude-3.5-sonnet")
        
        # 获取对话参数（可通过环境变量自定义）
        max_tokens = int(os.getenv("MAX_TOKENS", "500"))
        temperature = float(os.getenv("TEMPERATURE", "0.7"))
        
        # 调用 OpenRouter API 生成回复
        completion = client.chat.completions.create(
            model=model_name,
            messages=messages,
            max_tokens=max_tokens,
            temperature=temperature,
        )
        return extract_content(completion.choices[0])

# 定义流式聊天函数（无论上面的导入是否成功都需要这个函数）
def chat_stream(messages: List[dict], model: str | None = None):
    """执行流式 OpenRouter 对话请求"""
    client = get_openrouter_client()
    
    # 选择模型（优先使用参数，然后环境变量，最后默认值）
    model_name = model or os.getenv("OPENROUTER_MODEL", "anthropic/claude-3.5-sonnet")
    
    # 获取对话参数（可通过环境变量自定义）
    max_tokens = int(os.getenv("MAX_TOKENS", "500"))
    temperature = float(os.getenv("TEMPERATURE", "0.7"))
    
    # 调用 OpenRouter API 生成流式回复
    stream = client.chat.completions.create(
        model=model_name,
        messages=messages,
        max_tokens=max_tokens,
        temperature=temperature,
        stream=True,
    )
    
    for chunk in stream:
        if chunk.choices[0].delta.content is not None:
            yield chunk.choices[0].delta.content

# 在模块加载时立即加载环境变量
_robust_load_env()

# 创建 Flask 应用
app = Flask(__name__)

# 确保在应用创建时再次加载环境变量（调试模式重启时需要）
with app.app_context():
    _robust_load_env()

app.secret_key = os.getenv('FLASK_SECRET_KEY', 'ai-pro-chat-web-secret-key-2024')

# 配置 Flask 应用
app.config.update(
    SECRET_KEY=app.secret_key,
    JSON_AS_ASCII=False,  # 支持中文 JSON 响应
)


@app.route('/')
def index():
    """主页面 - 聊天界面"""
    return render_template('index.html')


@app.route('/api/chat', methods=['POST'])
def api_chat():
    """聊天 API 端点"""
    try:
        data = request.get_json()
        
        if not data or 'message' not in data:
            return jsonify({
                'success': False, 
                'error': '缺少消息内容'
            }), 400
        
        user_message = data['message'].strip()
        if not user_message:
            return jsonify({
                'success': False, 
                'error': '消息不能为空'
            }), 400
        
        # 获取对话历史（如果有的话）
        history = data.get('history', [])
        
        # 构建消息列表
        messages = []
        
        # 添加系统提示（如果没有历史消息）
        if not history:
            system_prompt = os.getenv(
                "SYSTEM_PROMPT", 
                "You are a helpful assistant. Answer concisely in the user's language."
            )
            messages.append({"role": "system", "content": system_prompt})
        
        # 添加历史消息
        messages.extend(history)
        
        # 添加当前用户消息
        messages.append({"role": "user", "content": user_message})
        
        # 调用 AI 获取回复
        ai_reply = chat_once(messages)
        
        # 返回成功响应
        return jsonify({
            'success': True,
            'reply': ai_reply,
            'timestamp': datetime.now().isoformat()
        })
        
    except ValueError as e:
        # API 密钥错误等配置问题
        return jsonify({
            'success': False,
            'error': f'配置错误: {str(e)}'
        }), 500
        
    except Exception as e:
        # 其他错误
        print(f"Chat API error: {e}")
        return jsonify({
            'success': False,
            'error': '服务器内部错误，请稍后重试'
        }), 500


@app.route('/api/chat/stream', methods=['POST'])
def api_chat_stream():
    """流式聊天 API 端点"""
    try:
        data = request.get_json()
        
        if not data or 'message' not in data:
            return jsonify({
                'success': False, 
                'error': '缺少消息内容'
            }), 400
        
        user_message = data['message'].strip()
        if not user_message:
            return jsonify({
                'success': False, 
                'error': '消息不能为空'
            }), 400
        
        # 获取对话历史（如果有的话）
        history = data.get('history', [])
        
        # 构建消息列表
        messages = []
        
        # 添加系统提示（如果没有历史消息）
        if not history:
            system_prompt = os.getenv(
                "SYSTEM_PROMPT", 
                "You are a helpful assistant. Answer concisely in the user's language."
            )
            messages.append({"role": "system", "content": system_prompt})
        
        # 添加历史消息
        messages.extend(history)
        
        # 添加当前用户消息
        messages.append({"role": "user", "content": user_message})
        
        def generate_response():
            """生成流式响应"""
            try:
                # 发送开始事件
                yield f"data: {json.dumps({'type': 'start', 'content': ''})}\n\n"
                
                # 流式生成内容
                for content_chunk in chat_stream(messages):
                    if content_chunk:
                        # 发送内容块
                        yield f"data: {json.dumps({'type': 'content', 'content': content_chunk})}\n\n"
                
                # 发送结束事件
                yield f"data: {json.dumps({'type': 'end', 'content': ''})}\n\n"
                
            except Exception as e:
                # 发送错误事件
                yield f"data: {json.dumps({'type': 'error', 'content': str(e)})}\n\n"
        
        # 返回流式响应
        return Response(
            generate_response(),
            mimetype='text/plain',
            headers={
                'Cache-Control': 'no-cache',
                'Connection': 'keep-alive',
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Headers': 'Content-Type',
                'Access-Control-Allow-Methods': 'POST'
            }
        )
        
    except ValueError as e:
        # API 密钥错误等配置问题
        return jsonify({
            'success': False,
            'error': f'配置错误: {str(e)}'
        }), 500
        
    except Exception as e:
        # 其他错误
        print(f"Stream Chat API error: {e}")
        return jsonify({
            'success': False,
            'error': '服务器内部错误，请稍后重试'
        }), 500


@app.route('/api/models')
def api_models():
    """获取可用模型列表"""
    models = [
        {
            'id': 'anthropic/claude-3.5-sonnet',
            'name': 'Claude 3.5 Sonnet',
            'description': '最新 Claude 模型，性能优秀',
            'free': False
        },
        {
            'id': 'openai/gpt-4o',
            'name': 'GPT-4o',
            'description': 'OpenAI 最新多模态模型',
            'free': False
        },
        {
            'id': 'openai/gpt-4o-mini',
            'name': 'GPT-4o Mini',
            'description': 'GPT-4o 轻量版，性价比高',
            'free': False
        },
        {
            'id': 'meta-llama/llama-3.2-3b-instruct:free',
            'name': 'Llama 3.2 3B (Free)',
            'description': '免费的 Llama 模型，性能不错',
            'free': True
        },
        {
            'id': 'meta-llama/llama-3.2-1b-instruct:free',
            'name': 'Llama 3.2 1B (Free)',
            'description': '免费的轻量级 Llama 模型',
            'free': True
        }
    ]
    
    current_model = os.getenv("OPENROUTER_MODEL", "anthropic/claude-3.5-sonnet")
    
    return jsonify({
        'success': True,
        'models': models,
        'current': current_model
    })


@app.route('/api/config')
def api_config():
    """获取应用配置信息"""
    api_key = os.getenv("OPENROUTER_API_KEY")
    has_api_key = bool(api_key and api_key.strip())  # 确保不是空字符串
    
    return jsonify({
        'success': True,
        'config': {
            'model': os.getenv("OPENROUTER_MODEL", "anthropic/claude-3.5-sonnet"),
            'max_tokens': int(os.getenv("MAX_TOKENS", "500")),
            'temperature': float(os.getenv("TEMPERATURE", "0.7")),
            'has_api_key': has_api_key
        }
    })


if __name__ == '__main__':
    # 检查是否有 API 密钥
    if not os.getenv("OPENROUTER_API_KEY"):
        print("⚠️  警告: 未找到 OpenRouter API 密钥")
        print("请在项目根目录的 .env 文件中设置：")
        print("  OPENROUTER_API_KEY=sk-or-v1-your-key")
        print("\n获取密钥: https://openrouter.ai")
        print("\n应用仍会启动，但聊天功能需要有效的 API 密钥")
    
    print("🚀 AI Pro Chat Web 启动中...")
    print("📝 访问地址: http://localhost:5000")
    print("🔑 OpenRouter API 密钥状态:", "✅ 已配置" if os.getenv("OPENROUTER_API_KEY") else "❌ 未配置")
    print("🤖 当前模型:", os.getenv("OPENROUTER_MODEL", "anthropic/claude-3.5-sonnet"))
    
    # 启动 Flask 开发服务器
    app.run(
        host='0.0.0.0',  # 允许外部访问
        port=5000,
        debug=True,      # 开发模式
        threaded=True    # 支持多线程
    )
