# Running the offline portfolio kit

Extract the **complete** distribution to a writable local folder. Keep hidden files, including the desk’s pinned `.sources` folder. Use the extracted package for these commands. This repository’s `kit/launch.py` is the launcher component alone.

Use Python 3.12 and Node.js 24 on PATH. The launcher uses POSIX process groups and file locking. The tested platform is macOS. No package installation, credentials or online setup are part of launch.

```sh
python3 -I -S -B launch.py
```

Keep the terminal open. The printed loopback address opens the index. If no browser opens, copy that address. Each restart may assign new ports. Press Ctrl+C before restarting. Add `--no-browser` to skip automatic opening or `--verify-only` to check the file inventory and link markers without starting services, probing Node or writing state.

Workroom and Checks reuse local databases under `LocalData/`. Keep this folder private. Use one launcher per extraction and keep downloads outside the package. For a fresh start, extract another copy. Complete pending work before stopping. The launcher stops all services if one exits.

Use only a trusted ZIP. The package manifest detects changed files, without authenticating the distributor. The index serves the verified start page and files under `evidence/`, `guides/` and `sources/`. It does not expose the databases. The app servers have separate routes. A regular Finder `.DS_Store` is ignored by the launcher. The desk checks the exact pin trees independently, so avoid modifying hidden folders.

For maintainers, run `python3 -I -S -B tests/test_launcher.py` in the repository with the same runtimes. The tests use temporary stand-ins and include a 25-second startup timeout.
