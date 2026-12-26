#!/usr/bin/env python3
"""One-time manifest update for Unified Release System 1.0.0 (kept for the record)."""
import json, os
P = "/workspace/unified-release-system/products"
def load(i): return json.load(open(os.path.join(P, i + ".json")))
def save(i, d):
    with open(os.path.join(P, i + ".json"), "w") as f:
        json.dump(d, f, indent=2, ensure_ascii=False); f.write("\n")

GH = "https://github.com/venuspcs/"
C = {}
C["aime"] = dict(type="software", platforms=["linux", "windows"], version="3.5.0",
    homepage="https://www.veteranprepper.org/p/aime-offline-ai-agent.html",
    github={"repo": "venuspcs/aime"},
    assets=[{"name": "AIME-3.5.0-x86_64.flatpak", "platform": "linux", "arch": "x86_64", "format": "flatpak-bundle"},
            {"name": "AIME-3.5.0-aarch64.flatpak", "platform": "linux", "arch": "aarch64", "format": "flatpak-bundle"},
            {"name": "AIME-3.5.0-win-x64.msi", "platform": "windows", "arch": "x64", "format": "msi"},
            {"name": "AIME-3.5.0-win-x64.zip", "platform": "windows", "arch": "x64", "format": "zip"}],
    primary_asset="AIME-3.5.0-x86_64.flatpak", install_method="flatpak install --user ./AIME-3.5.0-x86_64.flatpak (Linux); run the MSI (Windows)",
    license="Free", summary="Offline AI agent that runs on your own computer.",
    store={"suite": True, "kind": "flatpak", "flatpak_id": "io.github.venuspcs.AIME"})
C["cybervault"] = dict(type="software", platforms=["linux", "windows"], version="1.0.0",
    homepage=GH + "cybervault", github={"repo": "venuspcs/cybervault"},
    assets=[{"name": "cybervault_1.0.0_amd64.deb", "platform": "linux", "arch": "amd64", "format": "deb"},
            {"name": "CyberVault-1.0.0-linux-x86_64.tar.gz", "platform": "linux", "arch": "x86_64", "format": "tar-installer"},
            {"name": "CyberVault-1.0.0-linux-arm64.tar.gz", "platform": "linux", "arch": "arm64", "format": "tar-installer"},
            {"name": "CyberVault-1.0.0-linux-x86_64-store.tar.gz", "platform": "linux", "arch": "x86_64", "format": "tar-installer"},
            {"name": "CyberVault-1.0.0-linux-arm64-store.tar.gz", "platform": "linux", "arch": "arm64", "format": "tar-installer"},
            {"name": "CyberVault-1.0.0-windows-x64.zip", "platform": "windows", "arch": "x64", "format": "zip"},
            {"name": "CyberVault-1.0.0-windows-arm64.zip", "platform": "windows", "arch": "arm64", "format": "zip"}],
    primary_asset="CyberVault-1.0.0-linux-x86_64.tar.gz", install_method="sudo apt install ./cybervault_1.0.0_amd64.deb, or unpack the portable archive and run ./launch-cybervault.sh",
    license="Free", summary="Free encrypted backup and restore suite for Linux and Windows.",
    store={"suite": True, "kind": "archive"})
C["cybershield"] = dict(type="software", platforms=["linux", "windows"], version="1.4.1",
    homepage="https://www.veteranprepper.org/p/cybershield-10-free-security-for.html", github={"repo": "venuspcs/cybershield"},
    assets=[{"name": "CyberShield-1.4.1-x86_64.flatpak", "platform": "linux", "arch": "x86_64", "format": "flatpak-bundle"},
            {"name": "CyberShield-1.4.1-aarch64.flatpak", "platform": "linux", "arch": "aarch64", "format": "flatpak-bundle"},
            {"name": "CyberShield-1.4.1-windows-x64-setup.exe", "platform": "windows", "arch": "x64", "format": "exe"},
            {"name": "CyberShield-1.4.1-windows-arm64-setup.exe", "platform": "windows", "arch": "arm64", "format": "exe"}],
    primary_asset="CyberShield-1.4.1-x86_64.flatpak", install_method="flatpak install --user ./CyberShield-1.4.1-x86_64.flatpak (Linux); run the setup exe (Windows)",
    license="Free", summary="Free security app: malware scans, firewall, break-in alerts and rootkit check.",
    store={"suite": True, "kind": "flatpak", "flatpak_id": "io.github.venuspcs.CyberShield"})
C["cybernas"] = dict(type="software", platforms=["linux"], version="1.0.0",
    homepage="https://www.veteranprepper.org/p/cybernas-free-home-server-and-nas-for.html", github={"repo": "venuspcs/cybernas"},
    assets=[{"name": "CyberNAS-1.0.0-linux-x86_64.tar.gz", "platform": "linux", "arch": "x86_64", "format": "tar-installer"},
            {"name": "CyberNAS-1.0.0-linux-arm64.tar.gz", "platform": "linux", "arch": "arm64", "format": "tar-installer"},
            {"name": "CyberNAS-1.0.0-raspberry-pi-5.tar.gz", "platform": "linux", "arch": "pi5", "format": "tar-installer"}],
    primary_asset="CyberNAS-1.0.0-linux-x86_64.tar.gz", install_method="Unpack the archive and run its installer for your user account",
    license="Free", summary="Free home NAS manager for Linux.", store={"suite": True, "kind": "archive"})
C["rootvault"] = dict(type="software", platforms=["linux", "windows"], version="2.2.1",
    homepage="https://www.veteranprepper.org/p/social-media-signature.html#rootvault", github={"repo": "venuspcs/rootvault"},
    assets=[{"name": "RootVault-2.2.1-linux-x86_64.tar.gz", "platform": "linux", "arch": "x86_64", "format": "tar-installer"},
            {"name": "RootVault-2.2.1-linux-aarch64.tar.gz", "platform": "linux", "arch": "aarch64", "format": "tar-installer"},
            {"name": "RootVault-2.2.1-cyberdeck-linux-x86_64.tar.gz", "platform": "linux", "arch": "x86_64", "format": "tar-installer"},
            {"name": "RootVault-2.2.1-cyberdeck-linux-aarch64.tar.gz", "platform": "linux", "arch": "aarch64", "format": "tar-installer"},
            {"name": "RootVault-2.2.1-win-x64.msi", "platform": "windows", "arch": "x64", "format": "msi"}],
    primary_asset="RootVault-2.2.1-linux-x86_64.tar.gz", install_method="Unpack the archive and run the installer (Linux); run the MSI (Windows)",
    license="7-day free trial, $14.99 lifetime license", summary="Offline family tree vault, Ancestry duplicator and AI genealogy researcher.",
    store={"suite": True, "kind": "archive"})
C["cyberdeck-os"] = dict(type="os", platforms=["linux", "windows", "android"], version="2.0.0",
    homepage="https://www.veteranprepper.org/p/cyberdeck-os.html", github={"repo": "venuspcs/cyberdeck-os", "tag": "v2.0.0"},
    assets=[{"name": "Cyberdeck-OS-2.0-wsl-amd64.wsl", "platform": "windows", "arch": "amd64", "format": "wsl"},
            {"name": "Cyberdeck-OS-2.0-WSL2-Setup.exe", "platform": "windows", "arch": "x64", "format": "exe"}],
    primary_asset="Cyberdeck-OS-2.0-WSL2-Setup.exe", install_method="Download the ISO from the Cyberdeck OS page, or install the WSL2 edition on Windows",
    license="Free (GPLv3)", summary="Free, security-first Linux desktop built on Debian.", store={"suite": True, "kind": "link"})
C["neighborhood-android"] = dict(id="the-neighborhood", name="The Neighborhood for Android", type="mobile", platforms=["android"], version="0.8.6.2",
    homepage="https://theneighborhood.site", github={"repo": "venuspcs/the-neighborhood-android"},
    assets=[{"name": "TheNeighborhood.apk", "platform": "android", "arch": "any", "format": "apk"}],
    primary_asset="TheNeighborhood.apk", install_method="Download TheNeighborhood.apk and open it to install",
    license="Free", summary="The Neighborhood for Android: free, local, ad-free chat.", store={"suite": True, "kind": "apk", "apk_package": "site.theneighborhood.app"})
C["neighborhood-web"] = dict(id="the-neighborhood-web", name="The Neighborhood web app", type="web" and "mobile", platforms=["web", "android"], version="0.9.3",
    homepage="https://theneighborhood.site", download_url="https://theneighborhood.site", install_method="Open https://theneighborhood.site in a browser, or install it as an app from the browser menu",
    update_check={"method": "http-json", "url": "https://theneighborhood.site/api/health", "key": "version", "latest_version": "0.9.3"},
    license="Free", summary="The Neighborhood web app.", store={"suite": False, "kind": "link"})
C["humanity-ascends"] = dict(type="software", platforms=["linux", "windows"], version="0.2.5",
    homepage="https://www.veteranprepper.org/p/games.html", github={"repo": "venuspcs/humanity-ascends-beta", "tag": "v0.2.5-beta", "allow_prerelease": True, "strip_suffix": "-beta"},
    assets=[{"name": "HumanityAscends-v0.2.5-beta-linux-x86_64.tar.gz", "platform": "linux", "arch": "x86_64", "format": "tar"},
            {"name": "HumanityAscends-v0.2.5-beta-windows-x86_64.zip", "platform": "windows", "arch": "x86_64", "format": "zip"}],
    primary_asset="HumanityAscends-v0.2.5-beta-linux-x86_64.tar.gz", install_method="Unpack the archive and run the game",
    license="Free public beta", summary="Humanity Ascends public beta, an indie strategy game.", store={"suite": False, "kind": "link"})
C["sms"] = dict(id="social-media-signature", name="Social Media Signature", type="extension", platforms=["browser"], version="1.4.4",
    homepage="https://www.veteranprepper.org/p/social-media-signature.html", github={"repo": "venuspcs/social-media-signature"},
    assets=[{"name": "social-signature-chromium-1.4.4.zip", "platform": "browser", "arch": "chromium", "format": "zip"},
            {"name": "social-signature-firefox-1.4.4.zip", "platform": "browser", "arch": "firefox", "format": "zip"}],
    primary_asset="social-signature-chromium-1.4.4.zip", install_method="Unpack the zip and load it from the browser's extensions page (Developer mode, Load unpacked)",
    update_check={"method": "github-release", "installed_version_from": "manifest.json version in the unpacked extension folder"},
    license="Free", summary="Browser extension that adds your signature when you click Post or Reply.", store={"suite": True, "kind": "extension"})
C["x-analytics-returns"] = dict(name="X Analytics Returns (XAR)", type="extension", platforms=["browser"], version="0.6.3",
    homepage="https://www.veteranprepper.org/p/social-media-signature.html#x-analytics-returns", github={"repo": "venuspcs/x-analytics-returns"},
    assets=[{"name": "X-Analytics-Returns-0.6.3-Chromium.zip", "platform": "browser", "arch": "chromium", "format": "zip"},
            {"name": "X-Analytics-Returns-0.6.3-Firefox.zip", "platform": "browser", "arch": "firefox", "format": "zip"}],
    primary_asset="X-Analytics-Returns-0.6.3-Chromium.zip", install_method="Unpack the zip and load it from the browser's extensions page, or install from the Chrome Web Store or Firefox Add-ons",
    update_check={"method": "github-release", "installed_version_from": "manifest.json version in the unpacked extension folder"},
    license="Free", summary="Browser extension that brings creator-grade analytics back inside X.", store={"suite": True, "kind": "extension"},
    store_links={"chrome": "https://chromewebstore.google.com/detail/x-analytics-returns/fdocclnhboiecokpigdjggdppbdhkdon", "firefox": "https://addons.mozilla.org/en-US/firefox/addon/x-analytics-returns/"})

for i, c in C.items():
    d = load(i); d["catalog"] = c; save(i, d)

# updates to existing manifests
d = load("cybervault")
d["source"] = "/workspace/cybervault-cloud/src"
d["version"] = {"file": "/workspace/cybervault-cloud/src/VERSION", "kind": "text"}
d["secret_scan"] = {"roots": ["/workspace/cybervault-cloud/src", "/workspace/cybervault"]}
d["key_guard"] = {"roots": ["/workspace/cybervault-cloud/src", "/workspace/cybervault"], "exclude": ["*/release-artifacts/*"]}
d["audit"] = {"dependency_hooks": [{"ecosystem": "go", "cwd": "/workspace/cybervault-cloud/src"}]}
d["live"] = {"type": "github", "repo": "venuspcs/cybervault"}
d["publish"] = [{"kind": "github-release", "repo": "venuspcs/cybervault", "tag": "v{version}"}]
d["release_state"] = "1.0.0 published on GitHub"
d["test"] = {"suites": [{"name": "go test ./...", "command": ["go", "test", "./..."], "cwd": "/workspace/cybervault-cloud/src", "timeout": 900}]}
save("cybervault", d)

d = load("rootvault")
ss = d.get("stale_scan", {})
roots = ss.get("roots", [])
if "/workspace/rootvault/tools" not in roots:
    roots.append("/workspace/rootvault/tools")
ss["roots"] = roots
pats = ss.get("patterns", [])
for p in [r'RootVault-(\d+\.\d+\.\d+)', r'Version (\d+\.\d+\.\d+)', r'(?:pkg\.version|authHealth\.version)\W+[\'"](\d+\.\d+\.\d+)']:
    if p not in pats: pats.append(p)
ss["patterns"] = pats
d["stale_scan"] = ss
d["release_state"] = "2.2.1 published on GitHub"
save("rootvault", d)

d = load("cybershield")
for r in d.get("edition_rules", []):
    if "Microsoft Store" in r.get("name", ""):
        r["artifact"] = r["artifact"].replace("/workspace/ms-store/", "/workspace/gdrive/projects/ms-store/") if False else r["artifact"]
        r["scan_binary"] = True
        r["about_page_thank_you"] = True
save("cybershield", d)

d = load("neighborhood-web")
d["release_state"] = "0.9.3 live (local 0.8.8 tree is older)"
save("neighborhood-web", d)
d = load("sms"); d["release_state"] = "1.4.4 public (local 1.3.1 tree is older)"; save("sms", d)
d = load("x-analytics-returns")
d["release_state"] = "0.6.3 public"
d["live"] = {"type": "github", "repo": "venuspcs/x-analytics-returns"}
save("x-analytics-returns", d)
d = load("aime"); d["release_state"] = "3.5.0 published (local 3.3.0 tree is older)"; save("aime", d)
print("updated")
