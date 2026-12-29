# Outcome OS A · Workroom

This extension works offline with fictional data. It uses a local SQLite event history, standard Python 3.12 and a browser. In this folder run `python3 -B serve.py --port 0`, open the printed address and keep the terminal running. Ctrl+C closes the server. Restart from the same folder to reopen a job. The portfolio launcher supplies its own dedicated state directory. Stay with one launch method to keep seeing the same jobs.

## Try a decision

1. Choose a question and start the example or write your own request. The selected rule determines which facts are needed. In this offline version you enter those facts yourself. It does no language inference.
2. Fill the example or type your figures. Leave anything unconfirmed blank. Verify the stated assumptions and save. Include an owner note. Review, then approve a Word download without downloading yet.
3. Change one number. Preview the change. The saved result and its permission stay in place during preview. Save the correction and watch the old permission retire. Try contributor mode with comments only, or delegate exactly one existing field and try another. These roles demonstrate scope checks in one local session. They provide no authentication.
4. Review the revised work, approve it and stop the server. Relaunch and choose the saved job. Download Word and save the work record. Open the DOCX in a compatible editor. Check the request, decision, calculation, correction and note. The JSON includes exact fractions, sources and event digests. It is an inspection copy. Changes to a detached Word or JSON file do not update the job or authorize external actions.

## Three different rules

* Production requires both enough time for setup plus quantity divided by throughput, and a fee covering variable cost, setup and dispatch. A higher fee cannot create time.
* Service compares the net fee divided by the full working time to a minimum hourly rate. The minimum billable fee covers the whole job rounded up to the next cent if needed.
* Stock rounds up to whole batches and subtracts the protected reserve from what is on hand. A shortfall requires extra usable material even if the shelf total looks sufficient.

Decisions compare exact rational values. Money normally displays to cents and time or stock to six decimals. A rounded display can conceal a tiny difference. Inspect the exact values in the saved work record. Review is bound to saved content, and Word approval includes the file digest. It permits repeat downloads of this unchanged version only. Sending, purchasing and external collaboration are unavailable. Untrusted users on the same computer are outside the local demonstration's security boundary.

Run `python3 -B -m unittest -v test_work` from this folder. Tests include correction, restart, narrow delegation, changed permissions, fractional cents, missing inputs and damaged records.
