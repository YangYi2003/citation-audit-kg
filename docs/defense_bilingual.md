# 提交与答辩 / Submission and defence

仓库：<https://github.com/YangYi2003/citation-audit-kg>，公开，两个提交分别对应两个阶段。
Repository: <https://github.com/YangYi2003/citation-audit-kg>, public, one commit per stage.

## 1. 提交材料对照 / Materials against the checklist

| 要求 / requirement | 文件 / file |
|---|---|
| 源数据或获取说明 / source data or access | `task1/data/snapshot/`、`task1/build/01_fetch.py` |
| schema 与 ID / schema and identifiers | `task1/schema.md` |
| 代码 / code | `task1/build/`、`task2/build/` |
| 保存的图或导出 / saved graph or export | `task1/graph/graph.ttl`（664 三元组 / triples） |
| 图的检查 / graph checks | `task1/checks/report.md`（C1–C7） |
| 可运行查询、结果与解释 / queries, results, explanations | `task1/queries/*.rq`、`task1/results/*.csv` |
| README：环境与重建 / README: requirements and rebuild | `README.md`、`task1/README.md`、`task2/README.md` |
| 文本来源（任务 2）/ text sources | `task1/eval/acts.csv`、`task1/eval/README.md` |
| 抽取与匹配输出 / extraction and matching output | `task1/out/typed_citations.csv`、`task1/out/graph_task2.ttl` |
| prompt 或规则 / prompts or rules | `task1/eval/annotation_guide.md`、`task1/eval/PROMPTS.md` |
| 参考标注 / reference annotations | `task1/eval/acts_holdout.csv`（已签署 / signed） |
| 指标 / metrics | `task1/out/evaluation.md` |
| baseline 对比 / baseline comparison | 同上，第 3 节 / same file, section 3 |
| 错误分析 / error analysis | 同上，"Errors and their effect" 一节 / same file |
| 扩展前后查询结果 / before and after queries | `task1/results/q1_citation_bands.csv` 对比 `task1/out/typed_citations.csv` |
| 每条承诺的证据索引 / evidence index per claim | `task1/QUALITY.md` |

## 2. 答辩四问与操作 / The four defence questions

| 要求 / what is asked | 操作 / do this | 依凭 / backed by |
|---|---|---|
| 追溯一条事实到来源 / trace a fact to its source | 打开 `task1/graph/graph.ttl`，搜 `citation/112e5af26bf2`，读 `cito:hasCitedEntity` 后的 id，粘到 openalex.org | 节点 id 就是 OpenAlex id，见 `task1/QUALITY.md` 第 1 节 |
| 解释一次实体匹配 / explain an entity match | 打开 `task1/out/typed_citations.csv`，看 `evidence` 与 `score` 两列，指出命中的是标题里哪个词 | `task2/build/resolver.py` 的加权规则 |
| 运行或讲解一个查询 / run or explain a query | `python task1/q.py q1`，再对照 `task1/results/q1_citation_bands.csv` | 查询原文在 `task1/queries/q1_citation_bands.rq` |
| 讨论一处错误 / discuss an error | 打开 `task1/out/evaluation.md` 的 "Errors and their effect" 一节 | 两个失败模式：泛词堆分、一句多作品 |

## 3. 现场演示顺序 / Demo order

1. `python run_all.py` —— 约一秒，末尾出现 `READY` 与 `QUALITY`。/ about one second, ends with `READY`.
2. `task1/graph/stats.json` —— 19 篇、29 主题、23 次引用、664 三元组。/ 19 works, 664 triples.
3. `task1/checks/report.md` —— 七项检查逐条。/ seven checks, one line each.
4. `task1/results/q1_citation_bands.csv` —— 4 条 0.51、7 条 0.00。/ four at 0.51, seven at zero.
5. `task1/out/evaluation.md` —— 留出九条上的基线与改动。/ baseline and change on nine held-out acts.

三分钟足够，每步一句话，不要念表格。
Three minutes is enough; one sentence per step, do not read the tables aloud.

## 4. LLM 使用说明 / How the model was used

写在 `task2/README.md` 的 "How the LLM was used" 与 `task1/eval/PROMPTS.md`：模型名、四次角色、日期、两次标注的判定顺序、以及"采样设置未暴露因此不记录"。
In `task2/README.md`, section *How the LLM was used*, and in `task1/eval/PROMPTS.md`: the model name, its four roles, the dates, the decision order of both annotation passes, and the note that sampling settings were not exposed and are therefore not recorded.

一条纪律写进了代码，不只写在纸上：图中的每个作品节点都是 OpenAlex id，每个算出来的值带 `mapeg:derivation`，每个引用类型带 `mapeg:functionSource` 指回原句。
One rule is enforced in code, not just stated: every work node is an OpenAlex id, every computed value carries `mapeg:derivation`, and every citation type carries `mapeg:functionSource` pointing back to its sentence.

## 5. 重建 / Rebuild

```bash
git clone https://github.com/YangYi2003/citation-audit-kg.git
cd citation-audit-kg
pip install -r requirements.txt
python run_all.py
```

应看到 `C1`–`C7` 全部 PASS、56 行查询结果、以及 `task1/QUALITY.md` 被重写。
Expect `C1`–`C7` all passing, 56 query rows, and `task1/QUALITY.md` rewritten.
