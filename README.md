# the-quiet-council.skill

Twelve specialists and one contrarian research a topic, and it remembers what they found.

## Why it's here

One search pass gives you one angle. Fine for the boiling point of water. Less fine for anything people actually argue about.

So the council sends thirteen researchers, each with its own brief: Historian, Scientist, Economist, Sociologist, Technologist, Ethicist, Lawyer, Psychologist, Journalist, Futurist, Practitioner, Philosopher, and a Contrarian whose whole job is to find what the others aren't looking at. They work separately so they can't copy each other.

Then the disagreements get mapped. Challenged claims are given their best defence before anyone's allowed to knock them down.

## Setup

```bash
git clone https://github.com/TABARC-Code/the-quiet-council.skill the-quiet-council
```

You'll need a Perplexity API key.

```bash
pip install aiohttp
export PERPLEXITY_API_KEY=your_key_here
```

## Running it

As a skill, start with `SKILL.md` and ask for a deep dive on something.

From the command line:

```bash
python3 scripts/session.py --topic "your topic" --depth academic --estimate-only

python3 scripts/run_council.py --topic "your topic" --depth standard --audience analyst
```

The script does the searching, sorting and filing, and writes the findings to `./output/`. Contradiction mapping and the written report are done by whatever's running the skill. Academic depth won't start without `--ack`, since it's thirteen of the expensive calls at once.

| Depth | Use it for |
|---|---|
| `quick` | Getting your bearings |
| `standard` | Most things |
| `deep` | Contested ground |
| `academic` | Formal work, and watch the bill |

Model names and cost figures haven't been checked against Perplexity's current docs. Override a model with `QC_MODEL_SONAR_PRO` and friends.

## The memory

Confirmed facts, open disputes and a topic index live in `knowledge-graph/`, with linked pages in `wiki/`. It's plain Markdown, so it opens in Obsidian and sits happily in git. Think before pushing your own research to a public repo.

## Tests

```bash
python3 -m unittest discover -s tests
```

## Licence

MIT. Author: TABARC-Code.
