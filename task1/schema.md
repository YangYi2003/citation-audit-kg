# Schema and identifiers — Task 1

Three entity types, three relations. Everything below is derived from structured
OpenAlex fields; nothing is read from prose.

## Namespaces

| Prefix | URI | Note |
|---|---|---|
| `mapeg:` | `https://example.org/mapeg/` | this project's terms |
| `cito:` | `http://purl.org/spar/cito/` | **reused**: the citation act is already a class in CiTO |
| `skos:` | `http://www.w3.org/2004/02/skos/core#` | **reused**: `prefLabel` for every human-readable name |
| `xsd:` | `http://www.w3.org/2001/XMLSchema#` | typed literals |

Reusing CiTO and SKOS is deliberate. `cito:Citation` already models “one citation
act, linking a citing entity to a cited entity”, and it already has the two
properties we need, so no local vocabulary is invented for the part that
matters most (Peroni & Shotton, *J. Web Semantics* 17:33–43, 2012).

## Entities

| Entity | Identifier (stable) | Required properties | Source field |
|---|---|---|---|
| **Work** | `https://openalex.org/W…` — the source's own id, verbatim | `skos:prefLabel`, `mapeg:year` | `display_name`, `publication_year` |
| **Topic** | `https://openalex.org/T…` — verbatim | `skos:prefLabel` | `topics[].id`, `topics[].display_name` |
| **Citation** | `https://example.org/mapeg/citation/<sha1(citing|cited)[:12]>` — deterministic from its two ends | `cito:hasCitingEntity`, `cito:hasCitedEntity`, `mapeg:topicOverlap`, `mapeg:band` | built from `referenced_works` |
| **TopicAssignment** | `https://example.org/mapeg/topic-assignment/<sha1(work|topic)[:12]>` | `mapeg:topic`, `mapeg:score` | `topics[].id`, `topics[].score` |

Optional on Work: `mapeg:citedBy` (integer), `mapeg:retracted` (boolean),
`mapeg:venue`, `mapeg:venueId`, `mapeg:hasTopicAssignment` (→ TopicAssignment).

On Citation: `cito:hasCitationCharacterization` → `cito:cites` (the one type
available from structure alone), `mapeg:sharedTopics` (integer),
`mapeg:derivation` (literal, the rule and the script version).

## Relations

| Subject | Predicate | Object | Allowed types enforced |
|---|---|---|---|
| Citation | `cito:hasCitingEntity` | Work | endpoint must be `mapeg:Work` (C3) |
| Citation | `cito:hasCitedEntity` | Work | endpoint must be `mapeg:Work` (C3) |
| Work | `mapeg:hasTopicAssignment` | TopicAssignment | object must be `mapeg:TopicAssignment` (C3) |
| TopicAssignment | `mapeg:topic` | Topic | object must be `mapeg:Topic`; `mapeg:score` must exist (C3) |
| Citation | `cito:hasCitationCharacterization` | `cito:cites` | the term is a CiTO property, not a local one |

Note what is **not** a relation: there is no `Work mapeg:cites Work`. The citation
act lives in the middle, because that is where the distance, the type and the
provenance belong. Answering “which references are topically far” then means
walking `Work → Citation → Work`, which is exactly the multi-hop shape the task
sheet asks for.

## Node or property — the three decisions

1. **The citation act is a node, not an edge property.** A distance of 0.52 and a
   type of `usesMethodIn` belong to the *act*, not to either paper: the same pair
   can be cited twice, in two sections, with two functions. Properties on the edge
   could not express that, and CiTO already provides the class.
2. **Topic is a node, not a string.** Topics are shared across works, so they are
   the join key for Q3. As a string they could only be filtered, not grouped.
   **And the score belongs to the pair, not to either side.** The first version of
   this graph stored `hasTopic` and `topicScore` as two parallel lists — which is
   wrong, because RDF has no order: nothing pairs the third score with the third
   topic. The fix is one node per assignment, `Work → TopicAssignment → {Topic,
   score}`. That is the textbook "a qualified relationship needs a node" case,
   and it is why the schema has four entity types rather than three.
3. **`citedBy` is a property, not a node.** It is a single integer per work, never
   joined on. `band` is likewise a property — but a *derived* one, and every
   citation records the rule that produced it.

## Identifiers and normalisation

- Ids come from the source and are never synthesised from position, so a second
  import overwrites rather than duplicates (`C5` proves this by rebuilding).
- Citation ids are a SHA-1 of `citing|cited`: deterministic, so re-running the
  build produces the same graph byte for byte.
- No case folding or de-punctuation is applied to titles: `skos:prefLabel` keeps
  the source string (truncated to 300 characters), and any comparison uses the id.

## Derived values and their provenance

`mapeg:topicOverlap` = `max` over shared OpenAlex topics of
`(citing topic score × cited topic score)`, rounded to 4 decimals.
`mapeg:band` = `core` if ≥ 0.40, `adjacent` if > 0 and < 0.40, `borrowed` if 0.

Every citation node stores this in `mapeg:derivation`, including the script
version, so a reviewer can change a threshold, rebuild, and diff.

## Ambiguity, and what is left unresolved

- **Missing works.** A cited work that OpenAlex does not return is *not* created
  from the id alone. Today none are missing inside the ring (all 18 resolve), but
  the code keeps the distinction and the report counts it.
- **Preprint vs published.** Detected only as a warning (`C1` flags two works with
  the same label and year). Merging them requires a decision that belongs to
  Task 2's matching step; nothing is merged silently here.
- **References outside the corpus** (479) are counted in `stats.json` as
  `outside_corpus_refs` and never turned into nodes, so the graph never claims a
  fact it cannot back with a record.
- **Topic taxonomy version.** Topic ids are versioned by OpenAlex; the snapshot
  pins one version, and `data/snapshot/README.txt` records the fetch date.

## Deliberately excluded from Task 1

Anything that requires reading text: citation type from the sentence, support of
a claim against the cited abstract, the resolver for `[n]` pointers, the
human-checked evaluation sample. Those are Task 2.
