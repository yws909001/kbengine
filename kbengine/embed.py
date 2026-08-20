# -*- coding: utf-8 -*-
"""
离线 embed 占位（TF-IDF 稀疏向量）。

⚠️ 这是占位实现，仅用于 demo / 离线评测，不代表真实语义相似度。
生产环境把 `embed(text)` 换成真实 embedding，例如：

    from openai import OpenAI
    client = OpenAI()
    def embed(text):
        return client.embeddings.create(
            model="text-embedding-3-small", input=text
        ).data[0].embedding

或本地零成本（ollama nomic-embed-text）、或通义千问 text-embedding-v3；
再接 FAISS / pgvector 做向量索引。
其余建库 / 增量维护 / 检索 / 评测逻辑无需改动。
"""
import math
from collections import defaultdict

from .textutils import tokenize


def embed(text: str) -> dict:
    """返回 term -> tf 权重的稀疏向量（dict）。"""
    vec = defaultdict(float)
    toks = tokenize(text)
    if not toks:
        return vec
    for t in toks:
        vec[t] += 1.0
    n = len(toks)
    for t in vec:
        vec[t] = (1 + math.log(vec[t])) / n
    return vec
