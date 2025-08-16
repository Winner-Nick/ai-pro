"""
AI Pro Chat CLI - OpenRouter 对话工具

基于 OpenRouter API 的命令行对话工具，支持访问 Claude、GPT、Gemini 等多种模型。
OpenRouter 提供统一的 API 接口，无地域限制，是 AI 开发的理想选择。

使用方法:
    # 单次对话
    python chat.py --text "你的问题"
    
    # 交互模式
    python chat.py

环境变量配置（在项目根目录的 .env 文件中）:
    OPENROUTER_API_KEY=sk-or-v1-your-key
    OPENROUTER_MODEL=anthropic/claude-3.5-sonnet
"""

import os
import sys
import argparse
from typing import List

from dotenv import load_dotenv, find_dotenv, dotenv_values


def _robust_load_env() -> None:
    """
    强健的环境变量加载函数
    
    会尝试从多个路径加载 .env 文件，处理 BOM 编码问题，
    并将所有环境变量强制设置到 os.environ 中。
    """
    # 尝试多个 .env 文件路径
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


# 在模块加载时立即加载环境变量
_robust_load_env()

try:
    from openai import OpenAI
except Exception:
    print("Missing dependency: openai. Install with: .\\.venv\\Scripts\\python -m pip install openai")
    sys.exit(1)


def get_openrouter_client() -> "OpenAI":
    """
    获取 OpenRouter 客户端实例
    
    读取 OpenRouter API 密钥并创建配置好的客户端。
    
    Returns:
        OpenAI: 配置好的 OpenRouter 客户端实例
        
    Raises:
        SystemExit: 如果没有找到有效的 OpenRouter API 密钥
        
    环境变量:
        OPENROUTER_API_KEY: OpenRouter API 密钥 (必需)
    """
    api_key = os.getenv("OPENROUTER_API_KEY")
    
    if not api_key:
        print("错误: 未找到 OpenRouter API 密钥")
        print("请在项目根目录的 .env 文件中设置：")
        print("  OPENROUTER_API_KEY=sk-or-v1-your-key")
        print("\n获取密钥: https://openrouter.ai")
        sys.exit(2)
    
    return OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
        default_headers={
            "HTTP-Referer": "https://github.com/ai-pro-openrouter",
            "X-Title": "AI Pro OpenRouter Chat CLI",
        }
    )


def extract_content(choice) -> str:
    """
    从 OpenAI API 响应中提取文本内容
    
    兼容不同的响应格式，处理属性访问和字典访问两种方式。
    
    Args:
        choice: API 响应中的 choices[0] 对象
        
    Returns:
        str: 提取的文本内容
    """
    try:
        message = getattr(choice, "message", None) or choice["message"]
        content = getattr(message, "content", None)
        if content is None and isinstance(message, dict):
            content = message.get("content")
        return content if isinstance(content, str) else str(content)
    except Exception:
        return str(choice)


def chat_once(messages: List[dict], model: str | None = None) -> str:
    """
    执行一次 OpenRouter 对话请求
    
    Args:
        messages: 对话历史，OpenAI 格式的消息列表
        model: 可选的模型名称，会覆盖环境变量设置
        
    Returns:
        str: AI 的回复内容
        
    环境变量:
        OPENROUTER_MODEL: OpenRouter 默认模型
        MAX_TOKENS: 最大输出长度 (默认: 500)
        TEMPERATURE: 温度参数 (默认: 0.7)
    """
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


def run_once(text: str) -> None:
    """
    单次对话模式
    
    发送一条消息并打印回复，然后退出。
    
    Args:
        text: 用户输入的问题或消息
    """
    messages = [
        {"role": "system", "content": "You are a helpful assistant. Answer concisely."},
        {"role": "user", "content": text},
    ]
    reply = chat_once(messages)
    print(reply)


def run_interactive() -> None:
    """
    交互式对话模式
    
    启动一个连续的对话会话，用户可以多轮对话。
    输入 'exit' 或 'quit' 退出，Ctrl+C 也可以退出。
    """
    # 系统提示词，可以根据需要自定义
    system_prompt = {
        "role": "system", 
        "content": os.getenv("SYSTEM_PROMPT", "You are a helpful assistant. Answer concisely in the user's language."),
    }
    
    print("AI Pro Chat CLI - OpenRouter 对话工具")
    print("输入 'exit' 或按 Ctrl+C 退出\n")
    
    # 对话历史，包含系统提示
    history: List[dict] = [system_prompt]
    
    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n再见!")
            break
            
        # 检查退出命令
        if user_input.lower() in {"exit", "quit", "退出", "再见"}:
            print("再见!")
            break
            
        # 跳过空输入
        if not user_input:
            continue
            
        # 添加用户消息到历史
        history.append({"role": "user", "content": user_input})
        
        try:
            # 获取 AI 回复
            reply = chat_once(history)
            print(f"Assistant: {reply}\n")
            
            # 添加回复到历史
            history.append({"role": "assistant", "content": reply})
            
        except Exception as e:
            print(f"错误: {e}")
            print("请检查网络连接和 API 密钥设置\n")


def main() -> None:
    """
    主程序入口
    
    解析命令行参数，决定运行单次对话还是交互模式。
    """
    parser = argparse.ArgumentParser(
        description="AI Pro Chat CLI - OpenRouter 对话工具",
        epilog="示例: python chat.py --text '你好' 或 python chat.py"
    )
    parser.add_argument(
        "--text", 
        type=str, 
        help="单次对话模式，直接提供问题文本"
    )
    
    args = parser.parse_args()

    if args.text:
        # 单次对话模式
        run_once(args.text)
    else:
        # 交互模式
        run_interactive()


if __name__ == "__main__":
    main()
