---
name: write-project-listing-text
description: >-
  Load this skill when writing the public pitch of a repo, package, or product: README first
  screen, repo description and topics, package keywords, listings. Trigger on "make this repo
  findable", "improve the pitch", "GitHub topics", or a first publish. Not for keeping a README
  accurate.
disable-model-invocation: false
user-invocable: true
compatibility: >-
  Uses uv 0.4.19+, which runs scripts/read-handoff-files.py with Python 3.10+, pydantic 2 and PyYAML,
  to check a VISION, PRD, BUSINESS_PLAN or EVIDENCE YAML and print what the text needs. Without uv
  they are read unchecked.
license: Apache-2.0
---

# Write project listing text

Every internet-exposed text surface (GitHub, PyPI, npm, a marketplace, a search result) shows an
excerpt, and the excerpt decides whether anyone clicks. Search engines and AI engines index the
same words humans skim. Done means every surface carries the same excerpt-ready one-liner and
states its scope facts explicitly. This skill governs findability, not accuracy.

## Procedure

1. **Read the product handoff files.** When the repo has them, read them before writing, because
   they hold what earlier stages settled. Take from them what they answer rather than asking. Many
   projects have a vision and a PRD and no business plan. Run
   `uv run --script ${CLAUDE_SKILL_DIR}/scripts/read-handoff-files.py <repo>/.agents_workspace/product`,
   which checks all four and prints only the fields below. Do not open the files themselves:
   - `VISION.yaml` gives what the product is and is not (`identity`) and why it exists (`vision`).
   - `PRD.yaml` gives who each feature is for and what makes them need it (`features.<n>.user`).
     Describe a feature as existing only when its `status` is `built`.
   - `business/BUSINESS_PLAN.yaml` gives the user, the problem and the differentiator
     (`sections.target_customer.body`, `sections.problem.body`, `sections.value_proposition.body`),
     and wins over the other two on them. Its `sections.go_to_market.body` says where that audience
     is and what reaches them: use it to choose the surfaces and the words. Its prices, targets and
     test results stay out of public text.
   - `EVIDENCE.yaml` bounds every claim about what the product does or how well it does it (tested,
     fast, secure, usable). State only what the printed `claims` list, which are those of its newest
     run (`runs.0`) whose area is `passed`, and nothing about an area under `say_nothing_about`.

   A statement marked `[assumed]` is not settled: confirm it with the author or leave it out. When a
   file is `not found`, carry on from the others and the repo, and without `EVIDENCE.yaml` say which
   claims rest on nothing proven. Where the output names a file to read, an `.md` with no YAML or a
   version it cannot check, take the same fields from that file. On exit 1, stop and report the
   errors it lists. On exit 2, without uv, or when the command is denied, read those fields from the
   files that exist, per `${CLAUDE_SKILL_DIR}/references/vision-schema.md`, `prd-schema.md`,
   `business-plan-schema.md` and `evidence-schema.md`. Say in the reply which files went unchecked.

2. Write the excerpt: the first ~160 characters of any description, and the first paragraph of any
   README, are what gets shown and quoted. They must contain, in plain searched nouns:
   1. **What it is**: the category noun ("a Python rate-limiting library", "a Claude Code plugin").
   2. **Who or what it is for**: the user or problem.
   3. **The differentiator**: the one fact that separates it from the ten alternatives.

   Bad: `Lightning: supercharge your workflow.`
   Good: `Lightning: a Python rate-limiting library for asyncio services, with per-tenant quotas
and zero external dependencies.`

   A clever name with no category noun in reach is unfindable: nobody searches your project's name
   before they know it exists.

3. Fix one canonical one-liner and reuse it **verbatim** on every surface: GitHub repo
   description, README first line, manifest `description`, landing hero. Paraphrase drift across
   surfaces splits the signal: engines see three weak descriptions instead of one strong one, and
   AI engines quote whichever they crawled last.
4. Walk the surface checklist and fix each surface the task touches:

   | Surface                                       | What matters                                                                                                                                                                              |
   | --------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
   | GitHub repo                                   | Description = the one-liner. Topics: the terms people actually search, lowercase, specific over broad (`rate-limiting`, not `python`)                                                     |
   | README first screen                           | Title + one-liner + a 3-line what/why + the install command, all before badges, ToC, or architecture diagrams                                                                             |
   | PyPI (`pyproject.toml`)                       | `project.description` = the one-liner; `keywords`; accurate classifiers (Python versions, license, dev status); README renders as the long description, its first screen is the PyPI page |
   | npm (`package.json`)                          | `description` = the one-liner; `keywords` array with searched terms                                                                                                                       |
   | Marketplace listings (incl. plugin manifests) | The description is also the trigger/matching surface. Front-load the verbs and nouns a matcher scans for                                                                                  |

5. Apply the GEO rules (writing for AI engines) to every paragraph you write:
   - **Extractable claims.** Full "X does Y" sentences that survive being quoted alone. Numbers
     over adjectives: "handles 10k req/s on one core", not "blazingly fast".
   - **State scope facts explicitly**: supported versions, platforms, what it does _not_ do.
     These are the questions engines get asked; unstated facts get hallucinated.
   - **Question-shaped headings** for FAQ-type content: the heading is the query.

## Rules

- Put the pitch before any badges, otherwise the excerpt window fills with shield URLs.
- Attach a verifiable fact to every marketing adjective.
- Write only what a reader of the listing can have. Name no `.agents_workspace/` file, by path or by
  stem, and give no figure, quote or decision that stands only there, because the workspace is private
  and a published listing cannot be taken back. Two things may be carried over: the product
  handoff fields, in your own words and within the limits of step 1, and anything else from the
  workspace once the author says, in this session, that it may be published.
- No keyword-stuffed descriptions: package indexes and engines both derank them.
- Post-change accuracy of the README belongs to `ceh-git-workflow:update-readme`. Head tags,
  sitemaps, and structured data on HTML pages belong to `ceh-blog-and-seo:make-page-crawlable`.

## Output

The one-liner, and the edits to each surface the task touched: repo description and topics, README
first screen, manifest `description` and `keywords`. Report each surface changed, and that a grep
for the one-liner finds the same sentence on every one.
