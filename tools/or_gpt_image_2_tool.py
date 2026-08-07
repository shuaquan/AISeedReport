# -*- coding: utf-8 -*-
"""
or_gpt_image_2_tool
===================

可被 MCP Server / 大模型直接调用的 OpenRouter ``gpt-image-2`` 图像生成工具。

功能
----
根据自然语言 ``prompt``，调用 OpenRouter 的 ``/api/v1/images`` 接口
（模型 ``openai/gpt-image-2``），生成指定质量、宽高比、分辨率的图片，
可选地保存到本地或返回 base64。

环境变量
--------
- ``OPENROUTER_AUTH_TOKEN`` (必填) OpenRouter 的 API Key。

快速使用（直接 import）
-----------------------
::

    from tools.or_gpt_image_2_tool import generate_image_or

    result = generate_image_or(
        prompt="一张企业级科技风海报，主题是电力智能调度",
        aspect_ratio="16:9",
        save_to="poster.png",
    )
    print(result["path"])

在 MCP / Skill 中暴露时，建议只暴露 ``generate_image_or`` 一个同步函数，
把 ``prompt`` / ``aspect_ratio`` / ``quality`` / ``resolution`` / ``save_to``
作为入参，把返回值序列化成 dict。
"""

from __future__ import annotations

import base64
import os
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

import requests


# ---------------------------------------------------------------------------
# 常量与配置
# ---------------------------------------------------------------------------

#: OpenRouter 图像接口地址
_DEFAULT_ENDPOINT = "https://openrouter.ai/api/v1/images"

#: 默认模型名
_DEFAULT_MODEL = "openai/gpt-image-2"

#: 代理地址
_HTTP_PROXY = os.getenv("http_proxy", "http://127.0.0.1:57890")
_HTTPS_PROXY = os.getenv("https_proxy", "http://127.0.0.1:57890")
_PROXIES = {
    "http": _HTTP_PROXY,
    "https": _HTTPS_PROXY,
}

#: 合法的 quality 取值（与 OpenRouter 文档保持一致）
ALLOWED_QUALITY: tuple[str, ...] = ("low", "medium", "high")

#: 合法的 aspect_ratio 取值
ALLOWED_ASPECT_RATIOS: tuple[str, ...] = ("1:1", "4:3", "3:2", "16:9", "9:16")

#: 合法的 resolution 取值（以实际模型支持为准）
ALLOWED_RESOLUTIONS: tuple[str, ...] = ("1K", "2K", "4K")


# ---------------------------------------------------------------------------
# 参数校验
# ---------------------------------------------------------------------------

def _get_api_key() -> str:
    """从环境变量读取 OpenRouter API Key。"""
    api_key = os.getenv("OPENROUTER_AUTH_TOKEN")
    if not api_key:
        raise RuntimeError(
            "环境变量 OPENROUTER_AUTH_TOKEN 未设置，无法调用 OpenRouter 图像接口。"
        )
    return api_key


def _validate_prompt(prompt: str) -> str:
    if not isinstance(prompt, str):
        raise TypeError(f"prompt 必须是字符串，得到 {type(prompt).__name__}")
    cleaned = prompt.strip()
    if not cleaned:
        raise ValueError("prompt 不能为空。")
    return cleaned


def _validate_choice(value: str, allowed: tuple[str, ...], name: str) -> str:
    if value not in allowed:
        raise ValueError(
            f"非法的 {name}: {value!r}，合法值为 {allowed}。"
        )
    return value


# ---------------------------------------------------------------------------
# 返回解析
# ---------------------------------------------------------------------------

def _extract_b64(data: Any) -> Optional[str]:
    """
    从 OpenRouter 返回中提取第一张图片的 base64 字符串。

    兼容多种字段命名：
    - ``data[0].b64_json`` / ``data[0].base64``
    - ``images[0].b64_json`` / ``images[0].base64``
    """
    if not isinstance(data, dict):
        return None

    buckets: List[list] = []
    if isinstance(data.get("data"), list):
        buckets.append(data["data"])
    if isinstance(data.get("images"), list):
        buckets.append(data["images"])

    for bucket in buckets:
        if not bucket:
            continue
        first = bucket[0]
        if isinstance(first, dict):
            b64 = first.get("b64_json") or first.get("base64")
            if b64:
                return b64
    return None


# ---------------------------------------------------------------------------
# 核心 API
# ---------------------------------------------------------------------------

def generate_image_or(
    prompt: str,
    *,
    quality: str = "medium",
    aspect_ratio: str = "16:9",
    resolution: str = "1K",
    model: str = _DEFAULT_MODEL,
    save_to: Optional[Union[str, Path]] = None,
    return_b64: bool = True,
    endpoint: str = _DEFAULT_ENDPOINT,
    timeout: float = 300.0,
) -> Dict[str, Any]:
    """
    调用 OpenRouter ``gpt-image-2`` 生成一张图片。

    Parameters
    ----------
    prompt:
        图片描述文案，可多行自然语言。
    quality:
        图片质量，``"low"`` / ``"medium"`` / ``"high"``，默认 ``"medium"``。
    aspect_ratio:
        宽高比，``"1:1"`` / ``"4:3"`` / ``"3:2"`` / ``"16:9"`` / ``"9:16"``，
        默认 ``"16:9"``。
    resolution:
        分辨率档位，``"1K"`` / ``"2K"`` / ``"4K"``，默认 ``"1K"``。
        以实际模型支持为准。
    model:
        模型名，默认 ``openai/gpt-image-2``。
    save_to:
        可选。本地保存路径。提供时会把 base64 解码后落盘。
    return_b64:
        是否在返回值中包含 ``b64_json``。
    endpoint:
        OpenRouter 图像接口地址，一般无需修改。
    timeout:
        HTTP 超时秒数，默认 300s（图像生成较慢）。

    Returns
    -------
    dict, 至少包含：

    - ``prompt``      : 入参 prompt
    - ``model``       : 使用的模型名
    - ``quality``     : 实际使用的 quality
    - ``aspect_ratio``: 实际使用的 aspect_ratio
    - ``resolution``  : 实际使用的 resolution
    - ``path``        : 本地保存路径（如果提供了 ``save_to``），否则 ``None``
    - ``b64_json``    : base64 编码的图片内容（若 ``return_b64=True``）
    """
    cleaned_prompt = _validate_prompt(prompt)
    quality = _validate_choice(quality, ALLOWED_QUALITY, "quality")
    aspect_ratio = _validate_choice(aspect_ratio, ALLOWED_ASPECT_RATIOS, "aspect_ratio")
    resolution = _validate_choice(resolution, ALLOWED_RESOLUTIONS, "resolution")

    api_key = _get_api_key()

    payload: Dict[str, Any] = {
        "model": model,
        "prompt": cleaned_prompt,
        "quality": quality,
        "aspect_ratio": aspect_ratio,
        "resolution": resolution,
    }
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    session = requests.Session()
    session.proxies = _PROXIES
    resp = session.post(endpoint, headers=headers, json=payload, timeout=timeout)
    resp.raise_for_status()

    data = resp.json()
    image_b64 = _extract_b64(data)
    if not image_b64:
        raise RuntimeError(
            "未在 OpenRouter 返回中找到图片 base64 数据，"
            f"原始返回：{data}"
        )

    path: Optional[Path] = None
    if save_to is not None:
        path = Path(save_to).expanduser().resolve()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(base64.b64decode(image_b64))

    result: Dict[str, Any] = {
        "prompt": cleaned_prompt,
        "model": model,
        "quality": quality,
        "aspect_ratio": aspect_ratio,
        "resolution": resolution,
        "path": str(path) if path else None,
    }
    if return_b64:
        result["b64_json"] = image_b64

    return result


# ---------------------------------------------------------------------------
# 便利函数：批量 + 仅文件落盘
# ---------------------------------------------------------------------------

def generate_images_or_to_files(
    prompt: str,
    output_dir: Union[str, Path],
    count: int = 1,
    *,
    quality: str = "medium",
    aspect_ratio: str = "16:9",
    resolution: str = "1K",
    filename_prefix: str = "or_image",
    model: str = _DEFAULT_MODEL,
) -> List[str]:
    """
    生成 ``count`` 张图片，全部保存到 ``output_dir`` 下，返回保存路径列表。
    适用于 MCP ``write`` 工具的后置步骤或本地批处理。
    """
    if count < 1:
        raise ValueError("count 必须 >= 1")

    out_dir = Path(output_dir).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    paths: List[str] = []
    for i in range(1, count + 1):
        target = out_dir / f"{filename_prefix}_{i:02d}.png"
        result = generate_image_or(
            prompt=prompt,
            quality=quality,
            aspect_ratio=aspect_ratio,
            resolution=resolution,
            model=model,
            save_to=target,
            return_b64=False,
        )
        if not result["path"]:
            raise RuntimeError(
                f"第 {i} 张图未能保存到 {target}。"
            )
        paths.append(result["path"])

    return paths


# ---------------------------------------------------------------------------
# CLI 入口（便于本地测试，不影响 MCP 复用）
# ---------------------------------------------------------------------------

def _main() -> None:  # pragma: no cover - 命令行手工调用
    import argparse
    import json

    parser = argparse.ArgumentParser(
        description="通过 OpenRouter gpt-image-2 生成图片并保存到本地。"
    )
    parser.add_argument("--prompt", required=True, help="图片描述")
    parser.add_argument(
        "--quality",
        default="medium",
        choices=list(ALLOWED_QUALITY),
        help="图片质量，默认 medium",
    )
    parser.add_argument(
        "--aspect-ratio",
        default="16:9",
        choices=list(ALLOWED_ASPECT_RATIOS),
        help="宽高比，默认 16:9",
    )
    parser.add_argument(
        "--resolution",
        default="1K",
        choices=list(ALLOWED_RESOLUTIONS),
        help="分辨率档位，默认 1K",
    )
    parser.add_argument(
        "--out", default="openrouter_gpt_image_2.png", help="保存路径"
    )
    args = parser.parse_args()

    result = generate_image_or(
        prompt=args.prompt,
        quality=args.quality,
        aspect_ratio=args.aspect_ratio,
        resolution=args.resolution,
        save_to=args.out,
        return_b64=False,
    )
    print(json.dumps(
        {k: v for k, v in result.items() if v},
        ensure_ascii=False, indent=2,
    ))


if __name__ == "__main__":  # pragma: no cover
    _main()
