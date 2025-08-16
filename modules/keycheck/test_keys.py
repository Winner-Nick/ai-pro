import os
import json
from typing import Dict, Tuple, Optional

import httpx
from dotenv import load_dotenv, dotenv_values, find_dotenv


# Load .env from the nearest project root automatically
load_dotenv(find_dotenv(), override=True)
ENV_VALUES = dotenv_values(find_dotenv())
# Normalize potential BOM on the first key written by some Windows editors
if ENV_VALUES:
    for _k in list(ENV_VALUES.keys()):
        normalized = _k.lstrip("\ufeff")
        if normalized != _k:
            ENV_VALUES[normalized] = ENV_VALUES.pop(_k)


def get_env(name: str) -> Optional[str]:
    # Prefer parsed .env values; fall back to process env
    val = ENV_VALUES.get(name)
    if val:
        return str(val).strip()
    env = os.getenv(name)
    return env.strip() if env else None


def check_openrouter(api_key: str) -> Tuple[bool, Dict]:
    url = "https://openrouter.ai/api/v1/models"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Accept": "application/json",
    }
    return fetch(url, headers)


def check_anthropic(api_key: str) -> Tuple[bool, Dict]:
    url = "https://api.anthropic.com/v1/models"
    headers = {
        "x-api-key": api_key,
        "anthropic-version": "2023-06-01",
        "Accept": "application/json",
    }
    return fetch(url, headers)


def check_ark(api_key: str) -> Tuple[bool, Dict]:
    # Try multiple endpoints as Ark deployments may vary
    candidates = [
        "https://ark.cn-beijing.volces.com/api/v3/openai/models",
        "https://ark.cn-beijing.volces.com/api/v3/models",
    ]
    last_info: Dict = {}
    for url in candidates:
        ok, info = fetch(url, {
            "Authorization": f"Bearer {api_key}",
            "Accept": "application/json",
        })
        if ok:
            return ok, info
        last_info = info
    return False, last_info or {"error": "No Ark endpoint succeeded"}


def check_siliconflow(api_key: str) -> Tuple[bool, Dict]:
    url = "https://api.siliconflow.cn/v1/models"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Accept": "application/json",
    }
    return fetch(url, headers)


def fetch(url: str, headers: Dict[str, str]) -> Tuple[bool, Dict]:
    try:
        with httpx.Client(timeout=20) as client:
            resp = client.get(url, headers=headers)
            ok = 200 <= resp.status_code < 300
            try:
                data = resp.json()
            except Exception:
                data = {"text": resp.text[:2000]}
            return ok, {
                "status": resp.status_code,
                "ok": ok,
                "data": data,
            }
    except Exception as e:
        return False, {"error": str(e)}


def main() -> None:
    providers = [
        ("OpenRouter", get_env("OPENROUTER_API_KEY"), check_openrouter),
        ("Anthropic", get_env("ANTHROPIC_API_KEY"), check_anthropic),
        ("ARK", get_env("ARK_API_KEY"), check_ark),
        ("SiliconFlow", get_env("SILICONFLOW_API_KEY"), check_siliconflow),
    ]

    print("Checking API keys via /models endpoints...\n")
    results: Dict[str, Dict] = {}

    for name, key, checker in providers:
        if not key:
            results[name] = {"ok": False, "error": "Missing API key in environment"}
            print(f"- {name}: FAIL (missing key)")
            continue
        ok, info = checker(key)
        results[name] = info
        status = info.get("status")
        marker = "OK" if ok else "FAIL"
        extra = f" status={status}" if status is not None else ""
        print(f"- {name}: {marker}{extra}")

    print("\nRaw results (truncated where necessary):")
    print(json.dumps(results, ensure_ascii=False, indent=2)[:4000])


if __name__ == "__main__":
    main()
