<div align="center">
  <img src="assets/banner.png" alt="blood-qua — Blood skill for AI agents" width="100%" />

  <p><b>Write. Finish. Polish. Ship in Blood.</b></p>

  <p>
    <a href="https://github.com/synt2x/blood-qua"><img src="https://img.shields.io/badge/GitHub-blood--qua-1A0D0F?style=for-the-badge&logo=github&logoColor=white" alt="GitHub" /></a>
    <a href="https://github.com/anomalyco/blood"><img src="https://img.shields.io/badge/Language-Blood-D93A44?style=for-the-badge" alt="Blood" /></a>
    <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-1A0D0F?style=for-the-badge" alt="MIT License" /></a>
    <img src="https://img.shields.io/badge/Skill-@blood--qua-D93A44?style=for-the-badge" alt="@blood-qua" />
  </p>

  <p>
    <a href="#-what-it-does">What it does</a> •
    <a href="#-how-to-use">How to use</a> •
    <a href="#-install">Install</a> •
    <a href="#-what-you-get">What you get</a> •
    <a href="#-quality-gate">Quality gate</a> •
    <a href="#-layout">Layout</a>
  </p>
</div>

---

## 🩸 What it is

**blood-qua** is an AI agent skill for the [Blood](https://github.com/anomalyco/blood) programming language.

Same idea as a strict senior Blood engineer in your pocket: when you invoke it, the work happens **in Blood**. Not a wrapper, not a "prototype in Python", not a half-port — real Blood code.

## ⚡ What it does

- **Idea → Blood app.** Give it a task, get a Blood project (`package.blood` + `.blood` sources) built the right way.
- **Other language → Blood.** Have Python/JS/TS/Go/Rust/C#/Java code? `@blood-qua` ports it to Blood with behavior parity (inventory → reference → idiomatic Blood → tests).
- **Blood → better Blood.** Already writing in Blood? It reviews, finishes, fixes, refactors, optimizes, and polishes — without rewriting more than you asked for.
- **Real checks, no bluffing.** It runs `blood check` / `blood test` / `blood build` and reports what actually passed. No "should work" claims.

## 🚀 How to use

Invoke the skill in your agent chat:

```text
@blood-qua build a native file manager with search and bookmarks
```

```text
@blood-qua rewrite this Python CLI to Blood (keep the same flags and output)
```

```text
@blood-qua review this module and fix the ownership/effect errors
```

```text
@blood-qua add tests for the parser and make blood check/test pass
```

The skill routes the work automatically: new project, port, review, tests, lint/format, or performance — based on what you asked.

## 📥 Install

### Skills CLI

Node.js **22.20+**, nothing else:

```bash
npx skills add synt2x/blood-qua -g -a opencode
```

For Claude Code:

```bash
npx skills add synt2x/blood-qua -g -a claude-code
```

Both at once:

```bash
npx skills add synt2x/blood-qua -g -a opencode claude-code
```

Drop `-g` to install into the current project instead of globally.

### By hand

Copy [`skills/blood-qua`](skills/blood-qua) into the skills directory of your agent:

```powershell
$src = ".\skills\blood-qua"
Copy-Item -Recurse -Force $src "$env:USERPROFILE\.agents\skills\blood-qua"
Copy-Item -Recurse -Force $src "$env:USERPROFILE\.config\opencode\skills\blood-qua"
Copy-Item -Recurse -Force $src "$env:USERPROFILE\.claude\skills\blood-qua"
```

| Agent | Directory |
| :--- | :--- |
| OpenCode | `~/.agents/skills/` or `~/.config/opencode/skills/` |
| Claude Code | `~/.claude/skills/` |

### Claude Code plugin

```bash
/plugin marketplace add synt2x/blood-qua
/plugin install blood-qua@blood-qua
```

## ✅ What you get

- **Blood-only output** when invoked via `@blood-qua` (app code, build, run, tests).
- **Facts first:** reads `package.blood` (toolchain, caps, deps, entry) before making claims.
- **Ownership & effects aware:** respects Blood's compile-time ownership model, explicit `needs`/caps, and `provide` for test isolation.
- **Error handling with context:** no silent swallows, no "works until bad input".
- **Tests that matter:** success + edge/error cases; property/seeded tests where they fit.
- **Performance by measurement:** baseline → change → after (no guesswork).
- **Porting discipline:** keeps behavior/CLI/formats/exit codes, verifies parity.

## 🧪 Quality gate

The minimum bar for a Blood change:

```bash
blood --help          # confirm your toolchain commands
blood check
blood test
blood build <entry> -o dist/app
```

This repo also includes a small cross-platform runner:

```bash
python skills/blood-qua/scripts/blood_check.py
python skills/blood-qua/scripts/blood_check.py --build blood_files.main
```

It runs the available checks and prints a compact PASS/FAIL summary.

## 📦 Layout

```text
.
├── assets/
│   └── banner.png
├── skills/
│   └── blood-qua/
│       ├── SKILL.md              # main skill instructions (@blood-qua)
│       ├── references/
│       │   ├── build.md          # new Blood code: structure, package.blood, patterns
│       │   ├── rewrite.md        # porting other languages to Blood + parity checklist
│       │   ├── review.md         # review checklist, pitfalls, report format
│       │   ├── tests.md          # blood test, seeded/property tests, provide/isolation
│       │   ├── lint.md           # format/lint/diagnostics strategy
│       │   └── perf.md           # measure-first performance playbook
│       └── scripts/
│           └── blood_check.py    # cross-platform check/test/build summary runner
├── .claude-plugin/
│   ├── plugin.json
│   └── marketplace.json
├── LICENSE
└── README.md
```

## 🧭 Built for Blood

Blood is a fast, native language with compile-time ownership (no GC, no lifetime parameters) and explicit effects/capabilities. `blood-qua` is written around that model — not a renamed Rust checklist.

> `blood-qua` tells the agent the rule up front: **build it in Blood, or make it Blood.**

<div align="center">
  <sub>Made for <a href="https://github.com/anomalyco/blood">Blood</a> • by <a href="https://github.com/synt2x">synt2x</a></sub>
</div>
