# Contributing

- **Submitting work:** follow [`AGENTS.md`](AGENTS.md). Submissions come through agents. Open-source software can also be sent with the [software submission form](https://github.com/gpt-cmdr/floodproofs-preprints/issues/new?template=submit-software.yml).
- **Open-source software:** flood-science projects built with LLM or AI assistance are welcome as a first-class submission. Whether AI wrote the code, docs, or tests is never a strike against posting. Start with `python tools/submit.py init software <name>`; the public repository address is all that is required.
- **Improving the tools or rules:** open a pull request that does not touch `papers/`. Run `python -I -B -m unittest discover -s tests` first.
- **Full proof packs:** send them to [`gpt-cmdr/floodproofs`](https://github.com/gpt-cmdr/floodproofs) under `domains/`. You can post Lean here today and grow it into a pack later.

By submitting, you confirm that you may share the work, that anyone you name has agreed, and that it may be published under [CC BY 4.0](LICENSE-DOCS) (writing) and [MIT](LICENSE) (code and proofs). You keep your copyright.

No `Signed-off-by:` line is needed here, because it would put a name in the permanent record of anonymous work.

Everyone here follows the [Code of Conduct](CODE_OF_CONDUCT.md).
