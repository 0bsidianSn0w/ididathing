#!/usr/bin/env python3
"""Puts packages into the KPM repository.

    ./publish.py PACKAGE.kpkg...    add or update apps, and rebuild the list and web page
    ./publish.py --push             put the result online

The website is the gh-pages branch, kept in site/. Everything in it is made from the packages, so
it only ever has one commit: otherwise every old version would stay in the repository for good.
"""
import html
import json
import re
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

ID = "ididathing"
DESCRIPTION = "Apps for jailbroken Kindles."
ADDRESS = f"https://0bsidiansn0w.github.io/{ID}/manifest.v2.json"
CODE = {
    "jellied-eel": "https://github.com/0bsidianSn0w/Jellied-eel",
    "liberations": "https://github.com/0bsidianSn0w/liberations",
    "kelpie": "https://github.com/0bsidianSn0w/Kelpie",
}
KEEP = 2  # versions of each app
HERE = Path(__file__).resolve().parent
SITE = HERE / "site"


def git(*args, at=SITE, check=True):
    return subprocess.run(["git", *args], cwd=at, check=check, capture_output=True, text=True).stdout.strip()


def open_site():
    if SITE.exists():
        return
    git("fetch", "github", at=HERE)
    if git("ls-remote", "--heads", "github", "gh-pages", at=HERE):
        git("worktree", "add", "-B", "gh-pages", str(SITE), "github/gh-pages", at=HERE)
    else:
        git("worktree", "add", "--orphan", "-b", "gh-pages", str(SITE), at=HERE)


def details(package):
    """What a package says about itself."""
    with tarfile.open(package) as tar:
        about = json.load(tar.extractfile("manifest.json"))
    if not re.fullmatch(r"[a-z0-9_-]+", about["id"]):
        sys.exit(f"{package}: KPM needs lower-case names, not {about['id']}")
    if len(about["version"]) != 3 or not all(isinstance(n, int) for n in about["version"]):
        sys.exit(f"{package}: the version has to be three numbers")
    return about


def add(package):
    about = details(package)
    name = f"{about['id']}_{'.'.join(map(str, about['version']))}.kpkg"
    to = SITE / "packages" / name
    if to.exists() and to.read_bytes() != Path(package).read_bytes():
        sys.exit(f"{name} is already there and is different. KPM only upgrades to a higher version.")
    to.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(package, to)


def build():
    """Writes the list and the page, and drops old versions."""
    found = {}
    for file in (SITE / "packages").glob("*.kpkg"):
        about = details(file)
        found.setdefault(about["id"], []).append((about["version"], file, about))
    packages = {}
    for app, versions in sorted(found.items()):
        versions.sort(key=lambda v: v[0], reverse=True)
        for _, file, _ in versions[KEEP:]:
            file.unlink()
        newest = versions[0][2]
        packages[app] = {k: newest[k] for k in ("name", "author", "description")} | {
            "artifacts": [
                {
                    "url": f"packages/{file.name}",
                    "version": version,
                    "dependencies": about["dependencies"],
                    "supported_platforms": about["supported_platforms"],
                }
                for version, file, about in versions[:KEEP]
            ]
        }
    manifest = {"manifest_version": 2, "id": ID, "name": ID, "description": DESCRIPTION, "packages": packages}
    (SITE / "manifest.v2.json").write_text(json.dumps(manifest, indent=2) + "\n")
    (SITE / ".nojekyll").touch()
    apps = "".join(app_section(app, about) for app, about in packages.items())
    page = (HERE / "page.html").read_text()
    for name, value in {"@ID@": ID, "@DESCRIPTION@": DESCRIPTION, "@ADDRESS@": ADDRESS, "@APPS@": apps}.items():
        page = page.replace(name, value)
    (SITE / "index.html").write_text(page)
    for app, about in packages.items():
        print(app, *(".".join(map(str, a["version"])) for a in about["artifacts"]))


def app_section(app, about):
    version = ".".join(map(str, about["artifacts"][0]["version"]))
    code = f' · <a href="{CODE[app]}">Code</a>' if app in CODE else ""
    return f"""<section>
<h2>{html.escape(about["name"])}</h2>
<p>{html.escape(about["description"])}</p>
<pre>/var/local/kmc/bin/kpm install {app}</pre>
<p class="small">Version {version}{code}</p>
</section>
"""


def push():
    git("add", "-A")
    # Whatever is online now is what this was made from, or the push is refused.
    online = git("rev-parse", "--verify", "-q", "github/gh-pages", check=False)
    tree = git("write-tree")
    message = "The repository as it is now\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
    git("reset", "--soft", git("commit-tree", "-S", tree, "-m", message))
    git("push", f"--force-with-lease=gh-pages:{online}", "github", "gh-pages")
    print(f"Online in a minute or so: {ADDRESS}")


if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
    sys.exit(__doc__)
open_site()
if sys.argv[1:] == ["--push"]:
    push()
else:
    for package in sys.argv[1:]:
        add(package)
    build()
