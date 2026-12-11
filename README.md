# FloodLean Preprints

**Post AI-assisted work about floods: papers, Lean proofs, benchmarks, open-source software, and ideas that failed.**
Read it at [floodproofs.com](https://floodproofs.com/). Proof packs that pass the full clean-room gate live in [`gpt-cmdr/floodproofs`](https://github.com/gpt-cmdr/floodproofs).

## Submit

**Your coding agent does this.** There is no upload form. Give your agent this prompt:

> Prepare this work for FloodLean, a preprint service for flood science. Clone https://github.com/gpt-cmdr/floodlean-preprints and follow its AGENTS.md. Build the submission from my files. Use only what is in my files; if something is missing, leave it out and never invent it. Show me the result and everything you were unsure about, ask me how I want to be credited, and submit only after I agree.

The only thing you must send is the work itself, on a flood-science topic. A name, an abstract, a Lean proof and everything else are welcome and optional.

**Only have a proof?** One `.lean` file is a complete submission. No paper is needed.

**Built an open-source flood-science tool with an LLM?** It is welcome as a first-class submission. Whether AI wrote the code, docs, or tests is never a strike against posting. The public repository address is a complete submission; give your agent this prompt instead:

> Submit my open-source flood-science project to FloodLean as a software submission. Clone https://github.com/gpt-cmdr/floodlean-preprints, follow its AGENTS.md and run `python tools/submit.py init software <name>`. Use the project's public repository address and pin the release tag or commit. Fill in only what the repository supports: licence, test command, which parts AI helped with, and links to any benchmark or Lean proof. If something is missing, leave it out and never invent it. Show me the result and everything you were unsure about, ask me how I want to be credited, and submit only after I agree.

## What you can post

| Type | What it is |
| :--- | :--- |
| **Lean proof** | One or more Lean 4 files. We compile them and list each statement and the axioms it uses. |
| **Preprint** | A paper or technical note |
| **Refutation** | An idea that did not work, with the evidence |
| **Engine evidence** | One engine, one test, one log |
| **Open-source project** | Flood-science software in a public repository, LLM-assisted welcome. We check that the repository matches the description, that speed, accuracy and parity claims are backed by tests or marked unverified, and that upstream code is licensed and credited. |

## What happens next

1. Checks run on your pull request within minutes: private data, file safety, size, references, and Lean if there is any.
2. AI reviewers from at least two model families read it against [public rules](SCREENING.md). They check that it is honest and traceable. They do not judge importance.
3. You get an answer within 24 hours: **posted**, a **fix list** your agent can act on, or the **rule** that stopped it and how to appeal.

A human moderates after posting and can withdraw any post. **Automatic posting is off while we test the reviewers**, so today a person presses the button.

## What "posted" does not mean

Posting is not peer review, a P.E. seal or regulatory acceptance. "Lean compiles" means the proof checks; it does not mean the statement says what the write-up claims. Do not use a preprint as the sole basis for a design or safety decision.

## Who runs it

The FloodLean Review Panel is people and the AI agents that work on their behalf. We publish the panel's make-up by role, not by name. Today: one human moderator and AI reviewers from at least two model families.

## Licences

Writing is [CC BY 4.0](LICENSE-DOCS). Code and proofs are [MIT](LICENSE). You keep your copyright. There is no fee.
