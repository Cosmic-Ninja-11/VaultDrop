import pathlib
import re

root = pathlib.Path(__file__).resolve().parent.parent
html = (root / "index.html").read_text(encoding="utf-8")

# 1. Verify HTML referenced local assets exist
for asset in ["css/styles.css", "js/app.js"]:
    assert asset in html, f"Missing reference to {asset} in index.html"
    assert (root / asset).exists(), f"Missing file {asset}"

# 1a. Verify the security document is reachable from the site footer
security_doc = root / "security.html"
assert security_doc.exists(), "Missing security.html"
for doc in ["security.html", "license.html", "system.html"]:
    assert f'href="./{doc}"' in html, f"{doc} is not linked from index.html"
security_html = security_doc.read_text(encoding="utf-8")
for phrase in ["not a peer-to-peer", "IndexedDB", "Firestore", "AES-256-GCM"]:
    assert phrase in security_html, f"Missing security disclosure: {phrase}"
license_html = (root / "license.html").read_text(encoding="utf-8")
assert "MIT License" in license_html and "Anushka Bavge" in license_html
license_text = (root / "LICENSE").read_text(encoding="utf-8")
assert "MIT License" in license_text and "Copyright (c) 2026 Anushka Bavge" in license_text
assert "Permission is hereby granted" in license_text
system_html = (root / "system.html").read_text(encoding="utf-8")
for phrase in [
    "IndexedDB",
    "Firestore",
    "PBKDF2-HMAC-SHA256",
    "310,000 iterations",
    "16-byte salt",
    "12-byte initialization vector",
    "AES-256-GCM",
    "authentication tag",
]:
    assert phrase in system_html, f"Missing system documentation detail: {phrase}"
readme = (root / "README.md").read_text(encoding="utf-8")
for phrase in ["310,000 iterations", "16-byte salt", "12-byte IV", "authentication tag"]:
    assert phrase in readme, f"Missing README encryption detail: {phrase}"

# 2. Verify all static ES module local imports resolve to existing files
#    (skip optional gitignored ./firebase-env.js dynamic import)
for js in (root / "js").glob("*.js"):
    txt = js.read_text(encoding="utf-8")
    for m in re.finditer(r"""from\s+['"](\./[^'"]+)['"]""", txt):
        import_path = m.group(1).split("?", 1)[0]
        target = (js.parent / import_path).resolve()
        assert target.exists(), f"Missing import {target} in {js}"

# 3. Verify every $('id') lookup in app.js & ui-components.js exists in index.html
html_ids = set(re.findall(r"""id=["']([^"']+)["']""", html))
for js_name in ["app.js", "ui-components.js"]:
    txt = (root / "js" / js_name).read_text(encoding="utf-8")
    for m in re.finditer(r"""\$\(\s*['"]([A-Za-z0-9_-]+)['"]\s*\)""", txt):
        dom_id = m.group(1)
        assert dom_id in html_ids, f"ID '{dom_id}' referenced in {js_name} not found in index.html"
    for m in re.finditer(r"""getElementById\(\s*['"]([A-Za-z0-9_-]+)['"]\s*\)""", txt):
        dom_id = m.group(1)
        assert dom_id in html_ids, f"ID '{dom_id}' referenced in {js_name} not found in index.html"

# 4. Verify all required media and document extensions are present in crypto-ahnu.js and index.html
crypto_js = (root / "js" / "crypto-ahnu.js").read_text(encoding="utf-8")
for ext in [".jpg", ".jpeg", ".png", ".heic", ".mp4", ".mov", ".mkv", ".mp3", ".pdf", ".docx", ".pptx"]:
    assert ext in crypto_js, f"Missing {ext} in crypto-ahnu.js"
    assert ext in html, f"Missing {ext} in index.html"

# 5. Verify .gitignore keeps .env, js/firebase-env.js, and firestore.rules untracked
gitignore = (root / ".gitignore").read_text(encoding="utf-8")
for entry in [".env", "js/firebase-env.js", "firestore.rules"]:
    assert entry in gitignore, f"Missing {entry} in .gitignore"

# 6. Verify firebase-config.js has no hardcoded real credentials
fb_cfg = (root / "js" / "firebase-config.js").read_text(encoding="utf-8")
assert "YOUR_FIREBASE_API_KEY" in fb_cfg and "AIza" not in fb_cfg

# 7. Verify generated firestore.rules (if present locally) enforces 24h max expiry
rules_path = root / "firestore.rules"
if rules_path.exists():
    rules = rules_path.read_text(encoding="utf-8")
    assert "duration.value(24, 'h')" in rules
    assert "ttlMinutes <= 1440" in rules

print("All static integrity checks passed!")
