# the-quiet-council.skill

Twelve specialists and one contrarian research a topic, and it remembers what they found.

## The shape of it

It goes wide rather than deep. Thirteen narrow briefs in parallel turn up things one long search tends to walk past, and an Economist and an Ethicist disagreeing about the same evidence is useful. Averaging them away would be a shame.

## Choices worth knowing

Researchers are isolated until synthesis. If they can see each other, you get one opinion thirteen times.

Confidence is adjusted for source age, for how many hands a citation has passed through, and for whether several researchers found the same source on their own. A number next to a claim is a guide, not a verdict.

The knowledge graph is files on disk. No database. Boring, and you can fix it with a text editor at midnight.

## The parts

`SKILL.md` runs the show. `subskills/` holds the detail for each stage. `scripts/` is the Python that routes topics, calls the API, tidies citations, ages sources and writes the graph. `evals/` has the checklist and test cases. `REFERENCE.md` keeps the history and the contracts with other skills, which aren't included here.

## Where it stands

Version 3.2.1, with 29 tests. The API calls are stubbed in the end-to-end test, so a live run depends on Perplexity's current model names matching what's set.

## Changing it

If you change what gets sent to a linked skill, change its side too. And add the test before the fix.
