# Offline public source packaging

The allowlist starts empty because no emulator files have been approved for
redistribution in this work package. An empty allowlist blocks archive creation.

For each candidate, review the exact committed bytes, provenance, redistribution
rights, required license notices, dependencies, and suitability for public
disclosure. Record an exact repository-relative path and its lowercase SHA-256
in `public_release_allowlist.json`. Keep the manifest under review alongside
source changes. Review again before updating any digest. Use the same trusted
manifest and checkout for both commands.

```sh
python3 tools/public_release.py build /path/to/new-source.zip
python3 tools/public_release.py verify /path/to/new-source.zip
python3 -m unittest discover -s tools -p test_public_release.py
```

The packager uses Python's standard library and Git with support for
`--no-lazy-fetch`. It reads only selected blobs from one local HEAD tree. ZIP
members have fixed timestamps and permissions. Verification regenerates the
expected archive and compares bytes without extracting the candidate. Keep the
archive outside the private checkout. The archive carries no Git history or
private commit identifier.

The path and text checks are guardrails. Human review must identify proprietary
or decompiled content, embedded assets, credentials and private references that
can appear in ordinary source text. This tool establishes archive fidelity to
the supplied manifest and source tree. It provides no licensing decision,
signature, portability guarantee or standalone build validation.
