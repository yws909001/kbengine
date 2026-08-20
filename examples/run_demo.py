#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
kbengine 完整生命周期演示（建库 / 增量 / 检索 / 评测 / 报告）。零依赖。

运行:  python examples/run_demo.py
（仓库根目录 pip install -e . 后也可直接 `python examples/run_demo.py`）
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from kbengine import KnowledgeBase

HERE = os.path.dirname(os.path.abspath(__file__))
CORPUS = os.path.join(HERE, "corpus", "sample_corpus.json")


def load_corpus(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return [(d["id"], d["title"], d["text"]) for d in data["docs"]]


def main():
    kb = KnowledgeBase()
    docs = load_corpus(CORPUS)
    print("=" * 60)
    print("① 建库（初始 %d 篇文档，来自 examples/corpus/sample_corpus.json）" % len(docs))
    for d, t, x in docs:
        kb.add_or_update(d, t, x)
    r = kb.report()
    print("   文档 %d 篇 / chunk %d 块 / 词项 %d" % (r["docs"], r["chunks"], r["terms"]))

    print("\n② 检索演示：'客户忘记密码怎么办'")
    for hit in kb.retrieve("客户忘记密码怎么办", top_k=2):
        print("   [%s] %s :: %s..." % (hit["score"], hit["title"], hit["chunk"][:40]))

    print("\n③ 增量维护：新增一篇 + 删除一篇（索引自动同步，无全量重建）")
    kb.add_or_update("re_estate_talk", "房产经纪标准话术库(更新版)",
                     "客户犹豫是否现在买房，应先用决策力测试了解其真实需求，再匹配房源而非硬推。"
                     "客户担心中介费，可说明服务包含房源筛选、带看、谈判与过户全流程陪跑。"
                     "新增：客户投诉房源与描述不符，须 24 小时内核实并书面回复处理方案。")
    kb.delete("quant_note")
    r = kb.report()
    print("   现文档 %d 篇 / chunk %d 块" % (r["docs"], r["chunks"]))

    print("\n④ 检索验证一致性：'房源与描述不符怎么处理'（应命中更新后的房产库）")
    for hit in kb.retrieve("房源与描述不符怎么处理", top_k=2):
        print("   [%s] %s :: %s..." % (hit["score"], hit["title"], hit["chunk"][:40]))

    print("\n⑤ 质量评测（hit@3）")
    test_set = [
        ("如何重置密码", "faq_saas"),
        ("中介费包含哪些服务", "re_estate_talk"),
        ("客户投诉房源不符的处理时限", "re_estate_talk"),
    ]
    hr = kb.eval(test_set, top_k=3)
    n_hit = sum(1 for q, e in test_set if any(h["doc_id"] == e for h in kb.retrieve(q, 3)))
    print("   命中率 = %.1f%%  (%d/%d)" % (hr * 100, n_hit, len(test_set)))

    print("\n⑥ 维护报告")
    print("  " + json.dumps(kb.report(), ensure_ascii=False, indent=2))

    print("\n" + "=" * 60)
    print("Demo 完成。生产环境只需替换 embed() 为真实 embedding，")
    print("建库 / 增量维护 / 评测 / SOP 逻辑可直接复用。")


if __name__ == "__main__":
    main()
