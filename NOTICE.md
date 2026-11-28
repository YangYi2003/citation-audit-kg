# 使用声明 / Notice

## 1. 接口 / The interface

| 项 / item | 内容 / what |
|---|---|
| 入口 / entry point | `run_all.py`，只有这一个 / the only entry point |
| 参数 / flags | `--task 1\|2\|all`、`--paper <OPENALEX_ID>`、`--fetch` |
| 退出码 / exit code | 0 表示所跑步骤全部成功；检查失败返回 1 并停止 / 0 when every step that ran succeeded; a failing check returns 1 and stops the run |
| 数据落点 / where data lands | 默认 `task1/`；带 `--paper` 时为 `papers/<id>/`，内含 `data/`、`graph/`、`checks/`、`results/`、`out/`、`eval/` |
| 必须由人提供的两样 / two files a person supplies | `data/external/bibliography_counts.json`（文章自身的参考文献条数，供 `C6` 用）、`eval/acts.csv`（第二阶段的引用句） |
| 缺了会怎样 / when they are missing | `C6` 报"未标注"、第二阶段跳过并提示，绝不补猜 / `C6` reports not annotated, stage two is skipped with a message, nothing is invented |
| 依赖 / dependency | `requirements.txt` 里的 `rdflib`；无数据库、无 GPU、无服务 / `rdflib` only; no database, no GPU, no service |
| 网络 / network | 仅 `--fetch` 使用；其余全部离线，输入是 `data/snapshot/` 里的快照 / only `--fetch`; everything else runs offline from the stored snapshot |

接口的行为写在这里，代码照此实现；改动任一字段都会改变报告里的数字。
The interface behaves as described here and the code implements exactly this; changing any field changes the numbers in the reports.

## 2. 另一篇论文的示例 / The example run on another paper

早期用一篇与本作业无关的论文（开放获取政策研究）走过一遍接口，用来验证"换一篇论文能不能跑通"，结果 40 篇作品、1995 个三元组、`C1`–`C7` 全过。
The interface was once exercised on a paper unrelated to this assignment (open-access policy) to check that it transfers: 40 works, 1995 triples, checks `C1`–`C7` passing.

**该示例不随作业提交**，它不属于两个任务中的任何一个，也不进入评分。需要时用 `--paper <id> --fetch` 自行生成，产物落在 `papers/<id>/`。
**That example is not part of this submission.** It belongs to neither task and enters no grading. It can be regenerated with `--paper <id> --fetch`; output lands in `papers/<id>/`.

## 3. 不授权修改 / No modification authorised

以下内容**不接受修改**，因为它们决定了报告里每个数字的来源：
The following is **not open to modification**, because it is what every number in the reports derives from:

1. 接口本身（参数、目录、退出码、两样人工输入）/ the interface above (flags, folders, exit code, the two human inputs);
2. `task1/graph/`、`task1/checks/`、`task1/results/`、`task1/out/` 下的产物——它们是生成的，改脚本重跑即可，手改会断开与来源的对应 / generated artefacts under those folders: edit the script and re-run, hand edits break the link to the source;
3. `task1/eval/` 下的标注与签署 / the annotations and their signature;
4. 示例运行的产物 `papers/<id>/`，若自行生成 / the example run's output, if generated.

需要不同的行为，请另建工具与另立契约，不要在这份里改。
If different behaviour is needed, build a separate tool with its own contract instead of editing this one.

## 4. 可信度自述 / What is claimed and what is not

可追溯：作品节点 id 即 OpenAlex id，每个计算值带 `mapeg:derivation`，每个引用类型带 `mapeg:functionSource` 指回原句——见 `task1/QUALITY.md`。
Traceable: every work node is an OpenAlex id, every computed value carries `mapeg:derivation`, every citation type carries `mapeg:functionSource` back to its sentence. See `task1/QUALITY.md`.

可复现：图重算后哈希一致，基线是确定性规则，两次标注逐行留存——同上。
Reproducible: the rebuilt graph hashes the same, the baseline is a deterministic rule set, both annotation passes are stored row by row. Same file.

已度量：留出九条，基线 5/9、改动 4/9、匹配 3 条正确——见 `task1/out/evaluation.md`。
Measured: nine held-out acts, baseline 5/9, change 4/9, three matches correct. See `task1/out/evaluation.md`.

未度量：单类 precision/recall/F1 与语义层的文本支撑，样本量不足以支撑，报告里写明原因而不是给一个好看的数字。
Not measured: per-label precision/recall/F1 and semantic support, because nine acts cannot carry them. The reports say so instead of printing a number that looks better than the evidence.
