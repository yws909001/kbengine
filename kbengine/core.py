# -*- coding: utf-8 -*-
"""
通用知识库核心：建库 / 增量增改删 / 检索 / 质量评测 / 维护报告。
零依赖、可离线；检索层默认用离线 TF-IDF（见 embed.py），生产替换即可。
"""
import math
from collections import defaultdict
from datetime import datetime, timezone

from .textutils import chunk_text
from .embed import embed


class KnowledgeBase:
    def __init__(self):
        self.docs = {}                      # doc_id -> meta
        self.doc_chunks = defaultdict(list)  # doc_id -> [chunk_text, ...]
        self.inverted = defaultdict(list)   # term -> [(doc_id, cid)]
        self.df = defaultdict(int)          # term -> 含该词的文档数
        self.updated_at = {}                # doc_id -> ISO 时间戳

    # --- 离线 embed 占位：TF-IDF 稀疏向量（生产替换见 embed.py）---
    def _index_chunk(self, doc_id, cid, chunk):
        vec = embed(chunk)
        for term in vec:
            self.inverted[term].append((doc_id, cid))
        for term in set(vec):
            self.df[term] += 1

    def _unindex_doc(self, doc_id):
        # 重建该文档相关的倒排（demo 规模小，直接整体重算 df）
        for term in list(self.df):
            self.inverted[term] = [
                (d, c) for (d, c) in self.inverted[term] if d != doc_id
            ]
            if not self.inverted[term]:
                del self.inverted[term]
                del self.df[term]

    def add_or_update(self, doc_id: str, title: str, text: str):
        """新增或替换文档（增量，不重建全库）。"""
        if doc_id in self.docs:
            self._unindex_doc(doc_id)
        chunks = chunk_text(text)
        self.docs[doc_id] = {"title": title, "text": text, "n_chunks": len(chunks)}
        self.doc_chunks[doc_id] = chunks
        for cid, ch in enumerate(chunks):
            self._index_chunk(doc_id, cid, ch)
        self.updated_at[doc_id] = datetime.now(timezone.utc).isoformat()

    def delete(self, doc_id: str):
        if doc_id not in self.docs:
            return False
        self._unindex_doc(doc_id)
        del self.docs[doc_id]
        del self.doc_chunks[doc_id]
        del self.updated_at[doc_id]
        return True

    def retrieve(self, query: str, top_k: int = 3):
        qvec = embed(query)
        if not qvec:
            return []
        # 文档频率
        scores = defaultdict(float)
        for term, qw in qvec.items():
            if term not in self.inverted:
                continue
            idf = math.log((1 + len(self.docs)) / (1 + self.df.get(term, 0))) + 1
            for doc_id, cid in self.inverted[term]:
                scores[(doc_id, cid)] += qw * idf
        ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)[:top_k]
        out = []
        for (doc_id, cid), sc in ranked:
            out.append({
                "doc_id": doc_id,
                "title": self.docs[doc_id]["title"],
                "chunk": self.doc_chunks[doc_id][cid],
                "score": round(sc, 4),
            })
        return out

    def eval(self, test_set, top_k: int = 3):
        """test_set: [(query, expected_doc_id), ...] -> 命中率 hit@k"""
        hits = 0
        for q, exp in test_set:
            res = self.retrieve(q, top_k=top_k)
            if any(r["doc_id"] == exp for r in res):
                hits += 1
        return hits / len(test_set) if test_set else 0.0

    def report(self):
        return {
            "docs": len(self.docs),
            "chunks": sum(len(v) for v in self.doc_chunks.values()),
            "terms": len(self.inverted),
            "last_updated": max(self.updated_at.values()) if self.updated_at else None,
            "doc_list": [
                {"doc_id": d, "title": m["title"], "n_chunks": m["n_chunks"],
                 "updated_at": self.updated_at[d]}
                for d, m in self.docs.items()
            ],
        }
