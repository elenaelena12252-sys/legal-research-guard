# legal-research-guard（法律与合规检索防幻觉 AI Agent Skill 套件）

**面向法学研究、企业合规备忘录与判例比对的防幻觉 Agent Skill 协议与零依赖 Python 引注核验器：严控法条时效、四级文献溯源、强制反例对照与确定性提交前审计。**

[English README](./README.md) · [法律 AI 防幻觉架构设计](./docs/anti-hallucination-architecture.md) · [工作区协作协议 (`AGENTS.md`)](./AGENTS.md)

---

## 为什么普通 AI 提示词做法律/合规研究一定会翻车？

1. **编造引注 & 拿摘要当全文引用**：模型习惯把二手脚注、检索片段或 3 句摘要直接写成确定性法律依据，甚至顺手拼凑出不存在的法条项号与页码。
2. **法条时效漂移**：直接背诵预训练记忆里的旧法，忽略现行修订状态，或把新法误套到修订前的旧案事实上。
3. **单向挑判例 & 倒推法律身份**：只找支持预设结论的担责案例、把“当事人陈述”当成“法院认定事实”、把同一案子的一审二审重复计数，或者从赔偿比例倒推主体身份与注意义务。
4. **认知层级混杂**：把法条原文、学者争议观点和 AI 自身推论揉成一段流畅散文，隐藏掉最脆弱的证据缺口。

**`legal-research-guard` 把严谨的法律检索纪律固化为「3 个模块化 Skill + 工作区协作协议 + 零依赖确定性 Python 核验门禁」。**

---

## 核心架构（四级溯源与防幻觉闭环）

```mermaid
flowchart LR
    Q["法律检索 / 合规审查任务"] --> S1["1. source-verification 核源 Skill"]
    S1 --> L{"T0–T3 四级溯源阶梯"}
    L -->|"T0 线索 / T1 仅摘要"| BLK["硬拦截 · 禁止写入定稿"]
    L -->|"T3 全文与精确页码已核"| S2["2. case-matrix-review 判例矩阵 Skill"]
    S2 --> C["同案多审级串联 + 强制无责对照组"]
    C --> D["四层标注起草：FACT / DOCTRINE / INFERENCE / POSITION"]
    D --> S3["3. memo-rigor-audit 终审 + Python 核验器"]
    S3 --> G{"audit_legal_citations.py --strict"}
    G -->|"FAIL（含未核引注或重复案号）"| FIX["补核原文与去重"]
    G -->|"PASS"| OUT["可交付文稿 + 红队反例与质询问题"]
```

### 四大核心工程机制
1. **四层认知隔离（`AGENTS.md`）**：严格区分 `[FACT]`（官方条文与法院查明事实）、`[DOCTRINE]`（可溯源学说观点）、`[INFERENCE]`（法律推论）与 `[POSITION]`（作者立场），严禁混用“当事人主张”与“法院认定”。
2. **T0–T3 四级溯源阶梯（`source-verification`）**：
   - `T0` 检索线索 / 二手脚注、`T1` 仅核题录或摘要 → **严禁引用进定稿**；
   - `T2` 已核全文但未锁定具体页码/条文款项 → 仅限工作草稿并强制告警；
   - `T3` 官方原文 + 现行/案发时双重时效 + 精确页码/刊名核验完成 → **唯一允许进入定稿的等级**。
3. **判例矩阵防偏见护栏（`case-matrix-review`）**：按案号去重、同案多审级串联、禁止从赔偿比例倒推法律身份，并强制检索至少 1 份**无责 / 驳回 / 不构成违规对照组案例（`Control / Non-Liability`）**。
4. **零依赖确定性 Python 门禁（`scripts/audit_legal_citations.py`）**：提交前自动扫描草稿与三类台账，精准拦截 `T0`/`T1`/未登记引注、重复案号、缺失反例对照与缺失字段，支持 `--strict`（阻断退出码 `1`）与 `--json` 输出。

---

## 快速上手

1. **安装 Skill**：将 [`AGENTS.md`](./AGENTS.md) 放入你的法律/合规研究目录，并将 [`skills/`](./skills/) 下的 3 个子 Skill 复制到桌面端 AI Agent 目录（Antigravity / Codex / Claude Code）。
2. **初始化台账**：将 [`templates/`](./templates/) 下的法规台账、文献台账与判例矩阵模板复制到项目目录中。
3. **运行确定性引注审计脚本（内置脱敏演示）**：
   ```bash
   python scripts/audit_legal_citations.py --dir ./templates
   ```
   实测输出示例（自动抓出草稿里违规引用了仅核摘要的 `[L02]`，以及待补核精确页码的 `[S02]`）：
   ```text
   === Legal Research Guard Audit [FAIL] ===
   Logged Sources    : 7 (T3=4, T2=1, T1=1, T0=1)
   Case Matrix       : 2 case(s) | Control/Non-Liability=1 | Duplicate Dockets=0
   Drafts Audited    : 1

   [BLOCKERS - 1] Must resolve before submission:
     x sample_memo_draft.md cites UNVERIFIED source [L02] (tier=T1; T0/T1 strictly forbidden in drafts)

   [WARNINGS - 1] Pending verification / hygiene items:
     ! sample_memo_draft.md cites working-draft source [S02] (tier=T2; upgrade to T3 pinpoint verification before final submission)
   ```

---

## 开源协议

MIT License
