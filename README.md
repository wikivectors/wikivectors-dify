# WikiVectors for Dify

**Author:** wikivectors
**Version:** 0.2.0
**Type:** tool
**Source:** https://github.com/wikivectors/wikivectors-dify
**Support:** https://wikivectors.com/support (matt@bidwellhq.com)

**Today's Wikipedia for your AI app, in one call.** AI models stop learning the day they're made, and they guess at facts few people know. [WikiVectors](https://wikivectors.com) hands your app the right paragraphs from current English Wikipedia, found by meaning, each with its link, exact revision and license line, so the model answers from sources it can cite.

## What it fixes

We tested each one. Full method and data in the linked guides.

| Problem | Without WikiVectors | With WikiVectors |
|---|---|---|
| **Out-of-date knowledge.** The model doesn't know what happened after its cutoff. | AI alone: **0 of 15** questions about 2026 right | **15 of 15**. Wikipedia edits reach us within the hour. ([test](https://wikivectors.com/guides/llm-knowledge-cutoff)) |
| **Wrong on hard facts.** Little-known facts get made up or missed. | With Wikipedia's own search: **3 to 6 of 15** right | **15 of 15** ([test](https://wikivectors.com/guides/ground-llm-in-wikipedia)) |
| **Web search costs too much.** Most questions don't need the whole web. | Web search (Exa) + model: **$7.18** per 1,000 questions | **$2.09**, 71% less, 43 of 45 right vs 45 ([test](https://wikivectors.com/guides/web-search-vs-wikipedia-for-llms)) |

**Free:** 1,000 searches a month, no card ([get a key](https://wikivectors.com/account)). Then $2 per 1,000, no subscription. [Try it in the browser](https://wikivectors.com/#try) with no key · [Docs](https://wikivectors.com/docs)

## What's in this repo

Fresh English Wikipedia for Dify agents, chatflows and workflows. Ask in plain English
and get the right paragraphs, each with its page link and the exact revision. Pages
are updated within the hour of an edit on Wikipedia.

## Tools

| Tool | What it does | Cost |
|---|---|---|
| **Search Wikipedia** | Best-matching paragraphs by meaning (1 to 20), with title, section, text and a permanent link. Optional: only pages edited in the last N days. | 1 search |
| **Answer from Wikipedia** | A short answer that cites its paragraphs `[1]`, or "No answer" when Wikipedia doesn't cover it. It never guesses. | 5 searches |
| **Check claims against Wikipedia** | Fact-check or answer up to 10 claims or questions in parallel (`yes_no`, `choice`, `number`, or `text`). Accepts one claim per line or a JSON list of check objects. | 5 searches per check |
| **Get Wikipedia page** | A page by title: the lead, or every section. | 1 search |
| **Get infobox facts** | A page's infobox as label/value facts: born, died, office terms, population, founders. | 1 search |
| **Get Wikipedia page tables** | A page's data tables (rankings, election counts, lists, statistics) as columns and rows, cited to the revision. | 1 search |

Each tool returns readable text (for the model) and the full JSON (for workflow nodes).

## Setup

1. Get an API key at [wikivectors.com](https://wikivectors.com/#get-key). Type your
   email and the key comes by email. The free plan has 1,000 searches a month, no card.
2. In Dify, install **WikiVectors** from the Marketplace.
3. Open **Tools → WikiVectors → Authorize** and paste the key (`wv_live_...`).
4. Add the tools to an Agent, or drop them into a workflow as tool nodes.

## Connection requirements

- Network: outbound HTTPS to one fixed host, `https://wikivectors.com` (API endpoints
  under `/v1/`). Self-hosted Dify behind a proxy must allow that host.
- No other services, keys or settings.

## Example

Agent prompt: *"Who is the current president of Brazil? Cite Wikipedia."*
The agent calls **Answer from Wikipedia** and gets (real output, 2026-12-07):

```
Luiz Inácio Lula da Silva is the 39th and current president of Brazil [1]. He was sworn into office on 1 January 2023 [1].
Sources:
[1] President of Brazil: https://en.wikipedia.org/w/index.php?oldid=1383567514
```

Batch fact-check with **Check claims against Wikipedia** (`yes_no`, real output, 2026-12-13):

```
Answered 2 of 2 checks:
- check_1: True — Ada Lovelace was born in 1815
  Yes. Ada Lovelace was born on 10 December 1815, as indicated in the passage [1].
  [1] Ada Lovelace: https://en.wikipedia.org/w/index.php?oldid=1391287732
- check_2: False — The Eiffel Tower is in London
  No, the Eiffel Tower is a lattice tower on the Champ de Mars in Paris, France [1].
  [1] Eiffel Tower: https://en.wikipedia.org/w/index.php?oldid=1388342093
```

## Licence of the text

All text comes from Wikipedia under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
Each result carries its link and an `attribution` line. If you show it to people,
keep the link. WikiVectors is not run by the Wikimedia Foundation.

## Privacy

See [PRIVACY.md](PRIVACY.md) and https://wikivectors.com/privacy.

## Links

- API docs: https://wikivectors.com/docs
- MCP server: https://wikivectors.com/docs/mcp
- Python SDK: https://pypi.org/project/wikivectors/
