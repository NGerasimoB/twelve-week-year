# Twelve Week Year

**Plan a 12-week cycle, balance workload and review weekly results.**

Codex · 2026.12.14 · [Русский](README.md)

[Features](#features) · [Install](#install) · [Commands](#commands) · [FAQ](#faq)

<a name="features"></a>

## What it does

```text
$twelve-week-year Plan six lessons over 12 weeks with five hours available per week.
```

A weekly schedule with workload checks and completion criteria.

## Why use it

Budget only for writing and you may run out of time for recording and review. Identify overloaded weeks before work begins.

## How it works

1. Define the outcome and start date.
2. Schedule actions and estimate duration.
3. Compare the plan with actual work each week.

<a name="install"></a>

## Installation

Paste into Codex:

```text
Install the Codex skill from https://github.com/NGerasimoB/twelve-week-year, branch main.
Copy the root contents including resources, excluding .git, to $CODEX_HOME/skills/twelve-week-year/
(normally ~/.codex/skills/twelve-week-year/). Preserve local edits.
Check dependencies and skill discovery without running production tasks.
```

<details>
<summary><strong>Requirements</strong></summary>

Codex · Windows / macOS / Linux

Python 3.11+. If zone data is missing run python -m pip install tzdata. Set zone explicitly or use the Asia/Yekaterinburg default.

</details>

<details>
<summary><strong>Manual setup</strong></summary>

Download and extract the [ZIP](https://github.com/NGerasimoB/twelve-week-year/archive/refs/heads/main.zip) or run:

```sh
git clone --depth 1 https://github.com/NGerasimoB/twelve-week-year.git
```

Copy the extracted contents without `.git` to `$CODEX_HOME/skills/twelve-week-year/`. Defaults: `~/.codex` or `%USERPROFILE%\.codex` on Windows. Check this path: `skills/twelve-week-year/SKILL.md`.

</details>

<details>
<summary><strong>Verification, updates and removal</strong></summary>

In a new chat type `$twelve-week-year` and check the skill picker. Save local edits and replace only this skill folder to update. To uninstall, remove it and start a new chat.

</details>

<a name="commands"></a>

## Commands

| Prompt | Result |
| :--- | :--- |
| `$twelve-week-year Check workload for week three` | Conflicts with available hours |
| `$twelve-week-year Review this week using my notes` | Execution and goal progress |
| `$twelve-week-year Revise the remaining weeks` | A revised plan preserving past weeks |

<a name="faq"></a>

## FAQ

<details>
<summary><strong>How are actions different from goals?</strong></summary>

Recording two lessons is an action. A finished course is an outcome.

</details>

<details>
<summary><strong>Do I need a decision journal?</strong></summary>

No. Use one separately to record why the plan changed.

</details>

<details>
<summary><strong>Change history</strong></summary>

2026.12.14 · First standalone publication of this package.

</details>

<details>
<summary><strong>Technical documentation</strong></summary>

- [SKILL.md](SKILL.md)
- [references/cycle.md](references/cycle.md)
- [references/week.md](references/week.md)
- [scripts/planner.py](scripts/planner.py)

</details>

<details>
<summary><strong>License and sources</strong></summary>

No package-wide license is specified.

</details>

---

Packaged by [NGerasimoB](https://github.com/NGerasimoB) · [Skill catalog](https://github.com/NGerasimoB#readme)
