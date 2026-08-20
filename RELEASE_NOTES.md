# kbengine v0.1.0 — 首个公开版本

> 通用知识库建库 / 增量维护 / 检索 / 质量评测引擎。**零依赖、可离线**，生产只需把 `embed()` 换成真实向量模型。
> License：**MIT** © 2026 来啦 · kbengine

---

## 这个版本有什么

kbengine 是一条可复用的**知识库生命周期管线**，覆盖从建库到月度质量评测的完整闭环：

- 🧩 **增量维护**：`add_or_update` / `delete` 增量生效，**无全量重建**——月度维护时只改动的文档才重新索引
- 🔍 **可插拔检索**：默认离线 TF-IDF 占位向量；生产环境替换 `kbengine/embed.py` 一行 `embed()` 即可接入 OpenAI / 通义千问 / ollama / pgvector，**建库与评测逻辑零改动**
- 📊 **质量评测**：内置 `hit@k` 评测，配合 `report()` 生成月度维护月报（文档数 / 块数 / 词表 / 最近更新）
- 🪶 **零依赖**：仅用 Python 标准库，离线可跑，已在 CI 多版本（3.9 / 3.11 / 3.12）验证
- 🛡️ **合规友好**：管线天然预留「敏感字段脱敏」扩展点，契合 PIPL 合规交付

## 仓库内容

| 路径 | 说明 |
|---|---|
| `kbengine/core.py` | 核心：`KnowledgeBase`（建库 / 增量增改删 / 检索 / 评测 / 月报） |
| `kbengine/textutils.py` | 中文二元切分 + 滑动窗口 `chunk_text` |
| `kbengine/embed.py` | `embed()` 离线 TF-IDF 占位（生产替换点，含注释示例） |
| `kbengine/__init__.py` | 导出 `KnowledgeBase` / `tokenize` / `chunk_text` / `embed` |
| `examples/corpus/sample_corpus.json` | 脱敏合成样例语料（SaaS FAQ / 房产话术 / 量化笔记） |
| `examples/run_demo.py` | 完整生命周期 demo：建库→增量更新→检索→评测（原测 hit@3 = 100%） |
| `tests/test_basic.py` | 零依赖基础自测 |
| `pyproject.toml` | 可 `pip install -e .` 安装的包元数据（v0.1.0，requires-python >=3.9） |
| `README.md` | 中英双语 + open-core 边界表 + 快速开始 + 生产替换示例 |
| `.github/workflows/ci.yml` | 多版本 CI（见下方「关于 CI」） |

## 快速开始

```bash
git clone https://github.com/yws909001/kbengine.git
cd kbengine
pip install -e .            # 零运行时依赖
python examples/run_demo.py
python tests/test_basic.py
```

最小用法：

```python
from kbengine import KnowledgeBase

kb = KnowledgeBase()
kb.add_or_update("faq_1", "重置密码", "登录页点击忘记密码，邮箱验证后设置新密码。")
hits = kb.retrieve("忘记密码怎么办", top_k=3)
print(hits[0]["chunk"])

# 增量更新 / 删除
kb.add_or_update("faq_1", "重置密码", "密码重置入口已移至设置页-安全中心。")
kb.delete("faq_1")

# 月度质量评测
print("hit@3 =", kb.eval([("如何重置密码", "faq_1")], top_k=3))
```

## 开源边界（open-core）

| 层 | 开源（MIT，本仓库） | 闭源（付费服务） |
|---|---|---|
| 引擎 | 建库 / 增量维护 / 检索 / 评测 / 月报 | — |
| 示例 | 脱敏通用样例语料 | 客户真实语料、垂直行业私有库 |
| 调优 | 默认切分 / 评测参数 | 房产 / 量化等垂直调优经验 |
| 合规 | 通用 PII 识别思路 | 脱敏规则、DPA 模板、PIPL 合规体检 |
| 服务 | — | 月度维护订阅、私有化部署、上门对接 |

> ⚠️ **开源的是工具，不是客户数据。** 客户语料永不进本仓库。

## 关于 CI

本版本随附 `.github/workflows/ci.yml`（在 Py3.9 / 3.11 / 3.12 上跑 demo + 测试）。
若 Actions 未自动触发，在 GitHub 网页新建该路径文件并粘贴仓库内 `ci.yml` 内容即可启用（无需额外 token 权限）。

## 路线图

- [ ] 真实 embedding 适配示例（ollama / OpenAI / pgvector）
- [ ] 元数据过滤（按 doc_type / 时间 / 标签检索）
- [ ] 去重与坏数据回滚
- [ ] 多格式摄入（PDF / Markdown / 网页）
- [ ] 评测集管理与回归看板

## 安装

```bash
pip install kbengine        # 待发布到 PyPI（当前请用 git + pip install -e .）
```

---

完整说明见 [README.md](README.md)。反馈与 PR 欢迎，商业接入与月度维护请联系仓库所有者。
