---
name: delegate-bulk-reads
description: >-
  Load before dispatching the bulk-reader subagent: how to write the prompt and verify its answer.
disable-model-invocation: false
user-invocable: false
license: Apache-2.0
---

# Delegate bulk reads

The `bulk-reader` subagent reads on a small model and returns anchored claims. The file contents
never enter this context, so its answer is all there is to work with. Its own description says when
it is the wrong tool; this covers how to drive it and how to treat what comes back.

**Do not override the worker's model.** The agent file pins it; the `Agent` tool's `model`
parameter would replace that per call. Measured over six runs on a real plugin repository, a larger worker
never wins: on enumerative questions the pinned worker already recalls every fact, so the swap buys
nothing and costs about ten points of saving; on reasoning questions it recovers part of the
missing detail but drops the saving from roughly 60% to 25%, and still omits silently. When an
answer thins out, narrow the question — see below — rather than paying for a bigger reader.

## Procedure

### Delegate above ~400 lines, not above three files

Count lines, not files. The round trip is the prompt plus the reply plus the re-reads below, and
under roughly 400 lines that costs more than reading the files yourself — ten small manifests clear
"three or more files" easily and still lose you tokens. The floor sits near the read guards' own
350-line threshold, which is the same judgement expressed as a hook.

An answer you will verify at many anchors raises the floor further, because each anchor pulls its
own region back in. Checking nineteen anchors in one file re-reads most of that file, which is a
long way to travel to arrive where you started.

### Shape the call

```
Agent(
  subagent_type: "bulk-reader",
  description: "Read auth flow files",
  prompt: """
  QUESTION: Which methods write to the database, and what transaction boundaries do they use?

  FILES:
  - src/service/UserService.java
  - src/db/TransactionManager.java

  Answer only the question. Anchor every claim with path:line.
  """
)
```

**Prefer two narrow calls to one broad one.** Re-sending the same paths with a different question
costs nothing here, since the files go to the worker and never come back — the second call is
priced like the first, not like a re-read. This is the rule that does not carry over from ordinary
delegation, where re-sending context is the expensive part. So when a follow-up question occurs to
you, ask it; do not bundle it into the first call to save a trip you are not paying for.

**Split a "why" into several "wheres".** The worker holds up when the question enumerates — which
of these declare X, does any of this import Y, list every heading — and thins out when the answer
has to be assembled from what it read. It keeps the enumeration and drops a share of the reasoning,
without saying which share. So when your question asks what the code means rather than where
something is, ask for the locations instead and work out the meaning yourself, on lines you have
read.

## Rules

### Trust the anchors, not the prose

The reply is one fenced `yaml` block with four keys: `answer` (each `claim` with its `anchor`,
`path:line`), `no_match` (each `path` with what was `searched`), `uncertain`, and `coverage`
(each `path` with its `lines`).

- **Read the block here, then check its shape.** No Write and no script: the point of the
  delegation is to keep context, so check by reading that the top-level keys are exactly those
  four, that each `answer` item has exactly `claim` and `anchor`, each `no_match` item exactly
  `path` and `searched`, each `coverage` item exactly `path` and `lines`, that `uncertain` is a
  list of strings, and that every `lines` is an unquoted integer. A one-line `{claim: ...}` item
  whose text holds a comma has split into a stray key, so count it as a fault. On a fault, or a
  reply with no block, send the worker one SendMessage naming the fault and asking for the block
  alone, since it still holds what it read. On a second failure, read the reply as text, apply
  the same checks by hand, and say so in the reply. Act on nothing until the block passes.
- **Check no anchor rests on a heading.** A single-line anchor on a Markdown heading line is a
  fault unless the claim begins with that heading's text, `#` marks aside: the reader parked a
  claim it had no line for. Grep the sent `.md` files for `^#{1,6} ` with line numbers and compare
  them with the single-line anchors. Handle the fault as a shape fault above.
- **Read the anchored lines before acting on them.** Before an edit, a refactor, or a claim
  reported to the user, `Read(path, offset=..., limit=...)` the region. These files were never
  seen here, so judging whether the summary "looks right" is not a check. An anchor can point at a
  real line and still describe it backwards — the line number being right is not the claim being
  right.
- **A claim with no anchor is unverified.** Re-delegate with a narrower question instead of
  building on it.
- **Distrust a clean `uncertain`.** Silent omission is the dominant failure mode of a
  summarizing worker: an answer missing a case looks identical to a complete one. This key is
  the worker's own account of its gaps, so it fails exactly when you most need it — an empty one
  has come back from runs that missed a quarter of the real hits. `uncertain: []` on a
  multi-file question is a reason to check, not a reassurance.
- **Treat `coverage` as a claim, never as a count.** Sum the `lines` yourself. Each file usually
  comes back about one line too long, because a trailing newline reads as an extra line. Do not
  let that small familiar error teach you to skim the key. The case that costs you is the other
  one: a worker that read only the first 50 lines of a 300-line file reports `lines: 50`,
  accurately, under an answer that looks finished. Compare each `lines` against the file's real
  length whenever the answer matters — it is the only claim in the reply you can check without
  opening the file.
- **Check every path got a verdict, then confirm with a cheap Grep.** The free check first: the
  paths you sent must equal the paths of the `answer` anchors plus the `no_match` paths, counting
  a path an `uncertain` item names as unreadable as having its verdict there. A sent path in none
  of them was dropped, and a path in them you never sent is a fault. A file may be listed under
  both `answer` and `no_match`, when it answers only part of the question. The path check costs no
  tool call and works on a question with no greppable pattern. Where the question does have one,
  `grep -c` it against the paths you sent and compare with what came back. Do both when `answer`
  is empty, when `uncertain` is empty, and whenever `coverage` quotes a number you have not
  checked.
