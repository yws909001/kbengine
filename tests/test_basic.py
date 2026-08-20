#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""kbengine 基础自测（零依赖：python tests/test_basic.py）。"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from kbengine import KnowledgeBase


def run():
    kb = KnowledgeBase()

    # 建库 + 检索命中
    kb.add_or_update("d1", "测试文档", "客户忘记密码可在登录页点击忘记密码通过邮箱重置。")
    res = kb.retrieve("忘记密码怎么办", top_k=1)
    assert res and res[0]["doc_id"] == "d1", "检索未命中 d1"

    # 增量更新：索引同步，应命中新内容
    kb.add_or_update("d1", "测试文档", "更新：密码重置入口移至设置页安全中心。")
    assert any("安全中心" in h["chunk"]
               for h in kb.retrieve("密码重置入口在哪", top_k=1)), "更新后未命中新内容"

    # 删除：应彻底失效
    assert kb.delete("d1") is True
    assert kb.retrieve("忘记密码怎么办", top_k=1) == [], "删除后仍命中"

    # 评测命中率
    kb.add_or_update("d2", "发票", "电子发票可在账单页申请，T+1 发送邮箱。")
    hr = kb.eval([("如何开电子发票", "d2")], top_k=3)
    assert hr == 1.0, "评测命中率应为 1.0"

    print("✓ 所有基础测试通过")


if __name__ == "__main__":
    run()
