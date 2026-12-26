---
name: stress-test-plan
description: >-
  Load this skill when a plan, design, or strategy should be questioned before anyone acts on it:
  every open question in rounds, each with a recommended answer. Trigger on "grill me on this plan",
  "poke holes in this". Not for reviewing a build plan (use ceh-build-plan:review-build-plan).
argument-hint: "[plan-file]"
compatibility: >-
  Needs uv 0.4.19+, which runs scripts/artifact.py to check the stress test's YAML and render its
  Markdown. Without uv the file is saved unchecked and unrendered.
disable-model-invocation: false
user-invocable: true
license: Apache-2.0
---

# Stress-test a plan

Question a plan until every decision it rests on is either settled or named as open, and write the
answers back into the plan. Works on any plan: a code change, a product roadmap, a business
strategy, a document outline. Done means no question remains whose prerequisites are settled, or
the user ends the session, and the plan records the outcome.

## Procedure

1. **Read the plan**: the file given, otherwise the plan in the conversation. If there is no plan,
   stop and say so: this skill tests a plan, it does not write one.
2. **List the questions.** Every decision the plan makes without a stated reason, every assumption
   it does not test, every choice it leaves open, and the riskiest one: "what would make this
   fail?". For each, note which other questions must be settled first.
3. **Split facts from decisions.** A question the files, the code, or the web can answer is a
   fact. Look it up yourself when a few reads or one search settle it. Send a subagent (Agent tool,
   `Explore` for local files, `general-purpose` for the web) only for a fact that needs a wide
   search, several in parallel when they are independent, and fold the answers in. The user is
   asked only what only the user can decide.
4. **Ask a round.** Take the decision questions whose prerequisites are all settled, at most four,
   most consequential first, and ask the user, one decision block per question. Each block lists
   the recommended option first, marked "(recommended)", with its reason on the same line. "Yes", "go with your recommendations", or no objection accepts every recommendation
   in the round.
5. **Update and repeat.** Record each answer, cross off what it settles, add the questions it
   unlocks, and ask the next round. Stop when no question is ready, or when the user says enough.
6. **Write the outcome back, with a verdict.** The verdict is `Done` when no open question is
   left, `Not yet` when one is, and `Cannot judge` when there was no plan to test. Add or update a
   `## Decisions` section in a Markdown plan file, the verdict as its first line, then each
   settled question with its answer and one-line reason, then `## Open` for what is left. A
   `plan/v2` YAML plan takes the decisions and open questions in its own keys and never the
   verdict, because its model allows no other key, so the verdict goes in the reply. In a build
   plan of either format, when building cannot start until an open question is answered, open
   that question with `Blocks building:`, because `ceh-build-plan:implement-from-plan` stops on
   those words and would otherwise build past it. With no plan file, save the same two sections to the topic's one file in
   `.agents_workspace/product/review/stress-test/`, filling `${CLAUDE_SKILL_DIR}/assets/stress-test.template.yaml` per
   the `stress-test/v3` section of `${CLAUDE_SKILL_DIR}/references/stress-test-schema.md`, and put them in your reply
   too, so the settled answers outlive the session. Find the topic's file as the schema's Review
   lifecycle says, and update it as its "Updating a topic's file" says. With none, the file is
   `<YYYYMMDD-HHMMSS>-<topic>.yaml`, started with
   `uv run --script ${CLAUDE_SKILL_DIR}/scripts/artifact.py new ${CLAUDE_SKILL_DIR}/assets/stress-test.template.yaml .agents_workspace/product/review/stress-test/STAMP-<topic>.yaml`,
   which prints the path with the time in place of STAMP, then the template to fill. Without uv,
   take the time from `date +%Y%m%d-%H%M%S` and read the template. The plugin's hook checks the YAML
   on each write, renders the `.md` beside it
   and returns each error to fix. When it says
   the check could not run, or no `.md` appears, run
   `uv run --script ${CLAUDE_SKILL_DIR}/scripts/artifact.py render <file>.yaml`. Never edit the
   generated `.md`. On exit 2 or 3, or without uv, say in
   the reply that the file went unchecked and unrendered.

## Rules

- One decision per question. "Should we use X, and how should Y work?" is two.
- Every question earns its place by changing the plan. Drop a question whose every answer leads
  to the same next step.
- Recommend, do not survey. Give the option you would pick and why, not a neutral list.
- Ask nothing already settled in the plan, the conversation, or a recorded decision, unless a
  fact found in step 3 contradicts it. Then that contradiction is the question.
- With no human to answer (a subagent, a headless run), take every recommendation, record each as
  assumed rather than decided, and list them first under `## Open`.

## Output

```markdown
## Decisions

Verdict: <Done | Not yet | Cannot judge>

- <Question> — <answer>. <One-line reason.>

## Open

- <Question> — assumed <recommendation>, not confirmed (or: blocked on <prerequisite>)
```
