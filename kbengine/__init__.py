# -*- coding: utf-8 -*-
"""kbengine — 通用知识库建库/增量维护/检索/评测引擎（零依赖，可离线）。

开源边界（open-core）：
  开源 = 建库 / 增量维护 / 检索 / 评测 / 报告 的「引擎与管线」（通用、可复用）。
  闭源 = 客户的真实语料、垂直行业调优经验、合规体检与私有化部署服务。
"""
from .core import KnowledgeBase
from .textutils import tokenize, chunk_text
from .embed import embed

__version__ = "0.1.0"
__all__ = ["KnowledgeBase", "tokenize", "chunk_text", "embed"]
