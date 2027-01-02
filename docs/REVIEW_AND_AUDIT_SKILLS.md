# Review and audit skills

Every skill and agent in this library that checks work is either a review or an audit. This page
lists both, for a person or agent choosing one, or changing one so that it keeps to its style.

## How the two are told apart

`.claude/rules/decision-review-audit-retro.md` holds the test, quoted here and not restated:

> Two questions sort a request. Is it about how the work went? Then it is a retro. Otherwise, has
> the work been marked done or shipped? No is a review, yes is an audit.

In practice the two styles differ in what happens after the report:

- **A review** ends in a verdict, then asks which findings to fix and fixes only the chosen ones,
  directly, on a feature or fix branch. Its file is edited in place, one per target, and a later
  run adds a round. `review-interface`, `simulate-newcomer-first-run`, `review-error-messages` and
  `review-test-suite` have no audit counterpart with their method, so they also run on shipped work.
  There they fix nothing directly: each chosen finding goes to a fix record or a plan, as in an
  audit.
- **An audit** ends in findings with a severity and fixes nothing itself. Each finding the user
  chooses goes to a fix record, a plan or a rule. Its file is written once, so a rerun is a new
  file.

All paths below are under `.agents_workspace/product/`.

## Audit style

| Skill                     | Plugin               | Checks                                                         | Saves to          | Scale                       |
| ------------------------- | -------------------- | -------------------------------------------------------------- | ----------------- | --------------------------- |
| `audit-anything`          | `ceh-every-session`  | Shipped work no other audit owns, through `independent-reader` | `audit/general/`  | HIGH, MEDIUM, LOW           |
| `audit-codebase-security` | `ceh-security-audit` | A whole codebase: entry points traced to sinks                 | `audit/security/` | critical, high, medium, low |

## Review style

| Skill or agent                | Plugin                         | Checks                                                             | Saves to                  | Verdict                                                                               |
| ----------------------------- | ------------------------------ | ------------------------------------------------------------------ | ------------------------- | ------------------------------------------------------------------------------------- |
| `review-anything`             | `ceh-every-session`            | Unfinished work no other review owns, through `independent-reader` | `review/general/`         | Done, Not yet, Cannot judge                                                           |
| `stress-test-plan`            | `ceh-every-session`            | A plan or design, by its open questions                            | `review/stress-test/`     | Done, Not yet, Cannot judge                                                           |
| `review-build-plan`           | `ceh-build-plan`               | A build plan before anything is built                              | `review/plan/`            | Ready to build, Revise first, Rethink                                                 |
| `check-build-against-plan`    | `ceh-check-build-against-plan` | Finished work against its plan, item by item                       | `review/build/`           | Done, Not yet, Cannot judge                                                           |
| `write-code-review`           | `ceh-git-workflow`             | A diff or pull request before it lands                             | `review/code/`, or the PR | Approve, Request changes, Comment, Cannot verify                                      |
| `review-business-plan`        | `ceh-product-direction`        | A business plan, on seven lenses                                   | `review/business-plan/`   | build, fix first, do not build                                                        |
| `review-interface`            | `ceh-usability`                | An existing UI, CLI or API, by cold personas                       | `review/ux/`              | Done, Not yet, Cannot judge                                                           |
| `simulate-newcomer-first-run` | `ceh-usability`                | The path from arrival to a first success, by cold personas         | `review/ux/`              | Done, Not yet, Cannot judge                                                           |
| `review-error-messages`       | `ceh-usability`                | Text a user reads when something goes wrong                        | `review/ux/`              | Done, Not yet, Cannot judge                                                           |
| `review-test-suite`           | `ceh-testing`                  | Whether a passing suite would catch a defect                       | `review/test/`            | Done, Not yet, Cannot judge                                                           |
| `python-service-reviewer`     | `ceh-python-service`           | Python service code in a large diff, for `write-code-review`       | nothing, returns findings | none, findings labelled `blocking`, `advisory` or `question` in a fenced `yaml` block |
| `web-frontend-reviewer`       | `ceh-web-frontend`             | Frontend code in a large diff, for `write-code-review`             | nothing, returns findings | none, findings labelled `blocking`, `advisory` or `question` in a fenced `yaml` block |

The two reviewer agents are read-only. `write-code-review` merges what they return into its own
review and verdict.

## Neither

- `ceh-testing:explore-app-for-bugs` runs the app and reports the bugs it finds as a QA report in
  `qa/`, with no verdict. It finds bugs in running software rather than judging finished or
  unfinished work, so it is neither a review nor an audit.
- `ceh-every-session:independent-reader` and `ceh-usability:newcomer-simulator` are agents the
  skills above dispatch. They return findings to their caller and save nothing themselves.
- `ceh-product-direction:check-lifecycle` reports which product documents are missing, fail their
  format check or disagree. It gives no verdict and no severity, saves nothing, and the documents it
  reads are partly finished and partly not.
