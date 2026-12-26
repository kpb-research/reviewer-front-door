# Does the first file match?

A reviewer chose **Corrected** and received **Conflict**. During the press, a late update moved the selector. A second download could hide that error.

## Try it locally

Download and extract the repository. With Python 3.10 or newer, run this in the extracted folder.

```sh
python3 -IB Open_local.py --no-browser
```

Open the printed address in a fresh Chrome profile. Use one tab and fictional data. The launcher serves only the page on `127.0.0.1:42861`. If the port is busy, stop. Edits and approval stay in that browser profile at that address. Stop the launcher with Ctrl+C.

1. Choose **Corrected**, then **Approve & get Word**. Open the first file. Expect Corrected, revision 1, Rp0 overdue and **Prepare the request**.
2. Add a short note. Change overdue to `25000`. Expect **Wait before preparing**. Approve the new file and check revision 2 and your unchanged note.
3. Download JSON. Compare its approval fingerprint with Word. Editing, switching cases or revoking approval cancels access to both formats. Files already saved remain on disk.

## What changed

The selector stays in place during verification. Late results cannot authorize a different revision. A failed save pauses review and clears the old decision. From a fresh page, choosing Corrected and getting the first file took **two activations instead of three**. Getting both took three instead of four. Counts exclude typing and scrolling.

In prior automated Chrome checks, an independent reviewer matched 12 Word/JSON pairs to approved revisions, including two pairs unchanged after browser restarts. Separate checks edited and reopened Word documents programmatically. Native Word rendering, physical phones and human acceptance remain untested.

The page preserves the original local review, including its “Private” labels. It uses synthetic data and fixed rules. Approval covers local downloads only. No application is sent. The source fingerprints identify the starting examples. The underlying records are not included.

[File checksums](SHA256SUMS) · [Portfolio context](https://github.com/kpb-research/showcase/blob/main/cases/reviewer-web.md) · [Earlier Decision Studio](https://github.com/kpb-research/decision-studio-reviewer)
