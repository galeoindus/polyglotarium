# About Coding Master

Coding Master is a skill pack for coding work: one entry point, sixty language references, fourteen cross-cutting playbooks, eighty-nine defect rules and a set of small tools that check rather than assert.

## The idea

Most failed coding turns fail the same three ways: the code was written against an imagined API instead of the real one, the fix was verified by something that cannot see the problem, and the reply claimed more certainty than the work earned. Everything in the pack exists to prevent those three.

## How it is organised

- **Route first.** The skill opens with a map: what kind of turn this is, which language is actually in play, which playbook the failure belongs to.
- **One reference, six sections.** Every language file has the same shape, so you can jump straight to top defects or the error decoder.
- **A fix for every finding.** The Sutra rules carry severity, message and the exact change that removes the problem. A finding nobody can act on is noise.
- **Check, do not assert.** The scanner, triage report, repo map, APK analyser and rule-grammar checker exist so a claim can be verified.
- **Evals.** Eight prompts state what a good answer must contain, so a regression is visible instead of felt.

## The site

The site is the same pack in a readable form, generated from the files by `tools/build_site.py`. It is static: no runtime engine, no API key, no network call. Editing a reference and pushing rebuilds it.

## What it is not

It is not a framework, not a linter you install, and not a promise that every finding is right. It is judgement written down: what to look at first, what the failure usually means, and what the fix costs.
