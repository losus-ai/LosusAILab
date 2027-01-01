---
status: accepted
date: 2027-01-01
decision-makers: Mark
---

# Keep experiments in one repo and version each one independently

## Context and Problem Statement

The losus-ai GitHub org has Website, YouTube (episode content for the channel), and other repos. Experiments need their own version history, separate from video scripts and assets.

## Considered Options

* One repo for experiments, each versioned independently
* Experiment folder inside YouTube
* One repo per experiment
* Submodule in YouTube

## Decision Outcome

Chosen option: "One repo for experiments, each versioned independently", because experiments get their own history and releases without the overhead of one repo each.

* Create `losus-ai/LosusAILab`, PascalCase to match `Website` and `YouTube`.
* One folder per experiment under `experiments/<name>/`, each with `VERSION`, `experiment.json`, `README.md`.
* Version each experiment independently with path-prefixed tags (`<name>/vX.Y.Z`), automated by release-please in monorepo mode using conventional commits scoped by experiment.
* `YouTube/episodes/<episode>/README.md` pins the exact tag. No submodule at first.

### Consequences

* Good, because one repo holds many independently released experiments.
* Good, because it can be made public later without exposing YouTube drafts.
* Bad, because commit scopes must match experiment names or release-please will not bump the right one.

## Pros and Cons of the Options

### Experiment folder inside YouTube

* Bad, because there is no independent history or releases.

### One repo per experiment

* Bad, because it is too much overhead for small experiments.

### Submodule in YouTube

* Bad, because one pin covers all experiments. Deferred.

## More Information

* Spec: [nemotron-opencode](../specs/nemotron-opencode.md)
* Reformatted to MADR on 2027-01-01.
