# Cyberdeck App Store integration (ready, not applied)

`cyberdeck-app-store-unified-feed.patch` wires the signed Unified Release System feed into Cyberdeck App Store 1.0.1 (commit a39c32e). It applies cleanly with `patch -p1`.

What it does:

- Adds `cyberdeck_app_store/release_feed.py`. It loads `data/release-catalog.json`, checks the detached Ed25519 signature in `data/release-catalog.json.sig` with the store's existing `data/catalog-signing.pub`, and rejects a modified or unsigned feed without breaking the store.
- `core.load_catalog()` merges every feed release that the store catalog does not already carry into the Cyberdeck category: Cyberdeck App Store, Cyberdeck OS, Humanity Ascends, The Neighborhood web app, Social Media Signature, X Analytics Returns (XAR), and all 15 bots. These entries use the new display kinds `extension`, `bot` and `link`, and their detail page shows a Get extension / Get download / Open bot button that opens the verified https link.
- The Updates view gets an "All VeteranPrepper releases" list with every release in the feed, its latest version, the installed version when the store can detect it (suite apps, and browser extensions by their manifest name), and an Update ready badge when a newer version exists.
- A feed that fails its signature check is ignored, and the store keeps working from its own signed `catalog.json`.

Checked on the box: the patch applies cleanly to 1.0.1, `--check-catalog` reports 41 apps, the Cyberdeck category lists 27 entries on this box (The Neighborhood Android APK stays hidden where APKs are not supported), `--check-updates` lists all 28 releases, and a tampered feed is ignored.

Not done here: no visual light/dark review of the new rows, and nothing is pushed to `venuspcs/cyberdeck-app-store`.
