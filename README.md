# 赋体骈文创作（fu-style-writing）

一个给 AI Agent 用的技能包：写四六骈赋与《九歌》式楚辞骚体，并把每次产出中真正出彩的词句沉淀进可累积的增补库。

## 它解决什么

多数"写古风文"的提示词只能给一次性结果。这个技能把写法固化成规范，同时把好词句留成资产：

- **路线判定**：雅译 / 译注解读 / 赋体创作 / 短句题记 / 付费文案，五种要求标准不同，混用是最常见的翻车点。
- **译注解读**：一句一组"原文 → 译文 → 重点词"，只标有积累价值的实词，不注虚词、不写语法术语，另可抽句式骨架与立意思路。
- **四六骈赋骨架**：起（破题）—铺（正反比喻）—转（双线对举典故）—结（短句断言）。
- **骚体范式**：`名词 + 同部首叠字 + 兮 + 情辞`，附叠字对照表与"愁予"的六种替换。底线是哀而不伤。
- **审美红线**：网红古风词、AI 套话、无据生僻字、情绪直给、意象大杂烩——一律重写。
- **增补库**：每次用完必追加 1–5 条，只增不改，可与他人版本合并。

## 目录

```
fu-style-writing/
├── SKILL.md                            主规范（含增补协议）
├── agents/doubao.yaml                  中文显示名
├── references/
│   ├── vocabulary.md                   实词表（含易误字）
│   ├── imagery-and-allusions.md        意象、典故、境界参照
│   ├── sample-patterns.md              句式骨架与校改清单
│   └── ledger.md                       增补库（随用随长）
└── scripts/lexicon.py                  增补库读写工具
```

## 安装

放进 Agent 的技能目录：

```bash
git clone https://github.com/<owner>/fu-style-writing.git \
  ~/.doubao/agent_mode/workspace/.user_skills/fu-style-writing
```

## 增补库用法

```bash
# 追加一条
python3 scripts/lexicon.py add --type 词 --entry 荏苒 \
  --gloss "时光流逝，宜写盛年暗逝" --source "潘岳《悼亡诗》" --origin "某篇赋"

# 复用前先看有什么
python3 scripts/lexicon.py list --type 意象

# 合并别人的积累（重复项自动跳过）
python3 scripts/lexicon.py merge --from /path/to/对方的/fu-style-writing

# 统计
python3 scripts/lexicon.py stats
```

`--type` 取 `词` / `意象` / `典故` / `句式`。脚本只用标准库，无需安装依赖。

## 关于"累积"

库活在文件里，所以每个人的使用痕迹都留在自己那份。想要多人共享，把这个仓库当单一真源：各自产出的好词句提 PR 回主库，合并后所有人 `git pull` 即可。这是文件级累积，没有后台静默同步。
