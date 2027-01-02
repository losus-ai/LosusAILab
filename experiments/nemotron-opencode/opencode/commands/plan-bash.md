---
description: Check one numbered plan and say whether it can be archived
---
!`python3 /home/node/plan-bash/plan_bash.py $ARGUMENTS`

The output above already did the lookup: do not search for the plan again. Report it to the owner in a few lines.

- DID NOT RUN, NO NUMBER GIVEN, NOT FOUND, DUPLICATE NUMBER or ALREADY ARCHIVED: say so, change nothing and stop.
- NOT ARCHIVABLE: list the open tasks, change nothing and stop.
- NO OPEN TASKS: check each done task against the files in the project, say what you could and could not confirm,
  and ask before changing anything. Archive only after the owner says yes, following the plan-bash rule.

Never tick a box, mark a task deferred, or edit or move a file without that yes.
