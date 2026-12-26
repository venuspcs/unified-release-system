#!/usr/bin/env python3
"""Tests for Unified Release System 1.0.0 additions: live publish verification, catalog feed, signing-key guard,
dependency hooks, repository security scan."""
import json, os, shutil, subprocess, sys, unittest

HERE = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, HERE)
from test_release import Base, rs, fake_gh_dir, sha  # noqa: E402

ROOT = os.path.dirname(HERE)
PUB = os.path.join(ROOT, "keys", "catalog-signing.pub")
KEY = os.environ.get("RS_CATALOG_KEY", "/workspace/secrets/catalog-signing/catalog-signing.key")


class TestLivePublish(Base):
    def ready(self):
        self.all_gates_pass(); self.write_muse(); self.write_approval()

    def test_execute_uploads_and_verifies_redownload(self):
        self.ready()
        gh = fake_gh_dir(self.root)
        rc, o = rs(self.root, "publish", "fake", "--execute", path_prepend=gh)
        self.assertEqual(rc, 0, o)
        self.assertIn("OK   fake-1.2.3.zip", o)
        self.assertIn("OK   SHA256SUMS", o)
        data = os.path.join(gh, "ghdata", "example__fake", "v1.2.3")
        self.assertEqual(sorted(os.listdir(data)), ["SHA256SUMS", "fake-1.2.3.zip"])
        self.assertEqual(sha(os.path.join(data, "fake-1.2.3.zip")), sha(self.art))

    def test_execute_detects_corrupted_upload(self):
        self.ready()
        gh = fake_gh_dir(self.root)
        os.environ["FAKE_GH_CORRUPT"] = "fake-1.2.3.zip"
        try:
            rc, o = rs(self.root, "publish", "fake", "--execute", path_prepend=gh)
        finally:
            del os.environ["FAKE_GH_CORRUPT"]
        self.assertEqual(rc, 5, o)
        self.assertIn("FAIL fake-1.2.3.zip", o)
        self.assertIn("VERIFICATION FAILED", o)

    def test_execute_still_refuses_without_approval(self):
        self.all_gates_pass(); self.write_muse()
        gh = fake_gh_dir(self.root)
        rc, o = rs(self.root, "publish", "fake", "--execute", path_prepend=gh)
        self.assertEqual(rc, 3, o)
        self.assertFalse(os.path.exists(os.path.join(gh, "ghdata")), "nothing may be uploaded without approval")

    def test_dry_run_uploads_nothing(self):
        self.ready()
        gh = fake_gh_dir(self.root)
        rc, o = rs(self.root, "publish", "fake", path_prepend=gh)
        self.assertEqual(rc, 0, o)
        self.assertFalse(os.path.exists(os.path.join(gh, "ghdata")))


class TestCatalog(unittest.TestCase):
    def setUp(self):
        self.dir = "/tmp/rs-tests-catalog-" + self._testMethodName
        shutil.rmtree(self.dir, ignore_errors=True)
        os.makedirs(self.dir)
        self.cat = os.path.join(self.dir, "release-catalog.json")
        shutil.copy(os.path.join(ROOT, "catalog", "release-catalog.json"), self.cat)
        shutil.copy(os.path.join(ROOT, "catalog", "release-catalog.json.sig"), self.cat + ".sig")

    def verify(self):
        p = subprocess.run([sys.executable, os.path.join(ROOT, "release"), "verify-catalog", self.cat], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        return p.returncode, p.stdout.decode()

    def test_signed_catalog_verifies(self):
        rc, o = self.verify()
        self.assertEqual(rc, 0, o)
        self.assertIn("signature: valid", o)

    def test_tampered_catalog_rejected(self):
        d = json.load(open(self.cat))
        d["products"][0]["version"] = "9.9.9"
        json.dump(d, open(self.cat, "w"), indent=2)
        rc, o = self.verify()
        self.assertEqual(rc, 1, o)
        self.assertIn("INVALID", o)

    def test_catalog_covers_every_release_type(self):
        d = json.load(open(self.cat))
        types = {p["type"] for p in d["products"]}
        for t in ("software", "os", "mobile", "extension", "bot"):
            self.assertIn(t, types)
        ids = {p["id"] for p in d["products"]}
        for i in ("aime", "cybervault", "cyberdeck-app-store", "cybershield", "cybernas", "rootvault", "linmuse", "cyberdeck-os",
                  "x-analytics-returns", "social-media-signature", "the-neighborhood", "bot-news-aggregator", "bot-savings-finder"):
            self.assertIn(i, ids)
        for p in d["products"]:
            for a in p["artifacts"]:
                self.assertRegex(a["sha256"] or "", r"^[0-9a-f]{64}$", p["id"])

    def test_signature_matches_app_store_public_key(self):
        store_pub = "/tmp/cas101/cyberdeck_app_store/data/catalog-signing.pub"
        if os.path.exists(store_pub):
            self.assertEqual(open(PUB).read().strip(), open(store_pub).read().strip())

    def test_signing_key_not_inside_repo(self):
        self.assertFalse(os.path.realpath(KEY).startswith(os.path.realpath(ROOT) + os.sep))
        for dp, dns, fns in os.walk(ROOT):
            if ".git" in dns:
                dns.remove(".git")
            for fn in fns:
                self.assertFalse(fn.endswith((".pem", ".key", ".p12", ".pfx")), os.path.join(dp, fn))


class TestGuards(Base):
    def test_private_key_in_source_tree_caught_by_guard(self):
        open(os.path.join(self.src, "private_signing_key.pem"), "w").write("" + "-----BEGIN " + "PRIVATE KEY-----\nAAAA\n-----END " + "PRIVATE KEY-----\n")
        rc, o = rs(self.root, "check", "fake")
        self.assertEqual(rc, 1, o)
        self.assertIn("signing-key guard: private key or secret file inside the source tree", o)

    def test_public_key_file_not_flagged(self):
        open(os.path.join(self.src, "release-signing.pub"), "w").write("-----BEGIN PUBLIC KEY-----\nAAAA\n-----END PUBLIC KEY-----\n")
        rc, o = rs(self.root, "check", "fake")
        self.assertEqual(rc, 0, o)
        self.assertIn("signing-key guard: no private keys", o)

    def test_git_repo_without_key_ignores_caught(self):
        subprocess.run(["git", "init", "-q", self.src], check=True)
        open(os.path.join(self.src, ".gitignore"), "w").write("*.pyc\n")
        rc, o = rs(self.root, "check", "fake")
        self.assertEqual(rc, 1, o)
        self.assertIn(".gitignore does not exclude", o)
        open(os.path.join(self.src, ".gitignore"), "w").write("*.pem\n*.key\n")
        rc, o = rs(self.root, "check", "fake")
        self.assertEqual(rc, 0, o)

    def test_rootvault_style_stale_test_version_caught(self):
        tools = os.path.join(self.root, "tools")
        os.makedirs(tools)
        open(os.path.join(tools, "verify-all.mjs"), "w").write("assert.equal(pkg.version, \"1.2.2\");\n")
        self.manifest["stale_scan"]["roots"].append(tools)
        self.manifest["stale_scan"]["patterns"].append("pkg\\.version,\\s*[\'\\\"](\\d+\\.\\d+\\.\\d+)")
        self.save_manifest()
        rc, o = rs(self.root, "check", "fake")
        self.assertEqual(rc, 1, o)
        self.assertIn("stale hardcoded version 1.2.2", o)
        self.assertIn("verify-all.mjs:1", o)

    def test_curly_apostrophe_why_its_free_accepted(self):
        open(os.path.join(self.src, "ui.html"), "w", encoding="utf-8").write("<a href=\"https://www.veteranprepper.org/p/why-its-free.html\">Why it\u2019s free</a>\n")
        self.manifest["why_its_free"] = {"after_version": "1.0.0", "editions": [{"kind": "free", "artifact": self.src, "source_dir": True}]}
        self.save_manifest()
        rc, o = rs(self.root, "check", "fake")
        self.assertIn("'Why it's free' rule, free edition (src): satisfied", o)

    def test_go_dependency_hook_runs(self):
        if not (shutil.which("govulncheck") or os.path.exists(os.path.expanduser("~/go/bin/govulncheck"))):
            self.skipTest("govulncheck not installed")
        open(os.path.join(self.src, "go.mod"), "w").write("module example.com/fake\n\ngo 1.22\n")
        open(os.path.join(self.src, "main.go"), "w").write("package main\n\nfunc main() {}\n")
        rc, o = rs(self.root, "audit", "fake")
        self.assertIn("dependency hook go (govulncheck)", o)

    def test_android_dependency_hook_flags_unpinned(self):
        open(os.path.join(self.src, "build.gradle"), "w").write("dependencies {\n  implementation 'com.example:lib:1.+'\n}\n")
        rc, o = rs(self.root, "audit", "fake")
        self.assertEqual(rc, 1, o)
        self.assertIn("unpinned dependency versions", o)

    def test_security_scan_flags_key_in_repo(self):
        repo = os.path.join(self.root, "repo")
        os.makedirs(repo)
        open(os.path.join(repo, ".gitignore"), "w").write("*.pem\n*.key\n")
        rc = subprocess.run([sys.executable, os.path.join(ROOT, "release"), "security-scan", repo], stdout=subprocess.PIPE).returncode
        self.assertEqual(rc, 0)
        open(os.path.join(repo, "leak.pem"), "w").write("" + "-----BEGIN " + "PRIVATE KEY-----\nAAAA\n-----END " + "PRIVATE KEY-----\n")
        p = subprocess.run([sys.executable, os.path.join(ROOT, "release"), "security-scan", repo], stdout=subprocess.PIPE)
        self.assertEqual(p.returncode, 1)
        self.assertIn("leak.pem", p.stdout.decode())


if __name__ == "__main__":
    unittest.main(verbosity=2)
