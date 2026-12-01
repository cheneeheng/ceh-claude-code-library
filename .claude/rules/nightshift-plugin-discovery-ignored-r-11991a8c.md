---
schema: nightshift-rule/v1
decided: 2026-12-01
source: "nightshift rule r-11991a8c"
---

# Plugin discovery ignored

Repo checks that discover folders should count only files git does not ignore, and the check is fixed in its own PR rather than only deleting the cache, because git-ignored `__pycache__` files left after a branch switch made `plugin_dirs()` list a stale plugin folder and `validate.py` failed.
