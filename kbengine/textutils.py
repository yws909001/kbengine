# -*- coding: utf-8 -*-
"""文本处理工具：中文二元切分 + 滑动窗口 chunk。零依赖、可离线。"""
import re

STOP = set(
    "的 了 和 是 在 我 你 他 她 它 这 那 有 个 也 都 就 不 人 们 上 下 里 后 前 中 "
    "与 及 等 对 为 被 把 让 给".split()
)


def tokenize(text: str):
    """中文用二元 gram，英文/数字按词。离线、无依赖。"""
    text = text.lower()
    # 英文/数字词
    tokens = re.findall(r"[a-z0-9]+", text)
    # 中文逐字 + 二元
    cn = re.findall(r"[一-鿿]", text)
    for i in range(len(cn) - 1):
        tokens.append(cn[i] + cn[i + 1])
    tokens.extend(cn)
    return [t for t in tokens if t not in STOP and len(t) > 0]


def chunk_text(text: str, size: int = 240, overlap: int = 40):
    """按字符滑动窗口切分（中文友好）。"""
    text = re.sub(r"\s+", "", text)
    if len(text) <= size:
        return [text]
    step = max(1, size - overlap)
    return [text[i:i + size] for i in range(0, len(text), step) if text[i:i + size]]
