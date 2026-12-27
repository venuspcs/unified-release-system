# Unified Release System

> **[💖 Help me keep this free - Sponsor Now →](https://github.com/sponsors/venuspcs)**

The Unified Release System is one command-line tool that checks, tests, audits, packages and publishes every VeteranPrepper release: Linux and Windows software, Cyberdeck OS, Android and web apps, browser extensions and bots. It also builds the signed release feed `release-catalog.json` that the Cyberdeck App Store reads, so the Cyberdeck and Updates views can show everything in the release feed and flag new versions.

It uses Python 3 and the standard library. Live publishing uses the GitHub CLI (`gh`), and signing uses OpenSSL 3.5+.

## Commands

```
./release status                 # table of all products: source version, live version, artifacts, last gates
./release check <product>        # version, stale versions, artifacts, checksums, edition rules, Android signing, secrets, signing-key guard
./release test <product>         # runs the product's test suites
./release audit <product>        # secret scan, signing-key guard, dependency hooks (Go, Node, Python, Android), TLS / post-quantum check
./release package <product>      # writes checksums and draft release notes (present tense) to out/<product>/<version>/
./release publish <product>      # dry run: shows the plan and what blocks publishing
./release publish <product> --execute   # live publish, only when every gate, Muse verification and approval match
./release catalog                # builds and signs catalog/release-catalog.json from the product manifests and GitHub releases
./release verify-catalog [path]  # checks the feed signature and schema
./release security-scan [root]   # scans this repository for private keys, tokens and secrets
./release build <product>        # wraps the product's build script; refuses to overwrite existing artifacts
./release keys inventory|backup|verify-backup
```

Gate results are tied to the SHA-256 hashes of the artifacts. If any artifact changes, the old results show as stale and must run again.

## Publishing

`publish` refuses unless all of these are true for the exact same artifact hashes:

1. `check`, `test` and `audit` pass.
2. Muse verification is recorded: `./release record-muse <product> pass --note "..."`.
3. Richard's approval file exists: `approvals/<product>-<version>.json` with `product`, `version` and `bind` (the artifact set id printed by publish). Only Richard's approval creates this file.

With `--execute`, and only when all three match, the tool:

- creates the GitHub release when it does not exist, uploads the artifacts and a `SHA256SUMS` file, then downloads every uploaded asset again and compares its SHA-256 with the local file;
- runs a Cloudflare Worker or Pages deploy command from the manifest (`"kind": "cloudflare-worker"`) and checks the live version when the manifest names a health URL;
- writes a staging handoff for veteranprepper.org page updates, which are edited in Blogger;
- writes handoff files for stores without an API (Partner Center, Chrome Web Store, Edge, AMO, winget);
- rebuilds and signs `catalog/release-catalog.json`.

## Release feed

Each manifest in `products/` has a `catalog` block with the release type, platforms, GitHub repo and tag, and the asset names. `./release catalog` reads the matching GitHub release, takes each asset's SHA-256 from GitHub's asset digest, checks that the manifest version matches the tag, checks bot links, and signs the feed.

`release-catalog.json` follows `schema/release-catalog.schema.json`. Every entry has `type` (`software`, `extension`, `bot`, `os`, `mobile`), `platforms`, `version`, `repo`, `homepage`, `download_url`, `install_method`, `update_check` and `artifacts` with SHA-256 values. Shareable Grok bots publish no version number, so their `version` is `null`.

The signature is a detached 64-byte Ed25519 signature in `release-catalog.json.sig`, the same format and the same key as the Cyberdeck App Store catalog. The private key stays outside this repository (set `RS_CATALOG_KEY` to its path). The public key is `keys/catalog-signing.pub`.

Verify a downloaded feed:

```
openssl pkeyutl -verify -pubin -inkey keys/catalog-signing.pub -rawin -in release-catalog.json -sigfile release-catalog.json.sig
```

`integration/cyberdeck-app-store/` holds the ready patch that adds the feed to the Cyberdeck App Store Cyberdeck and Updates views.

## Signing-key guard

`check` and `audit` fail when a private key or secret file (`*.pem`, `*.key`, `*.p12`, `.env` and similar, or any file holding a private key block) sits inside a product source tree or a release artifact, when git tracks such a file, or when a git checkout does not ignore `*.pem` and `*.key`. Public keys (`*.pub`) are allowed.

## Tests

```
python3 -m unittest discover -s tests -p 'test_*.py' -v
```

The tests use fake products in `/tmp/rs-tests` and a fake `gh` in `tests/fake_gh.py`, so they never publish anything.

## Why it's free

The Unified Release System is free. Read why here: [Why It's Free!](https://www.veteranprepper.org/p/why-its-free.html)
