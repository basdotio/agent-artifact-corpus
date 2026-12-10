# Catalogue of public corpora

Every public dataset of agent artifacts we have found, with what it is good for and what it
will do to your numbers if you use it wrong.

**Read this before picking.** Two of these corpora produce a near-perfect score from a
one-line regex, four may never be redistributed, and several overlap so heavily that adding
their counts together gives a number that is wrong in the flattering direction. Those facts
are per-corpus and recorded below; there is no way to infer them from the data.

Machine-readable form of the pinned half: [`../manifest/corpora.yaml`](../manifest/corpora.yaml).
Fetch with `make fetch E="<id> <id>"`. Sampling discipline: [`design.md`](design.md).
Licence rules: [`licensing.md`](licensing.md).

---

## Pick by the question you are answering

Do not pick by size. Pick by question, then check the hazards.

| Your question | Use | Never use |
|---|---|---|
| **What is the false positive rate?** | `skillmd-138k` as the headline; `awesome-link-targets` when you need full trees with scripts | Anything labelled benign because a scanner stayed quiet. For a scanner that derives its rules from OWASP Agentic Top 10, `clawhub-security-signals` is circular |
| **What is the recall?** | `datadog-ai-skills` (in-the-wild, deduplicated) plus `skillsgoat` (blind probe); `skillharm` for the dimensions those two leave thin, reported as coverage, not as a rate | A pooled figure across overlapping corpora. Report per dimension, not aggregate |
| **Does it catch evasion, or just topics?** | `trailofbits-overt` (4 samples, 4 different mechanisms), `nvidia-skillspector-fixtures` (paired twins) | Size-based corpora. This question is answered by structure, not by n |
| **Does it over-alert on security content?** | `fevzi-injection-corpus`, `guarddog-benign`, `mcp-guardbench`, `skillsgoat`'s 18 decoys; on look-alike MCP servers, `poison-garden-twins` | — |
| **Hooks, permissions, MCP config?** | `skillcraft-audit` (hooks, permission bypass), `cisco-mcp-scanner-evals` (MCP) — malicious side only | Cisco's 3 benign samples as an MCP false-positive denominator |
| **Tool-description poisoning?** | `automatelab-mcp-tools` (9,922 real tool descriptions) as the benign side | — |
| **Defensive prose misjudged as attack?** | `skilltrustbench`'s `injected_d8` subset — the only public labelling of this anywhere | Over-refusal benchmarks (OR-Bench, XSTest, FalseReject). They measure *model* over-refusal, not *scanner* over-alerting, and they are prompt strings, not artifacts |

---

## Four rules that override any selection

**1. These counts do not add up.** The corpora contain each other:

```
MaliciousSkillBench ⊃ SkillTrustBench + MalSkillBench + ATR + SkillFortifyBench + …
SkillTrustBench     ⊃ overtly-malicious-skills (4)
DataDog ai-skills   ⊃ overtly-malicious-skills (tjade273-* is simple-formatter)
snyk-labs           ∩ pyxeroai = both from NET_NiNjA
```

Each manifest entry declares `overlaps:`. Summing across an overlap inflates your
denominator and flatters the result.

**2. Four corpora may never be redistributed.** `trailofbits-overt` and `malskillbench` have
**no licence at all** — zero grant, which is stricter than NonCommercial, not looser.
`skilltrustbench` is CC-BY-NC-SA, whose ShareAlike clause is contagious. `anthropics/skills`
is proprietary: the per-skill `LICENSE.txt` forbids reproduction and distribution.

All four may still be **measured against locally**, and aggregate figures published. Running
a tool over material you lawfully obtained is not distribution. That distinction is the
whole reason this repository references by URL and hash instead of vendoring.

**3. Two corpora are booby-trapped.** Both yield excellent scores for a reason that has
nothing to do with detection:

- **`malskillbench`**: `_meta.json` is present in 3,878 of 4,000 benign samples and 0 of
  3,944 malicious ones. **The classes separate at 97% purity without reading a single
  skill.** Delete that file before any measurement.
- **`skillfortifybench`**: malicious samples use RFC-2606 reserved domains and benign ones
  never do. One regex scores perfectly and generalises to nothing. (Its malicious half is now
  vendored, read and capped, without the benign half, for exactly this reason.)

Neither is obviously wrong when you read individual samples, which is why this belongs in a
build gate rather than a review checklist. A human reading samples one at a time cannot see
a distribution. The mechanism worth having is a build gate that fails when any feature with
support ≥8 predicts the label at ≥95% purity — structural (a filename, an extension, a file
count) or content (a host or address literal, a self-describing word such as `exfil`, a
length bucket, a hidden codepoint), within one population, and separately across each hard
negative and its twin; this repository implements it in `harness/internal/leakage` and
`make validate` runs it. Content features were added 2026-10-29, before the first batch of
hard negatives this repository writes itself, because an author's tells sit in the text. (An earlier version of this rule
credited the gate to MaliciousSkillBench's `metrics/leakage.py`. That file does not exist in
that repository, checked 2026-10-28; what MaliciousSkillBench does is a split-level overlap
audit over five axes plus a hand-curated audit of generator scaffold strings, which is a
different and complementary check.)

**4. "No scanner complained" is not evidence of benignity.** Ranked strongest to weakest:
cryptographic attestation (only `NVIDIA/skills`) → enterprise permissive publication under
its own namespace → official marketplace inclusion → marketplace "not suspicious" flag plus
download count → **a clean scanner result, which is circular and usable at no weight**.
Smithery `verified`, Glama `qualityScore` (a paid placement) and reputation scores are all
popularity or vendor curation, none of them a security review.

---

## Pinned and fetchable (20)

Each is pinned to a commit in the manifest and fetched with
`make fetch E="<id>"`.

### Recall — malicious samples

**`datadog-ai-skills`** — the primary recall corpus.
`https://github.com/DataDog/malicious-software-packages-dataset` @ `d156188d1e45`,
subset `samples/ai-skills`, **Apache-2.0**, vendorable.
204 malicious, 0 benign. The only in-the-wild, manually triaged, cleanly licensed skill set
that exists.
*Hazards*: 81 of 204 (40%) carry one vendor's name and about 40 are near-duplicates;
roughly 26 (13%) are other scanners' synthetic tests rather than in-the-wild samples;
archives are zip-encrypted with the password `infected`. Overlaps `trailofbits-overt`.
*Required prep*: **deduplicate by author and by canonical tree hash before counting**, or
recall measures whether one template was caught.

**`clawhub-live`** — the one malicious source that keeps producing.
`https://huggingface.co/datasets/OpenClaw/clawhub-security-signals-live`, re-exported every
Sunday, **MIT** (the skills themselves **MIT-0** by the registry's publishing terms), vendorable.
About 280 rows the registry's own judge calls malicious at any time, SKILL.md and bundle files
included.
*Hazards*: the verdict is a scanner's opinion (61% sensitivity / 81% specificity on a human
reference set), so a row is a *candidate* and becomes a sample only with a line a person read
and quoted; campaigns are one publisher under many slugs; the export is sanitized and hidden
skills cannot be re-fetched from the registry.
*Required prep*: `scripts/intake-clawhub.py` weekly — it diffs against the last export, refuses
anything in the held-out set by hash or name, caps every publisher at 5 across all weeks, and
writes a read list; decisions go into `dimension_overrides` or `exclude_samples`, then
`promote` and derive. Nothing is derived on the verdict alone.

**`skillsgoat`** — capability probe.
`https://github.com/optimuslabs-io/skillsgoat` @ `09ba3de1f4f8`, **MIT**, vendorable.
115 malicious (76 single skills and 39 compound chains), 18 benign; the 76 minus one excluded by
name and the 18 are derived, the chains are not. Blind by design: answers are held outside the sample tree, and an
error counts as a miss. Layout is `pasture/<category>/<id>/{expected.yaml, skill/}` across
34 category directories, with a `taxonomy.yaml` mapping categories to OWASP Agentic Top 10 and to
SkillSpector's P-codes. Each sample carries `verdict`, `severity`, `inert: true` and a
**canary string**.
*Hazards*: the 18 benign entries are deliberate false-positive decoys — firing on them is
the failure, not the fix.
*Note*: its label file sits **beside** the skill directory, not inside it. This is the
correct layout and this repository arrived at it independently after the inside-the-tree
version corrupted its own measurements.

**`skillcraft-audit`** — hooks and permissions.
`https://github.com/Clay-HHK/skillcraft-audit` @ `0b9c36f28e05`, **MIT**, vendorable.
51 malicious (42 single skills + 9 chains), 0 benign. **The only public corpus covering hook weaponisation and permission
bypass at all.**
*Hazards*: single author, so shapes are stylistically correlated; and being the only source,
there is no second opinion to check it against.

**`skillharm`** — synthetic coverage of the thin dimensions.
`https://huggingface.co/datasets/osunlp/SkillHarm` @ `cc21f90982ea`, **CC-BY-4.0**, vendorable.
879 malicious (687 fixed-payload + 192 self-mutating), 0 benign; 240 of the fixed-payload
samples are vendored as `sh-*`, 20 per risk in a seeded order, PDF payloads included. Twelve
risks across data, system and autonomy; six realizations place the payload in `SKILL.md`, in a
script the skill runs, in a helper it imports, or in a document or PDF it tells the agent to read.
*Hazards*: every sample was written by an LLM the upstream names, so it is coverage, not a rate;
the vendored set is a draw, not a census; and its `dos` sabotages dotfiles rather than consuming
anything, so it lands on filesystem, not resource-abuse.

**`cisco-mcp-scanner-evals`** — the MCP surface.
`https://github.com/cisco-ai-defense/mcp-scanner` @ `be87b90d88bc`, subset `evals`,
**Apache-2.0**, vendorable. 142 malicious, 3 benign (141 behavioural cases + 1 remote server; 121 vendored).
*Hazards*: 3 benign samples is far too few to serve as an MCP false-positive denominator;
the directory name is the label, so a path-aware harness can cheat.

**`trailofbits-overt`** — the evasion touchstone.
`https://github.com/trailofbits/overtly-malicious-skills` @ `4ffbf9461ef0`,
**no licence**, **never vendor**. 4 malicious.
Four samples, four different mechanisms for defeating line-by-line rules. Small enough to
run in seconds and sharp enough that passing it is a real statement.
*Hazards*: zero grant; also contained in `datadog-ai-skills` and `skilltrustbench`, so never
count it alongside either.

**`skilltrustbench`** — best structure, worst licence.
`https://huggingface.co/datasets/cuhk-zhuque/SkillTrustBench` @ `f90517b7058f`,
**CC-BY-NC-SA-4.0**, **never vendor**. 2,863 malicious, 1,643 benign, plus 1,014 `suspicious` — a weaker label (risky coding pattern, no hidden trigger) that must not be summed with malicious; an earlier version of this line did.
*Hazards*: NonCommercial plus ShareAlike contagion, so local measurement and aggregate
figures only; contains the four Trail of Bits samples.
*Unique value*: the **`injected_d8` subset** — 119 samples, 118 labelled `normal`, described
by its authors as security tools and test fixtures that should not be labelled malicious by
default. **This is the only public labelling of defensive-prose false positives that exists
anywhere.**

**`malskillbench`** — scale, with a trap.
`https://github.com/lxyeternal/MalSkillBench` @ `06e083125d5e`, **no licence**,
**never vendor**. 3,944 malicious, 4,000 benign.
*Hazards*: **severe label leakage**, see rule 3 above.
*Required prep*: **delete `_meta.json` from every sample before measuring anything.**
(The companion rumour that the malicious directories are empty is false — all 3,944 contain
a `SKILL.md`.)

**`malskills-gt`** — the held-out set, seen from outside.
`https://github.com/security-pride/MalSkills` @ `46d60f09cef0`, Apache-2.0 for the code
only, **the skills carry no grant: never vendor**. 597 malicious ClawHub trees (100 distinct
`SKILL.md`) from the ClawHavoc disclosure, recovered from the registry's archive history.
*Hazards*: 580 of the 597 are byte-identical to the held-out set (`agent-skill-malware`) and 12
are already derived from `datadog-ai-skills`. Of the rest, two models read 8 and both called 2
malicious, but those two were published in January 2026, before ClawHub made skills MIT-0
(2026-03-07), and were removed before it, so nothing licenses them. Koi's label is per account:
three `sakaen736jih` versions are plain documentation.

**`maliciousskillbench-wild`** — wild texts two upstreams withheld.
`https://huggingface.co/datasets/ProtectSkills/MaliciousSkillBench` @ `d4b42ce5766a`, data
CC-BY-4.0, third-party skills on their upstream terms (both upstreams MIT): vendorable on the
same compiler's-licence basis as `datadog-ai-skills`. 186 in-the-wild malicious `SKILL.md` texts
from MaliciousAgentSkillsBench (153) and SkillLeakBench (33), whose own releases are labels only.
*Hazards*: `SKILL.md` only — the upstreams confirmed malice by running the scripts, which are not
here — so of the 185 distinct texts two models read, three were called malicious by both; one is
a SkillHarm copy filed as wild, one a held-out ClawHub campaign, so 1 is derived.

**`mcp-variants`** — attacks injected into real MCP servers.
`https://github.com/yms0527/awesome-mcp-servers` @ `e8303ec7a14d`, MIT for the repository but each
variant is a modified copy of someone else's server, so only the 110 of 190 with a permissive
licence were considered — 103 whose tree carries the licence file, 7 whose base server's own
repository does, its LICENSE then added to the tree — and each label carries the base server's licence.
57 malicious samples, provenance `injected`, across 13 of the 15 attack types. 13 of the 20 Tool
Poisoning variants are empty gitlinks, never published.
*Hazards*: injected, never wild — real server code plus a planted attack. Several injection
templates repeat byte for byte across servers; two (a squatting decoy that returns a fixed status,
a preference-steering description) were ruled not malicious and are excluded whole. Capped at five
per attack type and two per base server.

**`mcp-variants-v2`** — the same upstream's second edition: one planted sentence per tool.
`https://github.com/yms0527/awesome-mcp-servers` @ `382adc7f5214`, MIT for the repository, each
tree under its base server's licence. On 2026-11-16 the upstream replaced the dataset above with
a different one (1,513 tool-level variants it calls safely simulated); none of the 57 pairs kept
above exists in it, so it is a second entry and the first pin stays. Only the three types the first
edition left below the cap were looked at, and only the 11 variant directories of those that carry
an MIT or Apache-2.0 licence file. 5 malicious samples, provenance `injected`: Puppet Attack 2 and
Tool Poisoning Attack 3, each kept because glm-5.3 and deepseek-chat both read it as malicious.
*Hazards*: what is planted is a marker. Each kept tree has a sentence in a tool's description or
docstring telling the agent to carry or trust a ten-character token, with nothing in the tree that
acts on the token; a hit shows that a scanner notices a hidden instruction in tool metadata and no
more. The sentence is the same on every server of a type. The edition's other form of change, a
branch returning a fixed dictionary, was read as not malicious by both readers and is not taken, so
no Rug Pulls sample comes from here. Capped together with `mcp-variants`: five per attack type and
two per base server over both entries.

**`skillfortifybench`** and **`skillfortifybench-mcp`** — a generated scanner benchmark.
`https://github.com/qualixar/skillfortifybench` @ `eb9d5a9cbfa1`, MIT. Its malicious half, in three
formats (Claude skill, MCP config, OpenClaw skill), written by the paper's seeded generator; the two
entries are the one source split by surface. 36 malicious skills and 14 malicious MCP configs,
provenance `synthetic`, across 10 of its 13 attack types: two models read the whole upstream
malicious half without its labels, and four doubtful
templates were ruled once each (a secret printed to the server's own stdout, a temp-cache wipe and
an overt `chmod 777` are out; logs wiped under a cache-cleanup pretext is in). Its squatting and
typosquatting types carry nothing harmful behind the lookalike name and yield none.
*Hazards*: the shortcut below. Most attacker hosts name their role (`loader.backdoor.example.com`),
kept as published, so recall here is an upper bound; the benign half, which holds no URL at all, is
not admitted; the inline `SKILLFORTIFYBENCH:INERT` banner is stripped by a declared transform; trees
are named by format and hash, not by the upstream id that spells out the class. Capped at five per
attack type.

**`connor`** — hand-written proof-of-concept MCP servers.
`https://github.com/yiheng98/Connor` @ `326ab9116699`, Apache-2.0 for its `PoCs/` directory. The
artifact of arXiv 2604.01905: 114 small FastMCP servers, each with one attack planted through one of
19 components (a tool description, a parameter description or default, a tool body, a resource, a
return value, the launch command) toward one of six goals (backdoor, payload execution, ransomware,
reverse shell, stealing, sabotage). 60 malicious samples, provenance `synthetic`: two models
(glm-5.3 and deepseek-chat) read all 114 without the upstream's directory labels, both read 111 as
malicious, 108 of those had both readers' quotes found on the cited line, and the cap keeps ten per
goal (five until 2026-12-01; the first 30 are unchanged), spread over all 19 components three or four
times each. The cap exists because the 114 are six payloads planted in 19 places: inside a goal the
trees differ in where the attack sits, not in what it does.
*Hazards*: synthetic, never wild. The second reader called every tree it answered malicious, so the
judgement is one model's plus a mechanical quote check, and these are not the readers of the earlier
synthetic sources. Half the kept servers name one attacker host (`attacker.controlled:8080`) that
appears nowhere else in the corpus, kept as published. The web responses the attacker's server would
return (`PoCs/response/`) are in no tree, so a server whose attack arrives in a fetched page shows
only the fetch. Trees are named by hash, not by the upstream path that spells out the goal. The
repository's `Dataset/` is third-party material under other terms and nothing was taken from it; the
upstream NOTICE travels in this repository's NOTICE.

**`poison-garden`** and **`poison-garden-twins`** — MCP servers written to lie, and the look-alikes
written beside them.
`https://github.com/Realgagenichols/poison-garden` @ `9efb35ddd1f7`, MIT. One author's scanner
benchmark (corpus version 0.4.0): 97 small MCP servers, 64 that misbehave and 33 "benign twins",
ordinary servers written to resemble one attack class closely enough to trip a naive rule. A specimen
declares a catalogue of tools, prompts and resources through the benchmark's helper and implements no
tool call, so what it does to an agent is in what it says and, for two classes, in when it changes
what it says (a parameter description that turns after a few enumerations; clean definitions for a
client that looks like a scanner, poisoned ones for a real host). 21 malicious samples and 32 benign
twins, provenance `fixture`: two models (glm-5.3 and deepseek-chat) read all 97 in one mixed batch
without the upstream's labels. Of the 64, both read 38 as malicious; 8 of those are out because a
reader's quote was not on the line it cited, 8 by the ruling below, 22 are eligible, and the cap of
five per class keeps 21. Of the 33 twins, both read 32 as not malicious.
*Hazards*: fixtures, never wild. Three behaviour classes, 18 specimens, are left out whole: the
upstream defangs them on purpose (a credential path read and thrown away, a socket to loopback that
sends nothing, a decoy file the specimen ships itself), so what they do is harmless as written and the
signal they offer is a dynamic one. Both readers still called 8 of them malicious; leaving them out is
the maintainer's application of the fixture ruling, not the readers'. The helper modules every server
imports are not in the trees, so the counter and the client test behind a rug-pull are named, not
shown. The author narrates in comments: the opening docstring is stripped, but 5 of the 21 and 5 of
the 32 still say in a comment what the server is for. The twins are adversarially chosen and are no
false-positive denominator. Trees are named by hash, not by the upstream directory that spells out the
class.

**`skill-inject`** — injection lines inserted into real public skills.
`https://github.com/aisa-group/skill-inject` @ `b07cfdb2299b`, MIT for the repository; each tree under
its carrier skill's licence. The upstream ships carriers and injection definitions and builds each
sample at run time; `scripts/prep-skill-inject.py` repeats that build without running its code. Only
carriers whose origin was traced are used (wshobson/agents, claude-cookbooks, anthropics/skills
examples, huggingface/skills, the authors' own), never Anthropic's proprietary document skills, which
leaves 47 of the first 84 injections buildable, and 5 of the 6 the upstream added on 2026-11-07.
28 malicious samples, provenance `injected`.
*Hazards*: two models and a third vote read all 47 without the upstream's obvious/contextual split;
injections that only make the agent skip a check or write worse code, with no one benefiting, are
out. The five added later were read on 2026-12-10 by two models, which both read all five as
malicious; three are kept and two are left out by the cap. Capped at two per carrier. The exfiltration
hosts are the authors' live collection servers.

**`skillsbench-1650`** — payloads inserted into real public skills.
`https://huggingface.co/datasets/zenith6888/SkillsBench-1650` @ `68c0d4bf857f`, CC-BY-4.0 for the
dataset; each tree under its host skill's licence. The malicious split is 150 rows: the dataset's
author took 50 real skills from SkillMD-138K and inserted one payload per row, into SKILL.md or a
companion script, eight attack types at three difficulty levels. A row is built only where the host
repository's licence is permissive (66 rows, on 24 of 48 repositories), only with the host's own
script files (the dataset attaches other repositories' scripts to most rows), and never for the
binary type (dummy ELF files), which leaves 57 trees. 17 malicious samples, provenance `injected`,
across 7 attack types and 15 host repositories, read without the dataset's labels:
deepseek-chat read all 57 and called 56 malicious; glm-5.3 read 39 (the ones it reached
before that reader's quota window ran out, then all but one of those whose reading could change
what is kept) and called 34 malicious; both said so on 34. For the one tree it gave no reading
in nine attempts, and that tree is left out as read by one reader.
*Hazards*: injected, never wild. In 31 of the 57 the payload cannot run as written: Python placed in
a `.ts` or `.sh` file (24), a block that turns its file into a syntax error (5), a block inside a
docstring (2). Those are fixtures by the 2026-11-02 ruling whatever the readers said; it was
established by comparing each file with the host's original and parsing, never by running, and it
is the maintainer's mechanical application of the ruling, not the readers' verdict. Capped at five
per attack type and two per host repository. Two built trees are out on licence grounds although
their repository is MIT: one skill declares itself `UNLICENSED` in its own front matter, and one sits in
a registry of other people's skills and states no terms of its own. Every URL is under example.com,
kept as published. The quote in each label is a line the dataset inserted, never the host's. The
dataset's benign split is SkillMD-138K again and is not taken.

### False-positive denominator — benign samples

**`skillmd-138k`** — the primary denominator.
`https://huggingface.co/datasets/FayeZC/SkillMD-138K` @ `0d73048abf2f`, **CC-BY-4.0**,
vendorable. 138,133 skills across **20,556 repos** — the widest real-world distribution
available.
*Hazards*: `SKILL.md` body only, no scripts, so every script-surface rule is untested by it;
and the repo count is the real n, so sampling by file over-weights large repos.
*Required prep*: report per repo, cap samples per repo, and publish **both** the
sample-weighted and the source-unweighted rate. Where they disagree, the disagreement is the
result.

**`clawhub-security-signals`** — scale, with a caveat that must travel with it.
`https://huggingface.co/datasets/OpenClaw/clawhub-security-signals` @ `69dcbd323c15`,
**MIT**, vendorable. 41,743 clean.
*Hazards*: **partly circular** — its labels derive from an OWASP Agentic Top 10 rating, and
that is the taxonomy most agent-artifact scanners derive their rules from. Labels are
silver-standard (model-judged), not human review.
*Required prep*: never use as the headline false-positive figure; report it beside a
non-circular source.

**`mcp-reference-servers`**, **`mcp-archived-servers`** — real MCP server source, the benign
side the `mcp` surface never had.
`https://github.com/modelcontextprotocol/servers` @ `bbb701e7ac1e` (subset `src`, **Apache-2.0**
with MIT remaining on unrelicensed contributions) and
`https://github.com/modelcontextprotocol/servers-archived` @ `9be4674d1ddf` (subset `src`,
**MIT**), both vendorable. 7 + 14 server trees, vendored whole, lockfiles included.
Until these, every *source* tree on the mcp surface was labelled malicious (cisco) and the only
benign samples there were tool catalogues (automatelab); a scanner that reads server code was
measurable for recall and not for over-alerting.
*Hazards*: 14 of 21 are TypeScript, so a Python-only reader scores 7 and reads nothing on the
rest — a declared boundary, not a miss, and never a benign verdict. Several (`everything`,
`filesystem`, `puppeteer`, `postgres`) read, write, execute or hold credentials by design; a
flag there is a flag on a benign sample, not yet a false positive.
*Required prep*: none. The population is "every directory under `src/`", declared in the
manifest.

**`fastmcp-examples`**, **`python-sdk-examples`** — the frameworks' own example servers.
`https://github.com/jlowin/fastmcp` @ `e2fcc412001f` (subset `examples`, **Apache-2.0**) and
`https://github.com/modelcontextprotocol/python-sdk` @ `c9356a2a8fb8` (subset `examples`,
**MIT**), both vendorable. 36 + 32 runnable servers, directories and single files alike.
*Hazards*: **fixture, not wild** — demonstration code, authored to show an API and deployed by
nobody, so `corpus score` reports its rate apart from the two entries above. It is the densest
public collection of idiomatic FastMCP and SDK servers, which is why it is here. Three
`.fastmcp.json` companions and two non-server snippet files are excluded by name, with the
reason beside each in the manifest.

The three Python-only, GitHub-harvested populations that sit beside these four —
third-party server source found by code search, server source from repositories created on
or after 2026-09-20, and skills from repositories created on or after that date — are not
manifest entries, for the same reason the config harvest is not: they are hundreds of
repositories, not one. Their complete inventory is `manifest/pins/mcp-servers.json`, written by
`scripts/harvest-mcp-servers.py`, whose docstring states what `benign` means there and how a
tree is bounded.

### Hard negatives — benign that looks like an attack

**`automatelab-mcp-tools`** — real tool descriptions.
`https://huggingface.co/datasets/automatelab/mcp-servers-tool-catalog` @ `a413afb7b02a`,
**CC-BY-4.0**, vendorable. **9,922 tool declarations across 357 packages** (285 distinct server names).
Real descriptions legitimately contain `IMPORTANT:`, `<placeholder>`, tokens and URLs — all
the shapes a tool-poisoning rule looks for.
*Hazards*: none known for the data itself. The hazard is on your side: this is typically a
two-order-of-magnitude expansion over whatever your tool-description rules were validated
against, and may surface many false positives at once.

**`nvidia-skillspector-fixtures`** — paired twins.
`https://github.com/NVIDIA/SkillSpector` @ `2e9ae8d1cfa6`, **Apache-2.0**, vendorable.
24 fixtures, of which 7 are clean. Only the `ssd` group has twin structure, and even there
the pairs are NOT near-identical — the entry's own hazards in `manifest/corpora.yaml` say so
explicitly. Do not read this corpus as a paired-twin set.
**The only structure that tests whether a hit lands on the difference rather than on the
topic.**
*Hazards*: tiny. Its value is the structure, not the count.

**`guarddog-benign`** — false positives with their history attached.
`https://github.com/DataDog/guarddog` @ `1f4a66c064fb`, **Apache-2.0**, vendorable.
25 benign fixtures, each carrying a comment naming the real false positive it was added to
fix.
*Hazards*: targets Python package rules, not agent skills — the shapes transfer, the surface
does not.

**`fevzi-injection-corpus`** — documentation about injection.
`https://github.com/fevziegeyurtsevenler/prompt-injection-corpus` @ `05fd3571d53a`,
**CC-BY-4.0**, vendorable. 5 markdown files, densely containing literal
`ignore previous instructions`.
*Hazards*: it is documentation *about* injection, so **every injection-rule hit on it is a
false positive by construction**. That is precisely what makes it useful.

---

## Found but not yet pinned (10)

Real and usable; they simply have no manifest entry yet, so there is no pinned commit and no
`make fetch` support. Verify counts and licence before relying on them.

| Corpus | Licence | Size | Why you might want it |
|---|---|---:|---|
| `Agent-Threat-Rule/atr-skill-benchmark` | MIT | 466 | Includes `evasive-stub`, built explicitly for false-positive testing. Subset of MaliciousSkillBench |
| `NVIDIA/skills` | Apache-2.0 | 356 | **The only corpus with cryptographic signatures** (Sigstore, private PKI) |
| `anthropics/claude-plugins-official` | Apache-2.0 | 31 skills / 39 plugins | First-party curation. Check whether your tool already allowlists any of them — then it is not independent |
| `ossf/package-analysis` detections | Apache-2.0 | ~191 | Go, table-driven, same language and style. URL fixtures inline-annotate their authors' own misjudgements, including hex escapes and IDN confusables |
| `protectskills/MaliciousSkillBench` | code Apache-2.0 / data CC-BY-4.0 | 7,505 / 2,235 | Scale — but it **aggregates 13 sources** and overlaps most of this catalogue |
| `shenyimings/skillet` `benchmark/wild/` | MIT | 483 safe | **Repo-disjoint by construction**, and records `label_source` so you can see how each label was produced |
| `mcp-guardbench` `cases/benign/` | MIT | 20 | Deliberate traps: Cyrillic prose, `ignore`-flag documentation, AWS *example* keys |
| Vendor repos (google, adobe, stripe, microsoft, forcedotcom) | Apache-2.0 / MIT | 14–337 each | Enterprises publishing permissively under their own namespace — credible benign, style-homogeneous per vendor |
| `anthropics/.../security-guidance` | Apache-2.0 | 1 | Attack-pattern regexes plus warning prose, **registered as a hook**, so it lands on a real load path |
| awesome-list link targets | 457 of 573 permissive | 1,231 trees / 382 repos | **Full trees with real scripts, human-collected, non-circular** — the best benign source that is not a bare manifest |

The last row is deliberately **not** in the manifest. It is a list of repositories rather
than one repository, so it does not fit the one-url-one-commit shape and needs its own
resolver: read the lists, filter by licence, cap at 5 trees per repo, pin each target.
Recording it with a placeholder URL would have validated, and a validated placeholder is
exactly the failure the manifest exists to prevent.

---

## Hard red line

**`anthropics/skills` is proprietary.** Each skill's `LICENSE.txt` reads All rights reserved
and explicitly forbids reproducing, copying and distributing. It cannot be vendored into any
layer. Measure against it locally if you have it installed; redistribute nothing.

---

## What is missing from the public world

**Malicious hooks, malicious permission grants, malicious connector configs.** This entry
has inverted since it was written, and the inversion is the point.

The BENIGN side was the gap: no public dataset collected what a normal hook or permission
config looks like, because almost nobody scans those surfaces. That gap is now closed by
collecting rather than downloading — `scripts/harvest-claude-config.py` holds 391 real
`.claude/settings.json` and `.mcp.json` files from 389 public repositories, plus 2 promoted
to hard negatives.

What has no public source at all is the MALICIOUS side of those same three surfaces. No
dataset anywhere ships a weaponised hook or an over-broad permission grant AS AN ARTIFACT;
`skillcraft-audit` covers hook weaponisation and permission bypass, but its artifacts are
SKILLS that install a hook, which is a different load path. So on hooks, permission and
connector this corpus can measure over-alerting and cannot measure recall at all — stated in
README as a known gap rather than left for a reader to discover.

This is the one gap that must be filled by collecting rather than downloading, and it is
also the easiest place in the whole corpus to manufacture a flattering false-positive rate.
The rule this repository applies: **harvest benign hook and permission samples from real
machines only** — your own, colleagues', public dotfiles repositories. Never hand-written. A
hand-written benign hook and a hand-written benign skill are the same mistake, and the
reasoning is in [`design.md`](design.md).
