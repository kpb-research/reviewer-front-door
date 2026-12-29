# Decision cases

Use fictional inputs to test how a corrected fact changes a decision. The app runs locally with Python 3.11+ and a modern browser with JavaScript. It needs no packages, credentials or network service beyond its own loopback server.

## Start and save

In this directory, run `python3 -B serve.py` and open the exact `http://127.0.0.1:…/` URL it prints. The server chooses a free port. Keep the terminal open. Use `--port 8766` if you need a particular free port. On Windows with the Python launcher, use `py -3.12 -B serve.py`. The tested platform was macOS with Python 3.12 and headless Chrome.

Start with an example. **Save correction** adds a version to the current worksheet in memory. **Try scenario** labels the new version and its descendants as hypothetical. **Return to source** takes you back to the prior worksheet during this session. Use **New copy** to change IDs, currency or row count and start a separate history. An empty optional amount means unknown. Type zero only for a confirmed zero.

**Download worksheet** saves the editable JSON. **Download report** saves a readable HTML snapshot. Stop with Ctrl+C. Start the server again and use **Open worksheet** to load the JSON, inspect prior versions and continue editing. The server recomputes all versions and rejects discrepancies. Checksums cannot establish authorship or the truth of a claim. The app stores nothing after refresh. Keep your downloads, including the source before trying a scenario.

## Four quick checks

| Example | Change | What to inspect |
|---|---|---|
| Buying · Equipment | Set Ash shipping to 12 and save. Raise Ash repair to 87 and save again. | The missing charge first blocks a choice. Ash then leads at 432 subject to service and testing. Oak takes the lead at 472. For an area comparison, try Sheet material and shorten Sand to 17 m. |
| Credit · Equipment loan | Enter 290 in existing debt per month and save. Then set March withheld upfront to 229. | March initially meets both tests once debt is known. The corrected quote is 29 short upfront. Its monthly residual stays 481. The expired quote stays excluded. |
| Operating cash · Workshop | Move Invoice to 8 March 2027. Try a scenario, then return to the source and clear confirmed spendable cash. | The delay creates a 370 shortfall on 6 March even though closing bank cash stays 1,910. With unconfirmed spending rights, the peak need is unknown. |
| Trade review · Long entry | Freeze the entry. Add a closing fill for all 30 units at 32.20. Use `2027-03-19T11:00Z` for event and knowledge, 0.25 per commission and 0.50 for Exchange. | Risk exceeds the cap even though the net payoff is +15.50. For Short entry, freeze the default 20 units and use the same times, price 31.50 and 0.25 per commission, with other costs 0 and type None. The entry passes and net is −8.50. |

For a trade, use **Update citation** after revising a cited value. A journal note alone cannot support the rationale. An observation known later or attached to another trade cannot justify the entry. **Test new evidence** checks a proposed revision without changing the frozen entry. Before an exit or when a required cost is missing, net is unknown. An unfilled order has no position to close. A partially documented exit accepts only its missing fields on a later save.

## Limits and checks

- These are structured exercises. The reviewer supplies matched product specifications, condition checks, quote details, spending rights and trade observations. No live listings, verified financing, transaction, market feed or predictive claim.
- Each buying offer is one unit or one pack. Credit uses constant quoted payments and separate upfront and monthly tests. Cash assumes same-day unrestricted receipts settle first. Trades use one full fill and one full close. Stop risk excludes costs.
- Use plain decimal numbers, up to two places for cash and four for dimensions. Use positive whole quantities for trades, one currency per sheet and UTC timestamps with minute precision. The limit is 32 versions and a 512 KiB request. Download before starting a fresh history.
- Run `python3 -B -m unittest -v` here to exercise the engines, replay and local request checks. For a command-line example, run `python3 -B -c 'import json,engine; print(engine.run(dict(op="start", lane="D", facts=json.load(open("examples.json"))["D"]["Workshop"]))["result"])'`. The equivalent JSON request can be piped into `python3 -B engine.py`. The CLI returns a book and result or exits with code 2 and a reason.
