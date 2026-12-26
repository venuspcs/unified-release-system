#!/usr/bin/env python3
"""Tests for the release system, using small fake products under /tmp/rs-tests."""
import hashlib, json, os, shutil, subprocess, sys, unittest, zipfile

RS = os.path.join(os.path.dirname(os.path.dirname(os.path.realpath(__file__))), "release")
BASE = "/tmp/rs-tests"
ANDROID_TOOLS = "/workspace/neighborhood-android/.tools/android-16"
JDK = "/workspace/neighborhood-android/.tools/jdk-21.0.13.1+2/bin"
REAL_APK = "/workspace/neighborhood-android/release/TheNeighborhood-0.8.6.2.apk"
CERT = "3B:91:67:E4:EF:D5:4A:C0:0B:99:D8:CF:71:49:1E:6B:87:62:1C:5A:AB:57:F5:B0:46:D0:58:F4:65:AD:04:7D"

def env_for(root):
    e = dict(os.environ)
    e.update(RS_PRODUCTS=os.path.join(root, "products"), RS_STATE=os.path.join(root, "state"), RS_OUT=os.path.join(root, "out"),
             RS_APPROVALS=os.path.join(root, "approvals"), RS_MUSE=os.path.join(root, "muse"))
    return e

def rs(root, *args, path_prepend=None):
    e = env_for(root)
    if path_prepend:
        e["PATH"] = path_prepend + os.pathsep + e["PATH"]
        e["FAKE_GH_DIR"] = os.path.join(path_prepend, "ghdata")
        if os.environ.get("FAKE_GH_CORRUPT"):
            e["FAKE_GH_CORRUPT"] = os.environ["FAKE_GH_CORRUPT"]
    p = subprocess.run([sys.executable, RS] + list(args), env=e, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return p.returncode, p.stdout.decode()

def fake_gh_dir(root):
    d = os.path.join(root, "fakebin")
    os.makedirs(d, exist_ok=True)
    gh = os.path.join(d, "gh")
    shutil.copy(os.path.join(os.path.dirname(os.path.realpath(__file__)), "fake_gh.py"), gh)
    os.chmod(gh, 0o755)
    return d

def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()

def bind(hashes):
    return hashlib.sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest()

class Base(unittest.TestCase):
    def setUp(self):
        os.makedirs(BASE, exist_ok=True)
        self.root = os.path.join(BASE, self._testMethodName)
        shutil.rmtree(self.root, ignore_errors=True)
        for d in ("products", "state", "out", "approvals", "muse", "src", "dist"):
            os.makedirs(os.path.join(self.root, d))
        self.src = os.path.join(self.root, "src")
        self.dist = os.path.join(self.root, "dist")
        open(os.path.join(self.src, "VERSION"), "w").write("1.2.3\n")
        open(os.path.join(self.src, "app.py"), "w").write("VERSION = '1.2.3'\nprint('hello')\n")
        self.art = os.path.join(self.dist, "fake-1.2.3.zip")
        self.make_zip(self.art, {"app/gui.txt": "About page\nDonate on GitHub Sponsors\n"})
        self.manifest = {
            "id": "fake", "name": "Fake App", "source": self.src,
            "version": {"file": os.path.join(self.src, "VERSION"), "kind": "text"},
            "stale_scan": {"roots": [self.src], "patterns": ["VERSION\\s*=\\s*'(\\d+\\.\\d+\\.\\d+)'"]},
            "artifacts": [{"path": self.art, "target": "zip"}],
            "secret_scan": {"roots": [self.src]},
            "test": {"suites": [{"name": "always passes", "command": ["true"]}]},
            "publish": [{"kind": "github-release", "repo": "example/fake", "tag": "v{version}"}],
        }
        self.save_manifest()

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def save_manifest(self):
        json.dump(self.manifest, open(os.path.join(self.root, "products", "fake.json"), "w"))

    def make_zip(self, path, files):
        with zipfile.ZipFile(path, "w") as z:
            for n, c in files.items():
                z.writestr(n, c)

    def hashes(self):
        return {self.art: sha(self.art) if os.path.exists(self.art) else None}

    def all_gates_pass(self):
        for c in ("check", "test", "audit"):
            rc, o = rs(self.root, c, "fake")
            self.assertEqual(rc, 0, o)

    def write_muse(self, result="pass"):
        json.dump({"product": "fake", "version": "1.2.3", "result": result, "bind": bind(self.hashes())},
                  open(os.path.join(self.root, "muse", "fake-1.2.3.json"), "w"))

    def write_approval(self, **over):
        d = {"product": "fake", "version": "1.2.3", "bind": bind(self.hashes())}
        d.update(over)
        json.dump(d, open(os.path.join(self.root, "approvals", "fake-1.2.3.json"), "w"))

    def latest(self, gate):
        return json.load(open(os.path.join(self.root, "state", "fake", gate + "-latest.json")))

class TestGates(Base):
    def test_baseline_check_passes(self):
        rc, o = rs(self.root, "check", "fake")
        self.assertEqual(rc, 0, o)

    def test_changed_artifact_invalidates_gates(self):
        self.all_gates_pass()
        rc, o = rs(self.root, "status", "fake")
        self.assertIn("check:ok", o)
        with open(self.art, "ab") as f:
            f.write(b"changed")
        rc, o = rs(self.root, "status", "fake")
        for g in ("check", "test", "audit"):
            self.assertIn(g + ":stale", o, o)
        self.write_muse(); self.write_approval()
        rc, o = rs(self.root, "publish", "fake")
        self.assertEqual(rc, 3, o)
        self.assertIn("STALE", o)

    def test_publish_refuses_without_any_gate(self):
        rc, o = rs(self.root, "publish", "fake")
        self.assertEqual(rc, 3)
        self.assertIn("REFUSED", o)

    def test_publish_refuses_without_check(self):
        rs(self.root, "test", "fake"); rs(self.root, "audit", "fake")
        self.write_muse(); self.write_approval()
        rc, o = rs(self.root, "publish", "fake")
        self.assertEqual(rc, 3, o)
        self.assertIn("gate check is MISSING", o)

    def test_publish_refuses_without_test(self):
        rs(self.root, "check", "fake"); rs(self.root, "audit", "fake")
        self.write_muse(); self.write_approval()
        rc, o = rs(self.root, "publish", "fake")
        self.assertEqual(rc, 3, o)
        self.assertIn("gate test is MISSING", o)

    def test_publish_refuses_without_audit(self):
        rs(self.root, "check", "fake"); rs(self.root, "test", "fake")
        self.write_muse(); self.write_approval()
        rc, o = rs(self.root, "publish", "fake")
        self.assertEqual(rc, 3, o)
        self.assertIn("gate audit is MISSING", o)

    def test_publish_refuses_failed_test(self):
        self.manifest["test"]["suites"] = [{"name": "fails", "command": ["false"]}]
        self.save_manifest()
        rs(self.root, "check", "fake"); rs(self.root, "test", "fake"); rs(self.root, "audit", "fake")
        self.write_muse(); self.write_approval()
        rc, o = rs(self.root, "publish", "fake")
        self.assertEqual(rc, 3, o)
        self.assertIn("gate test is FAILED", o)

    def test_publish_refuses_without_muse(self):
        self.all_gates_pass(); self.write_approval()
        rc, o = rs(self.root, "publish", "fake")
        self.assertEqual(rc, 3, o)
        self.assertIn("Muse verification not recorded", o)

    def test_publish_refuses_failed_muse(self):
        self.all_gates_pass(); self.write_muse("fail"); self.write_approval()
        rc, o = rs(self.root, "publish", "fake")
        self.assertEqual(rc, 3, o)
        self.assertIn("Muse", o)

    def test_publish_refuses_without_approval(self):
        self.all_gates_pass(); self.write_muse()
        rc, o = rs(self.root, "publish", "fake")
        self.assertEqual(rc, 3, o)
        self.assertIn("approval file is missing", o)

    def test_publish_refuses_approval_for_other_hashes(self):
        self.all_gates_pass(); self.write_muse(); self.write_approval(bind="0" * 64)
        rc, o = rs(self.root, "publish", "fake")
        self.assertEqual(rc, 3, o)
        self.assertIn("approval file does not match", o)

    def test_publish_dry_run_ready_when_everything_matches_but_never_publishes(self):
        self.all_gates_pass(); self.write_muse(); self.write_approval()
        rc, o = rs(self.root, "publish", "fake")
        self.assertEqual(rc, 0, o)
        self.assertIn("Dry run only; nothing published", o)
        gh = fake_gh_dir(self.root)
        rc, o = rs(self.root, "publish", "fake", "--execute", path_prepend=gh)
        self.assertEqual(rc, 0, o)
        self.assertIn("published and verified", o)

    def test_publish_never_creates_approval(self):
        self.all_gates_pass(); self.write_muse()
        gh = fake_gh_dir(self.root)
        rs(self.root, "publish", "fake"); rs(self.root, "publish", "fake", "--execute", path_prepend=gh)
        self.assertEqual(os.listdir(os.path.join(self.root, "approvals")), [])

class TestChecks(Base):
    def test_stale_version_caught(self):
        open(os.path.join(self.src, "app.py"), "w").write("VERSION = '1.2.2'\n")
        rc, o = rs(self.root, "check", "fake")
        self.assertEqual(rc, 1, o)
        self.assertIn("stale hardcoded version 1.2.2", o)
        self.assertIn("app.py:1", o)

    def test_planted_fake_secret_caught(self):
        fake = "ghp_" + "A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6Q7r8"
        open(os.path.join(self.src, "config.js"), "w").write("const token = '%s';\n" % fake)
        rc, o = rs(self.root, "check", "fake")
        self.assertEqual(rc, 1, o)
        self.assertIn("GitHub token", o)
        self.assertIn("config.js:1", o)
        self.assertNotIn(fake, o)  # never prints the value
        rc, o = rs(self.root, "audit", "fake")
        self.assertEqual(rc, 1, o)
        self.assertNotIn(fake, o)

    def test_planted_private_key_caught(self):
        open(os.path.join(self.src, "leak.txt"), "w").write("-----BEGIN PRIVATE" + " KEY-----\nabc\n")
        rc, o = rs(self.root, "check", "fake")
        self.assertEqual(rc, 1, o)
        self.assertIn("private key block", o)

    def test_donate_rule_violation_caught_store_build(self):
        store = os.path.join(self.dist, "fake-1.2.3-Store.zip")
        self.make_zip(store, {"gui.txt": "Donate on GitHub Sponsors\nms-windows-store://downloadsandupdates\n"})
        self.manifest["artifacts"].append({"path": store, "target": "store"})
        self.manifest["edition_rules"] = [{"name": "Store", "artifact": store, "donate": "stripped", "must_contain": ["ms-windows-store://downloadsandupdates"]}]
        self.save_manifest()
        rc, o = rs(self.root, "check", "fake")
        self.assertEqual(rc, 1, o)
        self.assertIn("Donate UI still present in Store build", o)

    def test_donate_rule_ok_when_stripped(self):
        store = os.path.join(self.dist, "fake-1.2.3-Store.zip")
        self.make_zip(store, {"gui.txt": "Thank you for your purchase!\nms-windows-store://downloadsandupdates\n"})
        self.manifest["edition_rules"] = [{"name": "Store", "artifact": store, "donate": "stripped", "must_contain": ["ms-windows-store://downloadsandupdates", "Thank you for your purchase!"]}]
        self.save_manifest()
        rc, o = rs(self.root, "check", "fake")
        self.assertEqual(rc, 0, o)

    def test_donate_missing_where_required_caught(self):
        self.make_zip(self.art, {"app/gui.txt": "About page, no support button\n"})
        self.manifest["edition_rules"] = [{"name": "free", "artifact": self.art, "donate": "kept"}]
        self.save_manifest()
        rc, o = rs(self.root, "check", "fake")
        self.assertEqual(rc, 1, o)
        self.assertIn("Donate", o)

    def test_cybervault_style_free_rule_catches_license_gate_and_price(self):
        self.make_zip(self.art, {"web/index.html": "<section id='license-gate'>Activate License</section><b>$21.99</b>"})
        self.manifest["edition_rules"] = [{"name": "free+donate", "artifact": self.art, "donate": "required", "donate_markers": ["sponsors/venuspcs"],
                                           "no_license_gate": True, "no_price_text": True}]
        self.save_manifest()
        rc, o = rs(self.root, "check", "fake")
        self.assertEqual(rc, 1, o)
        self.assertIn("license key gate still present", o)
        self.assertIn("price text still present", o)
        self.assertIn("Donate button missing", o)

    def test_missing_artifact_caught(self):
        os.remove(self.art)
        rc, o = rs(self.root, "check", "fake")
        self.assertEqual(rc, 1, o)
        self.assertIn("artifact missing", o)

    def test_checksum_mismatch_caught(self):
        sums = os.path.join(self.dist, "SHA256SUMS")
        open(sums, "w").write("%s  fake-1.2.3.zip\n" % ("0" * 64))
        self.manifest["checksums"] = [sums]
        self.save_manifest()
        rc, o = rs(self.root, "check", "fake")
        self.assertEqual(rc, 1, o)
        self.assertIn("checksum", o)

    def test_package_writes_checksums_and_present_tense_notes(self):
        rc, o = rs(self.root, "package", "fake")
        self.assertEqual(rc, 0, o)
        d = os.path.join(self.root, "out", "fake", "1.2.3")
        self.assertIn(sha(self.art), open(os.path.join(d, "SHA256SUMS.release-system")).read())
        self.assertTrue(os.path.exists(self.art))  # referenced in place, not moved

    def test_build_without_script_is_honest(self):
        rc, o = rs(self.root, "build", "fake")
        self.assertEqual(rc, 2, o)
        self.assertIn("NOT BUILT", o)

@unittest.skipUnless(os.path.exists(REAL_APK), "real signed APK not available")
class TestAndroid(Base):
    def android_manifest(self, cert):
        apk = os.path.join(self.dist, "TheNeighborhood-0.8.6.2.apk")
        shutil.copyfile(REAL_APK, apk)
        self.art = apk
        self.manifest["artifacts"] = [{"path": apk, "target": "android-apk"}]
        self.manifest["android"] = {"package_id": "site.theneighborhood.app", "cert_sha256": cert, "apks": [apk],
                                    "build_tools": ANDROID_TOOLS, "java_home": os.path.dirname(JDK)}
        open(os.path.join(self.src, "VERSION"), "w").write("0.8.6.2\n")
        open(os.path.join(self.src, "app.py"), "w").write("print('hello')\n")
        self.save_manifest()

    def test_correct_android_cert_passes(self):
        self.android_manifest(CERT)
        rc, o = rs(self.root, "check", "fake")
        self.assertEqual(rc, 0, o)
        self.assertIn("cert SHA-256 matches", o)

    def test_wrong_android_cert_caught(self):
        self.android_manifest("00:11:22:33:44:55:66:77:88:99:AA:BB:CC:DD:EE:FF:00:11:22:33:44:55:66:77:88:99:AA:BB:CC:DD:EE:FF")
        rc, o = rs(self.root, "check", "fake")
        self.assertEqual(rc, 1, o)
        self.assertIn("signing certificate mismatch", o)

    def test_wrong_package_id_caught(self):
        self.android_manifest(CERT)
        self.manifest["android"]["package_id"] = "com.example.other"
        self.save_manifest()
        rc, o = rs(self.root, "check", "fake")
        self.assertEqual(rc, 1, o)
        self.assertIn("package id", o)

    def test_version_code_not_rising_caught(self):
        self.android_manifest(CERT)
        self.manifest["android"]["previous_version_code"] = 80602
        self.save_manifest()
        rc, o = rs(self.root, "check", "fake")
        self.assertEqual(rc, 1, o)
        self.assertIn("not higher than previous", o)

class TestWhyItsFree(Base):
    def setup_rule(self, files, kind="free", after="1.2.3", version=None):
        self.make_zip(self.art, files)
        self.manifest["why_its_free"] = {"after_version": after, "editions": [{"kind": kind, "artifact": self.art}]}
        self.save_manifest()

    def test_future_free_build_without_link_caught(self):
        self.setup_rule({"gui.txt": "About\n"}, after="1.2.2")
        rc, o = rs(self.root, "check", "fake")
        self.assertEqual(rc, 1, o)
        self.assertIn("missing link to https://www.veteranprepper.org/p/why-its-free.html", o)

    def test_future_free_build_with_leftover_donate_caught(self):
        self.setup_rule({"gui.txt": "<a href='https://www.veteranprepper.org/p/why-its-free.html'>Why it's free</a>\n<button>Donate</button>\n<a href='https://cash.app/$x'>x</a>\n"}, after="1.2.2")
        rc, o = rs(self.root, "check", "fake")
        self.assertEqual(rc, 1, o)
        self.assertIn("leftover Donate/Contribute/Sponsor/payment UI", o)

    def test_future_free_build_ok(self):
        self.setup_rule({"gui.txt": "<p>This app is free. <a href='https://www.veteranprepper.org/p/why-its-free.html'>Why it's free</a></p>\n"}, after="1.2.2")
        rc, o = rs(self.root, "check", "fake")
        self.assertEqual(rc, 0, o)
        self.assertIn("rule, free edition", o)

    def test_future_paid_build_with_why_its_free_caught(self):
        self.setup_rule({"gui.txt": "<a href='https://www.veteranprepper.org/p/why-its-free.html'>Why it's free</a>\n"}, kind="paid", after="1.2.2")
        rc, o = rs(self.root, "check", "fake")
        self.assertEqual(rc, 1, o)
        self.assertIn("paid build carries", o)

    def test_already_released_version_not_failed(self):
        self.setup_rule({"gui.txt": "Donate on GitHub Sponsors\n"}, after="1.2.3")
        rc, o = rs(self.root, "check", "fake")
        self.assertEqual(rc, 0, o)
        self.assertIn("is not checked against it", o)

if __name__ == "__main__":
    unittest.main(verbosity=2)
