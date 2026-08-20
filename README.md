# kbengine · 通用知识库引擎

> 建库 · 增量维护 · 检索 · 质量评测 —— 一条可复用的知识库生命周期管线。
> **零依赖、可离线运行**，生产环境只需替换 `embed()` 为真实向量模型。

**English abstract:** A zero-dependency, offline-capable knowledge-base engine covering build / incremental upsert-delete / retrieve / eval. Swap the `embed()` placeholder for any real embedding (OpenAI / Tongyi / ollama / pgvector) and the rest of the pipeline stays unchanged. MIT licensed.

---

## 为什么开源（open-core 边界）

我们采用经典的 **open-core** 模式：开源的是「通用引擎与管线」，闭源的是「客户资产与服务」。

| 层 | 开源（MIT，本仓库） | 闭源（付费服务） |
|---|---|---|
| 引擎 | 建库 / 增量增改删 / 切分 / 检索 / 评测 / 月报 | — |
| 示例 | 脱敏的通用样例语料（`examples/corpus`） | 客户真实语料、垂直行业私有库 |
| 调优 | 默认切分 / 评测参数 | 房产 / 量化等垂直调优经验 |
| 合规 | 通用 PII 识别思路 | 脱敏规则、DPA 模板、PIPL 合规体检 |
| 服务 | — | 月度维护订阅、私有化部署、上门对接 |

> ⚠️ **开源的是工具，不是客户数据。** 客户语料永不进本仓库。

---

## 特性

- 🧩 **增量维护**：新增 / 替换 / 删除文档，索引自动同步，**无全量重建**
- 🔍 **可插拔检索**：默认离线 TF-IDF 占位，生产替换 `embed()` 即用真实 embedding
- 📊 **质量评测**：内置 `hit@k` 评测，配合月度维护月报
- 🪶 **零依赖**：仅用 Python 标准库，离线可跑，CI 多版本验证
- 🛡️ **合规友好**：管线天然支持「敏感字段脱敏」扩展点

---

## 快速开始

```bash
# 1. 克隆
git clone https://github.com/<your-org>/kbengine.git
cd kbengine

# 2. 安装（可编辑模式，零运行时依赖）
pip install -e .

# 3. 跑完整生命周期 demo
python examples/run_demo.py

# 4. 跑基础自测
python tests/test_basic.py
```

不安装也行——把仓库根目录加入 `PYTHONPATH` 即可：`python examples/run_demo.py`。

### 最小用法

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
hr = kb.eval([("如何重置密码", "faq_1")], top_k=3)
print("hit@3 =", hr)
```

---

## 生产替换 `embed()`

默认 `kbengine/embed.py` 是离线 TF-IDF 占位，**不代表真实语义相似度**。生产环境把它换成真实向量：

```python
# kbengine/embed.py
from openai import OpenAI
client = OpenAI()

def embed(text: str):
    return client.embeddings.create(
        model="text-embedding-3-small", input=text
    ).data[0].embedding
```

或本地零成本（ollama `nomic-embed-text`）、通义千问 `text-embedding-v3`；
向量规模大时接 **FAISS / pgvector** 做 ANN 索引。**建库 / 维护 / 评测逻辑无需改动。**

---

## 月度维护 SOP（配套服务）

本引擎是「知识库服务包」的技术内核。对外交付时配套：

- 增量更新流程 → 质量检查 → 检索评测（`hit@3 ≥ 80%`）→ 月报
- 范围 / 计价 / 维护 SOP 详见 [`知识库服务包.html`](https://github.com/<your-org>/kbengine/blob/main/docs)（见 `output/知识库服务包/`）

---

## 路线图

- [ ] 真实 embedding 适配示例（ollama / OpenAI / pgvector）
- [ ] 元数据过滤（按 doc_type / 时间 / 标签检索）
- [ ] 去重与坏数据回滚
- [ ] 多格式摄入（PDF / Markdown / 网页）
- [ ] 评测集管理与回归看板

---

## License

[MIT](LICENSE) © 2026 来啦 · kbengine
