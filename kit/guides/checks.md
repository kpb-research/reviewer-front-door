# Workflow checks

Use Python 3.12 with its standard library and a modern browser. There are no packages to install. From this directory run

```sh
python3 -B serve.py --port 0 --state ./LocalData
```

Open the printed address on the same computer. Leave the terminal running. Stop with Ctrl+C, then use the same command to restart. The address may change. The state folder holds only this demo's applied changes in a local SQLite file. Without `--state` changes last until the process exits. Keep downloads in a separate folder. Use fictional information only.

## Cost per accepted job

This supplement compares the expected cost of delivering a fixed number of accepted jobs. The original Decision Studio compares expected net value per attempt and separately examines provider economics. This exercise assumes serial checking, independent retries at a fixed rate, fees and checking time on every try, and no fixed costs. Usability is an assumption.

1. In **Transcript cleanup**, compare the total and minutes for one accepted job. Change only Birch usability to 48% and select **Calculate**. Aster now costs less because Birch needs more attempts.
2. In **Catalog entries**, change the hourly rate from 18 to 48. Slate's shorter review time now offsets its higher fee. Try 30 for a tie. Set a method to 0% usability to see why its cost per accepted job cannot be quoted.
3. Download the JSON plan. Reopen it at the bottom of the page to verify the calculation and edit the assumptions in the form. The CSV contains formulas for spreadsheet readers that support English formulas with comma separators. Edit columns B through F, entering usability as e.g. 48 for 48%. Keep job count and hourly rate equal across rows. Some readers display formulas as text. The plan JSON includes exact dollar fractions and rounded results.

Expected attempts equal accepted jobs divided by usable fraction. Review minutes and fees scale with attempts. Total outlay adds review minutes times the hourly rate divided by 60. Comparisons use exact fractions before display rounding. Enter positive whole jobs, nonnegative minutes and dollars, and usability from 0 to 100. Inputs allow up to six whole digits and two decimals except whole jobs.

## Guarded handoff

1. Select **Gallery installation**, choose **Alternate work.txt** and **Check and apply**. Expect HOLD. Download the JSON receipt before making another change.
2. Choose **Supplied files** and check again. Expect APPLIED. Save the receipt. Restart with the same state folder, open the new address and reopen that receipt. Select **Retry saved request**. Expect NO_CHANGE, with the same note and work. Change the request ID and use alternate content to test a stale predecessor.
3. Select **Archive indexing**. Repeat with **Alternate evidence**, then the supplied files. Test **Archive indexing · newer copy** with the original request for another stale predecessor. Inspect the current content after each attempt. Each selection starts a separate copy. Reopen a receipt to return to its copy.

`examples.json` contains the literal UTF-8 files and SHA-256 mapping. Preserve its exact bytes including line endings. The server checks the manifest and each blob. Each project has one allowed transition. The candidate ID hashes the content of `work.txt`. The one-file tree ID hashes its relative path `work.txt`, one zero byte and the file contents, including the final newline. The owner note stays separate. Receipts distinguish the submitted expectations, approved pins, actual observations and work before and after. Change any expected identifier to another well-formed SHA-256 to test refusal.

The server verifies the saved application again before evaluating a retry. It records one application atomically per copy. Reopening recalculates the receipt and checks the current local state without restoring or overwriting it. A historical receipt can be inspected without its database. An exact retry requires the saved application. These checks demonstrate file identity and replay on fictional inputs. They do not authenticate an author, prove the truth of the evidence, inspect Git objects or dispatch work.

## Verification and source

Run `python3 -B -m unittest -v test_checks` here. This standalone exercise builds on the decision concepts in `decision-studio-reviewer` at `a9332d27fea0f34ad369442986d23edd08aa09ab` and the predecessor and retry rules in `continuation-receipt-reviewer` at `0ff1ef61c1cf9d433b237b8fa453e02a43176254`. Those identifiers are actual source commits. The two original reviewer tools remain separate. This AI-assisted supplement uses its own deterministic calculations, local persistence and new fictional examples.
