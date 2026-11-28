# 评估流程 / Evaluation procedure

一句话：留出九条未见过的引用句，人工标注后比较基线方法与一处改动，所有数字都能用两条命令重算。
In one line: nine unseen citation acts, labelled by a person, used to compare a baseline with one change. Every figure is recomputed by two commands.

## 1. 样本 / The sample

| 项 / item | 内容 / what |
|---|---|
| 样本文件 / file | `task1/eval/acts_holdout.csv` |
| 规模 / size | 9 条引用行为 / nine citation acts |
| 来源 / source | 论文引言缓存文本，`task1/eval/README.md` 记录抓取日期与 URL / cached introduction text, fetch date and URL in `task1/eval/README.md` |
| 为什么只有 9 条 / why nine | 缓存正文在方法段被截断，未被用于调参的引文行为只剩九条 / the cached text stops inside the methods section, leaving nine acts never used while the rules were written |
| 是否留出 / held out | 是，规则与解析器写完之后才切出 / yes, cut after the rules and the resolver were final |
| 人工签署 / human signature | `signed` 列九行均为 `yes`，`annotator` 为 Yang Yi / column `signed` is `yes` on all nine rows |

操作 / operation：

```bash
python task2/build/12_holdout.py --write     # 切样本 / cut the sample, keeps the signature
```

## 2. 标注规则 / Label rules

五种 CiTO 类型，判定顺序写在 `task1/eval/annotation_guide.md`（`Decision order` 一节）。
Five CiTO labels; the decision order is in `task1/eval/annotation_guide.md`, section *Decision order*.

操作 / operation：打开 `task1/eval/acts_holdout.csv`，看 `gold_type` 一列。
Open `task1/eval/acts_holdout.csv` and read the `gold_type` column.

## 3. 基线与改动 / Baseline versus change

| 变体 / variant | 做法 / rule | 代码 / code |
|---|---|---|
| 基线 / baseline | 规则作用于整句 / rules applied to the whole sentence | `task2/build/13_evaluate.py`，函数 `label()` |
| 改动 / change | 规则只作用于含锚点的从句 / rules applied to the clause carrying the anchor | 同文件，函数 `clause_with()` |

理由 / justification：引文行为是局部的，锚点所在从句才承载它支持的主张。
A citation act is local; the clause that carries the anchor is the one that makes the claim.

操作 / operation：

```bash
python task2/build/13_evaluate.py
```

输出 / output：`task1/out/evaluation.md`、`task1/out/evaluation.csv`

## 4. 指标 / Metrics

| 指标 / metric | 结果 / value | 在哪 / where |
|---|---|---|
| 基线正确率 / baseline accuracy | 5 / 9 = 56% | `task1/out/evaluation.md` |
| 改动正确率 / change accuracy | 4 / 9 = 44%（变差，如实报告 / worse, reported as measured） | 同上 / same |
| 每类正确数 / per-label counts | 见表格 / see table | 同上 / same |
| 实体匹配 / entity matching | 正确 3、检查 9、拒绝 1、歧义 1 | 同上 / same |
| 文本支撑 / support in the cited text | 可查 3 条，3 条 supported | 同上 / same |

口径 / definitions：匹配正确指解析出的作品等于人工标注的作品；若被引作品不在图中，保持 unresolved 即为正确。
A match is correct when the resolved work equals the labelled work; where the cited work is not in the graph, leaving it unresolved is correct.

为什么不出 P/R/F1 / why no per-label P/R/F1：九条样本上一条就移动十几到几十个点，单类指标会制造不存在的精度感；改为报告正确、错误、漏检计数。
With nine acts a single item moves a label figure by tens of points, so counts are reported instead of per-label precision and recall.

## 5. 复现 / Reproduce

```bash
pip install -r requirements.txt
python run_all.py
```

跑完看 `task1/out/evaluation.md`（评估）、`task1/QUALITY.md`（每条承诺对应哪份证据）。
Then read `task1/out/evaluation.md` for the evaluation and `task1/QUALITY.md` for which file backs each claim.

## 6. 局限 / Limits

一条例句移动 11 个百分点；方法段完整文本可再提供约四十条，但目前不可得。
One act moves the figure by 11 points; the full methods section would supply about forty more and is not available.

评估只支持一句话结论：**基线在九条未见过的引用行为上约一半正确**，不支持更强的主张。
The evaluation supports one statement: on nine unseen acts the baseline is right about half the time, and nothing stronger.
