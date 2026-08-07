# -*- coding: utf-8 -*-
"""
or_gpt_image_2_edit_tool
========================

可被 MCP Server / 大模型直接调用的 OpenRouter ``gpt-image-2`` 图像编辑 / 融合工具。

功能
----
接收一张或多张输入图片（本地路径或图片 URL）以及一段自然语言 ``prompt``，
调用 OpenRouter 的 ``/api/v1/images`` 接口（模型 ``openai/gpt-image-2``），
按 prompt 把参考图融合 / 修改为新的成图，可选落盘或返回 base64。

环境变量
--------
- ``OPENROUTER_AUTH_TOKEN`` (必填) OpenRouter 的 API Key。

快速使用（直接 import）
-----------------------
::

    from tools.or_gpt_image_2_edit_tool import edit_image_or

    result = edit_image_or(
        prompt="把第2张图作为公司 logo 自然融入第1张图的左上角",
        input_images=[
            "resources/assets/background/封面底图.png",
            "resources/assets/logo/logo-default.png",
        ],
        save_to="output.png",
    )
    print(result["path"])

在 MCP / Skill 中暴露时，建议只暴露 ``edit_image_or`` 一个同步函数，
把 ``prompt`` / ``input_images`` / ``quality`` / ``aspect_ratio`` / ``resolution``
/ ``save_to`` 作为入参，把返回值序列化成 dict。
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

#: 合法的 quality 取值
ALLOWED_QUALITY: tuple[str, ...] = ("low", "medium", "high")

#: 合法的 aspect_ratio 取值
ALLOWED_ASPECT_RATIOS: tuple[str, ...] = ("1:1", "4:3", "3:2", "16:9", "9:16")

#: 合法的 resolution 取值（以实际模型支持为准）
ALLOWED_RESOLUTIONS: tuple[str, ...] = ("1K", "2K", "4K")

#: 本地文件后缀 → MIME 映射
_MIME_MAP = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".gif": "image/gif",
}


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


def _validate_input_images(
    input_images: Union[str, List[str]],
) -> List[str]:
    """
    归一化为非空列表。

    - 单个字符串：当作一张图。
    - 列表：每项为路径或 URL。
    """
    if isinstance(input_images, str):
        input_images = [input_images]
    if not isinstance(input_images, (list, tuple)):
        raise TypeError(
            f"input_images 必须是 str 或 list[str]，得到 {type(input_images).__name__}"
        )
    if len(input_images) == 0:
        raise ValueError("input_images 不能为空。")
    return [str(p) for p in input_images]


# ---------------------------------------------------------------------------
# 输入图片 → input_references
# ---------------------------------------------------------------------------

def _is_url(s: str) -> bool:
    return s.startswith("http://") or s.startswith("https://")


def _to_data_url(path: str) -> str:
    """把本地图片读出来编码成 data URL。"""
    p = Path(path).expanduser().resolve()
    if not p.exists():
        raise FileNotFoundError(f"输入图片不存在: {path}")
    mime = _MIME_MAP.get(p.suffix.lower(), "application/octet-stream")
    b64 = base64.b64encode(p.read_bytes()).decode("utf-8")
    return f"data:{mime};base64,{b64}"


def _build_input_references(
    input_images: List[str],
    detail: str = "high",
) -> List[Dict[str, Any]]:
    """
    把 ``input_images`` 转成 OpenRouter ``input_references`` 结构。

    - ``http(s)://`` 开头 → 直接当 image_url 透传
    - 否则 → 当本地路径，编码成 data URL
    """
    refs: List[Dict[str, Any]] = []
    for src in input_images:
        url = src if _is_url(src) else _to_data_url(src)
        refs.append(
            {
                "type": "image_url",
                "image_url": {"url": url, "detail": detail},
            }
        )
    return refs


# ---------------------------------------------------------------------------
# 返回解析
# ---------------------------------------------------------------------------

def _extract_item(data: Any) -> Dict[str, Any]:
    """
    从 OpenRouter 返回中提取第一张图的信息。

    兼容 ``data[0]`` / ``images[0]``，字段优先 ``b64_json``，其次 ``url``。
    找不到时抛 RuntimeError 并把原始返回带出来，便于排查。
    """
    if not isinstance(data, dict):
        raise RuntimeError(f"OpenRouter 返回不是 dict：{data!r}")

    bucket: List[Any] = []
    if isinstance(data.get("data"), list):
        bucket = data["data"]
    elif isinstance(data.get("images"), list):
        bucket = data["images"]

    if not bucket:
        raise RuntimeError(
            "OpenRouter 返回里没有 data / images 列表，原始返回："
            f"{data}"
        )

    first = bucket[0]
    if not isinstance(first, dict):
        raise RuntimeError(f"返回的首项不是 dict：{first!r}")
    return first


# ---------------------------------------------------------------------------
# 核心 API
# ---------------------------------------------------------------------------

def edit_image_or(
    prompt: str,
    input_images: Union[str, List[str]],
    *,
    quality: str = "high",
    aspect_ratio: str = "16:9",
    resolution: str = "1K",
    model: str = _DEFAULT_MODEL,
    detail: str = "high",
    save_to: Optional[Union[str, Path]] = None,
    return_b64: bool = True,
    endpoint: str = _DEFAULT_ENDPOINT,
    timeout: float = 300.0,
    trust_env: bool = False,
) -> Dict[str, Any]:
    """
    调用 OpenRouter ``gpt-image-2`` 对一张或多张图进行编辑 / 融合。

    Parameters
    ----------
    prompt:
        编辑 / 融合指令，可多行自然语言。建议明确说明每张输入图的角色
        （例如「第1张作为底图」「第2张作为 logo」）。
    input_images:
        输入图片，单个路径/URL 或路径/URL 列表。
        - ``http(s)://`` 开头：当 URL 直传；
        - 其它：当本地路径，会被编码为 data URL。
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
    detail:
        传给 OpenRouter 的 ``input_references[].image_url.detail``，
        ``"high"`` / ``"low"`` / ``"auto"``，默认 ``"high"``。
    save_to:
        可选。本地保存路径。提供时会把 base64 解码后落盘；若仅返回 URL
        则不下载（避免隐式 HTTP 调用）。
    return_b64:
        是否在返回值中包含 ``b64_json``。
    endpoint:
        OpenRouter 图像接口地址，一般无需修改。
    timeout:
        HTTP 超时秒数，默认 300s。
    trust_env:
        是否信任系统代理环境变量。默认 ``False``（与原脚本一致，
        避免 corporate 代理把 OpenRouter 请求拦掉 / 改写）。

    Returns
    -------
    dict, 至少包含：

    - ``prompt``        : 入参 prompt
    - ``model``         : 使用的模型名
    - ``quality``       : 实际使用的 quality
    - ``aspect_ratio``  : 实际使用的 aspect_ratio
    - ``resolution``    : 实际使用的 resolution
    - ``input_images``  : 实际使用的输入图（路径 / URL 列表）
    - ``path``          : 本地保存路径（如果保存成功），否则 ``None``
    - ``url``           : 接口返回的图片 URL（若有）
    - ``b64_json``      : base64 编码的图片内容（若 ``return_b64=True`` 且接口返回）
    """
    cleaned_prompt = _validate_prompt(prompt)
    quality = _validate_choice(quality, ALLOWED_QUALITY, "quality")
    aspect_ratio = _validate_choice(aspect_ratio, ALLOWED_ASPECT_RATIOS, "aspect_ratio")
    resolution = _validate_choice(resolution, ALLOWED_RESOLUTIONS, "resolution")
    images_list = _validate_input_images(input_images)

    api_key = _get_api_key()
    references = _build_input_references(images_list, detail=detail)

    payload: Dict[str, Any] = {
        "model": model,
        "prompt": cleaned_prompt,
        "quality": quality,
        "aspect_ratio": aspect_ratio,
        "resolution": resolution,
        "input_references": references,
    }
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    session = requests.Session()
    session.trust_env = trust_env
    session.proxies = _PROXIES

    resp = session.post(endpoint, headers=headers, json=payload, timeout=timeout)
    resp.raise_for_status()

    data = resp.json()
    item = _extract_item(data)

    b64: Optional[str] = item.get("b64_json") or item.get("base64")
    url: Optional[str] = item.get("url")

    path: Optional[Path] = None
    if save_to is not None:
        if b64:
            path = Path(save_to).expanduser().resolve()
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(base64.b64decode(b64))
        elif url:
            # 仅返回 URL 时，由上层决定是否下载，这里不私自下载。
            path = None
        else:
            raise RuntimeError(
                "接口既未返回 b64_json 也未返回 url，无法保存到本地。"
            )

    result: Dict[str, Any] = {
        "prompt": cleaned_prompt,
        "model": model,
        "quality": quality,
        "aspect_ratio": aspect_ratio,
        "resolution": resolution,
        "input_images": images_list,
        "path": str(path) if path else None,
        "url": url,
    }
    if return_b64 and b64:
        result["b64_json"] = b64

    return result


# ---------------------------------------------------------------------------
# CLI 入口（便于本地测试，不影响 MCP 复用）
# ---------------------------------------------------------------------------

def _main() -> None:  # pragma: no cover - 命令行手工调用
    import argparse
    import json

    parser = argparse.ArgumentParser(
        description="通过 OpenRouter gpt-image-2 编辑 / 融合图片。"
    )
    parser.add_argument("--prompt", required=True, help="编辑 / 融合指令")
    parser.add_argument(
        "--images",
        required=True,
        nargs="+",
        help="输入图片路径或 URL，可传多个，空格分隔",
    )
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
        "--detail",
        default="high",
        choices=["high", "low", "auto"],
        help="input_references 的 detail 字段，默认 high",
    )
    parser.add_argument(
        "--out", default="output.png", help="保存路径，默认 output.png"
    )
    args = parser.parse_args()

    result = edit_image_or(
        prompt=args.prompt,
        input_images=args.images,
        quality=args.quality,
        aspect_ratio=args.aspect_ratio,
        resolution=args.resolution,
        detail=args.detail,
        save_to=args.out,
        return_b64=False,
    )
    print(json.dumps(
        {k: v for k, v in result.items() if v},
        ensure_ascii=False, indent=2,
    ))


if __name__ == "__main__":  # pragma: no cover
    _main()
