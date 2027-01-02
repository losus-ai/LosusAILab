---
description: Check that a docs/ folder still follows the planning-docs rules
---
!`python3 /home/node/docs-check/docs_check.py $ARGUMENTS`

The docs passed only if the output above says `docs-check: OK`. If it says DID NOT RUN or shows any other error,
say that nothing was checked and why, and change nothing. Otherwise fix each FAIL line, changing only what that
line needs, then say what you changed. Never edit an accepted ADR to silence a check.
