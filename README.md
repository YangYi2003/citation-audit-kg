# Citation audit — knowledge graph project

Two stages, one repository. Stage one builds a graph from structured records and
answers three questions about it; stage two reads twenty citing sentences,
attaches a citation type to the acts it can resolve, and measures the extraction.

```bash
python run_all.py                                # both stages, ~1 s, no network
python run_all.py --paper W2741809807 --fetch    # a different paper
```

It is a limited version: one paper at a time, one ring of references, sentence
work only when the sentences have been prepared. `INTERFACE.md` fixes the
contract, and the author does not authorise changes to it, because the numbers in
the reports come from that contract.

## How to use it

Everything below is a prompt you type at the assistant, followed by what it goes
and reads, and what it gives back. The prompts follow the numbering of the
assignment, so you can walk down the task sheet with the assistant.

### Task 1 — Build the initial knowledge graph

| Requirement | Type this | It reads | You get |
|---|---|---|---|
| 1. Design | `讲一遍 schema：为什么把引用建成节点而不是边？哪些字段是属性、哪些成了节点？` | `schema.md` | the four entity types, and the parallel-list trap that forced `TopicAssignment` into existence |
| 2. Build | `重建整个图，报节点数、边数、三元组数，以及缺失值和重复记录怎么处理的` | `graph/stats.json`, `build/02_graph.py` | 19 works, 29 topics, 57 assignments, 23 citation acts, 664 triples |
| 3. Check | `跑七项检查，逐条给结果；C6 那个缺口是多少、为什么留着` | `checks/report.md` | C1–C7 with the numbers, and 18 of 27 explained |
| 4. Query | `跑三个查询，每个说清它走几条关系、回答什么问题` | `results/q1..q3.csv` | 18 rows, 2 rows, 36 rows |
| 5. Present and defend | `给我答辩的顺序：先打开哪个文件，每个文件讲什么` | `DEMO.md` | the five-screen walkthrough |

The three questions in the proposal line up with the three queries:

| Proposal | Prompt | Answer |
|---|---|---|
| A1 which references sit outside the seed's topic set | `哪些引用和这篇论文的主题完全不重叠？是借用还是跑题？` | `q.py q1`, seven of eighteen at distance zero |
| A2 what signals travel with the cited work | `这些引用里有没有撤稿、缺摘要、几乎没人引的` | built into `graph.ttl`, reported in `checks/report.md` |
| A3 tools or authority | `零重叠的引用被当作工具还是权威？` | Task 2, and only for the three that resolve |

The promised check for A3 is its own folder: `task1/eval/`. Ask
`三个人工标注填了没有，现在能报什么` and the assistant runs `eval/score.py`,
which prints the gold column as blocked and gives the agreement between the two
automatic passes.

### Task 2 — Add and check knowledge from text

| Requirement | Type this | It reads | You get |
|---|---|---|---|
| 1. Select documents | `Task 2 选了哪些句子，怎么切成一条条的` | `task2/build/10_type_and_resolve.py`, `eval/acts.csv` | 20 acts, one per sentence-anchor pair, 300 characters each |
| 2. Extract, follow the schema, record rejects | `抽取规则是什么，被拒或不确定的有几条` | `task2/out/typed_citations.csv` | rule types, and the four acts the rule refuses to call a use |
| 3. Standardise and link mentions | `指针怎么解析的，哪些没解析上` | same file, `resolution` column | 11 resolved, 9 outside the corpus |
| 4. Add to the graph, keep the passage | `新加的引用类型存在哪，怎么追回原句` | `task2/out/graph_task2.ttl` | `mapeg:citationFunction` with `mapeg:functionSource` |
| 5. Baseline vs one justified change | `基线和模型差多少，给出混淆矩阵` | `task2/out/task2_metrics.csv` | 16 of 20 agree, four differences all one pattern |
| 6. Revisit the five questions | `五个问题现在能答几个，哪些还是答不了` | both stages' results | three answerable, two waiting on the reference list |

The evaluation procedure in the sheet asks for precision, recall and F1 with
counts of correct, incorrect and missed items. Type
`报 precision/recall/F1，缺什么` and the assistant reports that the human gold
column is empty, so no accuracy exists yet, and gives the sample-size arithmetic:
20 acts put a ±13 point interval on any estimate, and 35 perfect acts are needed
before a 90% lower bound can be claimed.

### When the answer looks wrong

Two follow-ups catch most of it. `这条数字出自哪个文件、哪一行` forces a citation
to an artefact instead of a summary. `把不确定的部分单独列出来` forces the
unresolved set, which is where the honest gaps live: nine references OpenAlex does
not record, four pointers whose sentences name nothing, one taxonomy false
positive.

### If the question is the quality of the extraction itself

"When the answer looks wrong" above is about catching a bad sentence in
conversation. The wider question — is the extraction any good — has its own
report, QUALITY.md, regenerated on every run. Ask
这份输出能不能证明 LLM 可靠 and the assistant opens it. It reports three
tiers: traceability (which computed values carry the rule that made them),
reproducibility (the hash, the deterministic baseline, both passes stored), and
measurement (what the labels support today, and the sample size a reliability
claim would need). The verdict is computed from the files, so it changes when
the files change.

## Layout

| Path | Contents |
|---|---|
| `run_all.py` | the only entry point; `--paper`, `--task`, `--fetch` |
| `core/paths.py` | where a paper's data lives, and how the seed is found |
| `task1/build/` | fetch, build, check, query, A3 |
| `task1/queries/` | three `.rq` files, seed injected at run time |
| `task1/eval/` | the annotated acts, the two passes, the scoring |
| `task2/build/` | typing, pointer resolution, measurement |
| `out/` inside the paper folder | Task 2 output: typed acts, the extended graph, the metrics |
| `papers/` | one folder per paper run by `--paper` |
| `*viz/` | the four figures, each generated by a script |

Each stage has its own README with the method, the numbers and the limits:
`task1/README.md`, `task2/README.md`, and the contract in `INTERFACE.md`.
