# KPB Quant Tear Sheet

Use fictional USD evidence to reconcile closed positions or explore a separate daily equity path. The two examples describe different accounts. This offline supplement leaves the three-pair public ledger reviewer available separately. It establishes no actual track record or trading recommendation.

## Run locally

With Python 3.12 and a current browser, open a terminal **in this folder** and run

```sh
python3 -B serve.py --port 0
```

Open the exact `http://127.0.0.1:…/` address printed on the first line. On Windows with the Python launcher, the equivalent command is `py -3.12 -B serve.py --port 0`. Only the local loopback interface is bound. Leave the terminal running. Press Ctrl+C to stop. Rerun for a new local address. Everything uses the Python standard library, local JavaScript and CSS. No installation, credentials, or network service is required.

1. **Fill ledger · statement** starts with 80 executions forming 32 round trips. The cash check reconciles. In **Evidence details**, inspect a position and its FIFO entry and exit allocations. Profit factor shows a decimal and an exact fraction.
2. Change a signed fee and **Recalculate**. Trading results and the residual change. **Reset example**, then change one deposit. The residual changes again while trading results stay fixed. The closing discrepancy example lets you inspect an independent statement close against the same fills.
3. **Overlapping positions** uses a smaller account with two overlapping long positions, a short in a second symbol and a partial exit. Compare the counts for positions, FIFO segments, campaigns and account episodes.
4. **Daily equity** links 557 consecutive UTC dates. Try clearing the risk-free rate, or approving this specific path and window for a hypothetical Calmar calculation. The daily rows show each signed flow and linked index. Rates are declared assumptions.
5. **Save JSON** preserves the input and result. **Save report** exports a readable UTF-8 text document. Reopen the JSON via **Open JSON** after restarting. The app recomputes and compares the complete saved result before exposing the editable facts. Change the facts in **Edit the underlying JSON**, then recalculate. Replacing an example or closing the tab discards unsaved edits.

Use **Jump to results or evidence** to go directly to a metric group or open a detail table. In a fill case, **Optional scenarios** accepts a debit multiple, a separately approved cap and a latest-fill illustration. Changing the cap in these controls clears scaling consent. Leaving a field blank withholds that scenario. After editing raw JSON, recalculate to rebuild the controls.

New downloads use v4. When reopening v1, v2 or a v3 fill save, the app recalculates the original facts, checks the entire saved result against its original format and then displays the current fields. Saving creates a new download. Keep original files separately. Raw input JSON contains facts only and has no prior result to verify.

Use only fictional records. No document is written by the server. A SHA-256 input fingerprint binds the parsed facts in sorted, compact, ASCII JSON. This supports replay and comparison. Someone who changes the facts can generate a new, internally consistent report. The fingerprint does not authenticate a broker or a statement.

## Command line and API

```sh
python3 -B engine.py examples/statement.json
python3 -B engine.py examples/review.json --report
python3 -B engine.py examples/equity.json --report
python3 -B -m unittest discover -v
```

The first form emits JSON to standard output. The second emits text. Both accept a raw case or a complete saved result. Bad evidence exits with status 2. A valid discrepancy or held metric is a result and exits with status 0. To call from Python with this folder on the import path, use `from engine import analyze, parse, report`, then `result = analyze(parse(raw_utf8_bytes))` or `analyze(facts_dict)`. The text view is `report(result)`. The HTTP app accepts JSON POSTs only from its exact origin.

Each entry in `metrics` contains its label, value string or null, unit, group, status, basis, reason and, where applicable, a reduced exact fraction. The top cards for equity convert some decimal returns to rounded percentages. The full metric rows match the report and JSON. Only the complete saved JSON can be reopened for validation.

## Supported evidence

Start with the JSON examples. Keep the supplied convention declarations unchanged. Use quoted USD decimals with up to two places and at most 12 integer digits. Use distinct ordered UTC timestamps, uppercase BUY or SELL, positive whole units up to one million, and unique short ASCII IDs. Keep raw facts within 512 KiB of compact JSON and the full file within 6 MiB. Duplicate JSON keys, unexpected fields, conflicting event IDs, missing costs, reversed order, and incompatible coverage are rejected. Identical event redelivery with the same ID is counted once.

### Fill ledger

Each document covers one fictional USD account from just before the first admitted event through just after the last. The account starts and ends flat. Maximum 1,000 fills and 1,000 movements. Each position ID denotes a single economic round trip on one symbol. Split reversals into distinct positions with an explicit order. Open boundaries, simultaneous unordered events, FX, other multipliers, taxes, internal transfers, interest, administrative entries and unspecified cash adjustments are outside this format.

- Match FIFO within a position. Positive quantity times the signed exit minus entry price gives realized gross P&L at USD 1 per point per unit. Commission and fees are debits. Swaps can be credits. All three enter net exactly once. Allocations split each fill's charges proportionally by units and conserve them as exact rational values. Segment price displays use raw fill prices. Position entry and exit prices are rounded volume-weighted means.
- Every external event requires a positive deposit or negative withdrawal. Missing classification or inconsistent sign holds the bridge while preserving admitted position outcomes. Residual equals observed closing cash minus opening cash, net P&L and signed external flows. A positive value means the statement is higher.
- Count closed positions after costs. Flats remain in win-rate and expectancy denominators. Gain is summed positive net. Loss magnitude is absolute summed negative net. Profit factor is gain divided by that magnitude. Zero losses leave no finite factor. Payoff compares average win with absolute average loss and needs both signs. Average loss is signed. Expectancy is total net divided by completed positions.
- Segments match entry and exit portions. A campaign spans flat to flat on a single symbol and direction. An episode spans account-wide flat to flat. These units may differ when positions overlap. Time in market measures the union of open intervals against the UTC window.
- Entry exposure sums remaining quantity times original price. Cash at each event recognizes charges at fill, gross at exit, and transfers when recorded. Peak gross divided by balance uses concurrent event states. It is an entry-price proxy. Actual marks, contractual leverage, maximum adverse and favorable excursion, initial stop risk, slippage, liquidity capacity and sustainable AUM require additional evidence.

#### Reading the new ledger sections

- First entries, additions and reductions use position direction. An opening ticket is any first entry or addition. Exit fills sum long and short reductions. Each partial or final reducing execution counts once, even if it matches several FIFO entries. Peak open IDs and peak remaining FIFO entries measure concurrency. Contract units never imply broker lots. Linkage means exact IDs and internal checks within the supplied example. Open cutoffs are rejected, so accepted campaigns and account episodes have zero censored observations.
- A campaign combines overlapping IDs for the same symbol and direction. Opposing directions stay separate even on the same symbol. Campaign P&L includes all resulting FIFO price changes and signed charges. Campaign gains, losses, win rate, profit factor, payoff and expectancy use those completed campaign outcomes. The signed mean loss and its positive magnitude both divide by the number of losing campaigns. Neither has a value without a loss. Inspect the table for time from first entry to last exit and the peak value of remaining units at their entry prices.
- An opening ticket contributes its full entry notional once. Ratios use positive reconciled cash immediately after its fill and charges. A missing or invalid denominator prevents summarizing a selected subset. Median, 95th and 99th percentiles for these ledger distributions interpolate linearly between sorted values at zero-based rank (N−1)p. The loss tails on daily equity have separate rules.
- Each inclusive rolling window covers [t−300 seconds, t]. The sheet measures peak entry turnover, opening count and execution count separately. Daily totals use UTC. Top symbols are ranked by one-way entry turnover, then alphabetically for ties. A share of 0.25 means 25%.
- The reconstructed linked realized cash return compounds each post-fill / pre-fill cash ratio. Isolated external movements reset cash for the next fill and contribute a factor of one. This synthetic event diagnostic requires a reconciled positive cash path with at least one event. It provides no broker-observed equity or daily risk series.
- Cost burden sums debit magnitudes only. Positive swap credits stay separate. Commission basis points use one-way turnover. The cost ratio denominator sums only profitable positions **before** charges. Signed gross P&L includes losing positions, while total net gain uses only profitable positions **after** charges.

Optional scenario fields go at the top level of an edited fill case. For example, add

```json
"cost_multiple": "1.5",
"exposure_cap": "0.08",
"accept_linear_scaling": true,
"accept_latest_fill_proxy": true
```

These illustrations use separate changes to the same baseline.

- The cost multiple scales debit magnitudes only. Credits, quantities and execution prices stay fixed. Incremental drag is (multiple − 1) × explicit debits. Stressed net subtracts drag from base net. Its opening-cash percentage excludes external movements from profit and requires positive opening cash.
- The cap scales sizes and trading cash effects linearly with no lot rounding. It requires a reconciled statement. For each opening and post-event state, fixed cash B contains opening cash and flows, P is cumulative trading cash, and G is gross entry exposure. The preceding state is also the next pre-event state. The engine finds the largest attained scale s in (0, 1] for which B + sP stays positive and sG ≤ cap × (B + sP) at every state. It checks the serialized exact fraction against every inequality and reports the binding event. A real execution or capital limit cannot be inferred.
- For an attained scale, the cash path includes opening and every post-event balance. Maximum percentage drawdown and maximum dollar decline are measured separately from running highs. Deposits and withdrawals affect both. A simulated close / opening − 1 appears only if the replay has **no** external movements, including offsetting pairs.
- The optional price proxy uses the current fill price for the executed symbol and the latest earlier fill for every other outstanding symbol. Any older price counts as stale. Each row shows the oldest age and number of stale symbol-direction balances. Exposure is gross across directions, after the fill. Leverage requires positive reconciled cash at that event. These prices do not establish actual marks, excursions, capacity, or stop risk.

### Daily equity

Provide 2–2,500 contiguous UTC calendar days, one start and close per day, explicit signed early and late flows even if zero, and an annualization assumption A of 365 or 366. Each opening equals the previous close. Fees are already in equity. Intraday flows without corresponding subperiod marks, missing dates and capital exhaustion prevent linking. No equity path is imputed from the ledger.

- Daily simple return is (close − late) / (start + early) − 1. Compound from 1. Maximum drawdown is the positive largest loss from a running peak. The current drawdown is signed. The first deepest trough, most recent preceding high and first subsequent recovery use daily observations only.
- The unlinked net change percentage subtracts opening and all signed flows from final equity, then divides by opening equity. It ignores timing. The linked cumulative return compounds every flow-adjusted interval.
- Durations count full consecutive UTC intervals. The first open to its close counts as one day. An equal high resets the peak clock. The longest underwater spell runs through recovery or cutoff. An unresolved recovery has no invented date. Closing drawdown d includes zero at highs. Ulcer is 100 × RMS(d), pain is 100 × mean(d) and underwater share is the percentage of closes below peak. All exclude the opening reference. Recovery multiple divides linked cumulative return by positive maximum drawdown.
- Annual effective rates are JSON numbers above −1 and at most 10. Explicit zero is valid. Supply `annual_effective_rf` and `annual_effective_target` for the associated ratios. The first date anchors these fictional assumptions. Convert via (1 + rate)^(1/A) − 1. Daily Sharpe uses mean excess over constant RF divided by sample standard deviation. Daily Sortino uses mean excess over target divided by the root mean squared shortfall across **all** days. Annual sensitivities multiply by √A. Omega compares summed positive excess to total shortfall.
- Kappa three divides mean daily excess over target by the cube root of mean cubed positive shortfall over all days. It requires a supplied target and positive downside. Each trailing Sharpe estimate uses exactly 252 consecutive days, the same daily risk-free assumption and the sample standard deviation in that window. These daily estimates are never annualized. Open the trailing table to inspect every window and any missing rate or zero-dispersion hold.
- Nonflat hit rate omits flat days. A flat breaks both streaks. Daily payoff divides mean positive return by absolute mean negative return. The Newey–West statistic compares the daily mean with its HAC standard error for N ≥ 3. With L = min(3, N−1), centered lag products divided by N give γ[k]. Long-run variance is γ[0] + 2 Σ (1−k/(L+1)) γ[k] for lags 1 through L. The standard error is its square root after division by N. Nonpositive variance withholds the statistic. This diagnostic does not establish skill.
- A geometric annual illustration uses ending index^(A/N) − 1. Calmar divides it by positive maximum drawdown only with `approve_same_window` explicitly true. Zero denominators remain unavailable. Benchmark analytics require a separately aligned benchmark.
- The descriptive daily tail ratio divides the linearly interpolated 95th percentile of signed **returns** by the absolute 5th percentile, at zero-based ranks (N−1)p. It requires 100 consecutive days and a nonzero denominator. It uses no annualization.
- Daily loss is signed −return. VaR uses ascending nearest rank ceil(qN). CVaR uses exactly the worst (1−q)N observations by mass, prorating the boundary. The minimum is 100 days at 95% and 500 at 99%. Lag 1 and 5 use Pearson correlation on paired, varying samples with at least two pairs. Skew and excess kurtosis use adjusted sample moments. Jarque–Bera uses those adjusted moments for N ≥ 8 and the two-degree asymptotic tail probability. These are descriptive diagnostics.
- Calculations use 70-digit decimal working precision and retain full values until display. At high-water comparisons a numerical tolerance of 10⁻⁵⁴ suppresses compounding noise. Index values outside 10⁻¹⁸ to 10¹⁸ are refused. Fractional ratios in the ledger use exact arithmetic.

Implementation and verification were AI-assisted. Automated checks establish local example behavior. Live broker connectivity, investment performance and independent human acceptance remain outside that scope.
