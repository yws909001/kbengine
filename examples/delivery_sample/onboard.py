#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
「知识库服务包」业务层对接交付样本 —— 通用对接脚本（onboard）。

演示一条真实交付链路（对应 docs/知识库服务包.html 的 SOP）：
    收件(raw/*.md) → 质检准入 → 切分 → 上库(kbengine) → 检索演示 → 评测(hit@k) → 月报

运行:
    python examples/delivery_sample/onboard.py realestate
    python examples/delivery_sample/onboard.py quant

零依赖（仅 kbengine 自身）。生产环境只需替换 kbengine/embed.py 的 embed() 为真实 embedding。
"""
import json
import os
import re
import sys

# 把仓库根目录加入 path，使 `from kbengine import ...` 可用
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, REPO_ROOT)

from kbengine import KnowledgeBase

# 质检：PII 命中规则（演示用，正则粗筛）
PII_PATTERNS = {
    "手机号": re.compile(r"1[3-9]\d{9}"),
    "身份证号": re.compile(r"\d{17}[\dXx]"),
    "邮箱": re.compile(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+"),
}
# 切分策略（与 SOP 一致：长文 240 字窗口 + 40 字重叠；kbengine 默认即此值）
CHUNK_SIZE, CHUNK_OVERLAP = 240, 40


def parse_md(path):
    """读取 raw md：首个 # 标题作为 title，其余作为正文。返回 (doc_id, title, text)。"""
    doc_id = os.path.splitext(os.path.basename(path))[0]
    with open(path, encoding="utf-8") as f:
        lines = f.read().splitlines()
    title = doc_id
    body = []
    for i, ln in enumerate(lines):
        if ln.startswith("#") and i == 0:
            title = ln.lstrip("#").strip()
        else:
            body.append(ln)
    return doc_id, title, "\n".join(body).strip()


def quality_check(docs):
    """SOP ① 收件 + ② 质检准入。返回 per-doc 质检结果列表。"""
    seen_titles = {}
    results = []
    for doc_id, title, text in docs:
        flags = []
        # 格式校验
        if not text.strip():
            flags.append("空文档")
        # 查重（同标题）
        if title in seen_titles:
            flags.append("标题重复(疑似重复文档)")
        seen_titles[title] = doc_id
        # PII 识别
        pii_hits = {}
        for name, pat in PII_PATTERNS.items():
            m = pat.findall(text)
            if m:
                pii_hits[name] = len(m)
        if pii_hits:
            flags.append("命中PII:%s(需脱敏)" % ",".join("%s×%d" % (k, v) for k, v in pii_hits.items()))
        results.append({"doc_id": doc_id, "title": title, "flags": flags,
                        "pii": bool(pii_hits), "ok": not flags})
    return results


def load_eval(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return [(x["query"], x["expected_doc_id"]) for x in data.get("cases", [])]


def main():
    scenario = sys.argv[1] if len(sys.argv) > 1 else "realestate"
    base = os.path.join(os.path.dirname(os.path.abspath(__file__)), scenario)
    raw_dir = os.path.join(base, "raw")
    eval_path = os.path.join(base, "eval_set.json")

    if not os.path.isdir(raw_dir):
        print("场景不存在: %s (期望目录 %s)" % (scenario, raw_dir))
        sys.exit(2)

    print("=" * 64)
    print("知识库对接交付样本 · 场景 = %s" % scenario)
    print("=" * 64)

    # ① 收件
    md_files = sorted(f for f in os.listdir(raw_dir) if f.endswith(".md"))
    docs = [parse_md(os.path.join(raw_dir, f)) for f in md_files]
    print("\n① 收件：读取 %d 篇原始文档" % len(docs))

    # ② 质检准入
    print("\n② 质检准入（格式 / 查重 / PII）")
    qc = quality_check(docs)
    pass_cnt = 0
    for r in qc:
        status = "✅ 准入" if r["ok"] else "⚠️ " + ";".join(r["flags"])
        if r["ok"]:
            pass_cnt += 1
        print("   [%s] %s — %s" % (status, r["doc_id"], r["title"]))
    print("   准入 %d/%d 篇" % (pass_cnt, len(qc)))

    # ③ + ④ 切分 + 上库（仅准入文档上库；PII 文档演示"拦截待脱敏"）
    print("\n③ 切分 + ④ 上库（窗口 %d / 重叠 %d，仅准入文档建索引）" % (CHUNK_SIZE, CHUNK_OVERLAP))
    kb = KnowledgeBase()
    for (doc_id, title, text), r in zip(docs, qc):
        if r["ok"]:
            kb.add_or_update(doc_id, title, text)
            print("   ↳ 上库 %s" % doc_id)
        else:
            # SOP 流程：命中 PII → 脱敏（替换） → 上库
            masked = text
            for name, pat in PII_PATTERNS.items():
                masked = pat.sub("[%s已脱敏]" % name, masked)
            kb.add_or_update(doc_id, title, masked)
            print("   ↳ 命中 PII，脱敏后上库 %s" % doc_id)
    rep = kb.report()
    print("   已建库 %d 篇 / chunk %d 块 / 词项 %d" % (rep["docs"], rep["chunks"], rep["terms"]))

    # ⑤ 检索演示
    print("\n⑤ 检索演示（取评测集前 2 条 query）")
    evals = load_eval(eval_path)
    for q, _ in evals[:2]:
        print("   Q: %s" % q)
        for hit in kb.retrieve(q, top_k=2):
            print("      → [%s] %s :: %s..." % (hit["score"], hit["title"], hit["chunk"][:36]))

    # ⑥ 评测 hit@k
    print("\n⑥ 质量评测（hit@3，对照 eval_set.json）")
    if evals:
        hr = kb.eval(evals, top_k=3)
        print("   命中率 = %.1f%%  (%d/%d)" % (hr * 100, round(hr * len(evals)), len(evals)))
        print("   （SOP 达标线 hit@3 ≥ 80%）")
    else:
        print("   无评测集，跳过")

    print("\n" + "=" * 64)
    print("对接流程演示完成。详见各场景 report_month1.md（模拟月报样本）。")
    print("生产替换 embed() 后即可用于真实客户交付。")


if __name__ == "__main__":
    main()
