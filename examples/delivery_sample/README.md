# 知识库服务包 · 业务层对接交付样本

把 `docs/知识库服务包.html`（卖客户的模板：范围 / 计价 / 维护 SOP）**落到真实可运行的交付样例**。
每个场景演示完整链路：**收件 → 质检准入 → 切分 → 上库(kbengine) → 检索演示 → 评测(hit@k) → 月报**。

## 目录结构
```
delivery_sample/
├── onboard.py              # 通用对接脚本（两个场景共用）
├── realestate/             # 场景一：房产中介经纪话术库（对应「来啦」）
│   ├── client_brief.md     #   客户场景说明
│   ├── raw/                #   原始话术（收件态，含 1 篇故意含 PII 演示质检拦截）
│   ├── eval_set.json       #   评测集 query→期望文档
│   └── report_month1.md    #   首月维护月报样本
└── quant/                  # 场景二：量化团队策略笔记库
    ├── client_brief.md
    ├── raw/                #   3 篇策略笔记（趋势跟踪/均值回归网格/模型校准，术语已泛化）
    ├── eval_set.json
    └── report_month1.md
```

> 两个场景的语料均为**合成脱敏**样本，仅用于演示；同时也印证：同一套服务包
> 可复用于**房产（来啦）**与**量化**两类垂直领域，再加一个通用 SaaS 即覆盖多行业。

## 运行
在仓库根目录（或任意位置，脚本会自动定位 kbengine）：
```bash
python examples/delivery_sample/onboard.py realestate
python examples/delivery_sample/onboard.py quant
```

## 你会看到
1. **收件**：读取 `raw/*.md`
2. **质检准入**：格式 / 查重 / PII 扫描（realestate 的 `talk_loan_rate` 含手机号会被拦截待脱敏）
3. **切分 + 上库**：默认 240 字窗口 + 40 字重叠（与 SOP 一致），仅准入文档建索引
4. **检索演示**：取评测集前 2 条 query 展示命中
5. **质量评测**：hit@3（达标线 ≥80%，见 SOP）
6. 对照各场景 `report_month1.md` 的月报样本

## 生产提示
- 仅需把 `kbengine/embed.py` 的 `embed()` 替换为真实 embedding（OpenAI / ollama / pgvector），
  其余建库 / 增量 / 评测 / SOP 逻辑可直接复用。
- `onboard.py` 即「月度维护 SOP ① 增量更新流程」的可执行实现，可改造为客户定时任务。
