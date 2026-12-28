#!/usr/bin/env python3
"""Builds the community's apps from their recipes, apps/<name>/app.toml, and keeps the index that Homebrew reads.

  python tools/feed.py new <name> <https address of the app's git repository>     a recipe to fill in
  python tools/feed.py update <name>              the recipe's commit becomes the newest one of the app's repository
  python tools/feed.py check                      are the recipes sound?
  python tools/feed.py build <name>               dist/<name>/<package>.zip
  python tools/feed.py conflicts [name ...]       do those in dist get in the way of each other, or of any app that is out?

For the workflows:
  python tools/feed.py changed [--base REF]       the recipes to build, for GitHub
  python tools/feed.py publish <folder>           the new index and packages, from dist

The rules about packages are those of the core repository, whose tools this uses: from the folder in SENSUS_CORE, or else .core or
../sensus-core. Needs Python 3.11 or later and Git; what an app needs to build is in its recipe."""
import argparse
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tomllib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = next((p for p in (os.environ.get("SENSUS_CORE"), os.path.join(ROOT, ".core"), os.path.join(os.path.dirname(ROOT), "sensus-core")) if p and os.path.isdir(p)), None)
if not CORE: sys.exit("the core repository is needed: clone it to .core, beside this folder, or name it in SENSUS_CORE")
sys.path.insert(0, os.path.join(os.path.abspath(CORE), "tools"))
import core  # noqa: E402
import packages  # noqa: E402

TOOLS = ["ziglang==0.17.1", "pillow==13.0.0", "certifi==2026.2.25"]      # what a build gets if its recipe does not say otherwise
FIELDS = {"id": str, "name": str, "summary": str, "author": str, "maintainers": list, "license": str, "ihu": list, "tried": str, "source": dict, "build": dict}
RECIPE = '''# See CONTRIBUTING.md. The version is not here: it is the one in the app's own app.conf.
id = "0x00000000"                # the PackageID in the app's app.conf, 0x50 to 0xFF, which no other app has
name = "%s"                      # the ApplicationName there
summary = ""                     # one line, for the list in the car
author = ""
maintainers = [""]               # GitHub names: who is asked when it breaks
license = ""                     # an SPDX name, such as GPL-2.0-only
ihu = ["3.2"]                    # what it is made for: 3.0, 3.1, 3.2
tried = ""                       # truthfully: in which car, on which IHU version, or "not in a car yet"

[source]
git = "%s"
commit = "%s"

[build]
run = "python build.py package"
package = "build/pkg"            # the folder that this makes
# python = ["ziglang==0.17.1"]   # what it needs; left out: %s
'''


def recipes():
    folder = os.path.join(ROOT, "apps")
    return sorted(n for n in os.listdir(folder) if os.path.isdir(os.path.join(folder, n)))


def recipe(name):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{1,30}", name): sys.exit("%s: a folder has a name of a-z, 0-9 and -" % name)
    path = os.path.join(ROOT, "apps", name, "app.toml")
    if not os.path.isfile(path): sys.exit("there is no apps/%s/app.toml" % name)
    try:
        with open(path, "rb") as f: return tomllib.load(f)
    except tomllib.TOMLDecodeError as e:
        sys.exit("apps/%s/app.toml: %s" % (name, e))


def problems(r):
    """what is wrong with a recipe by itself"""
    out = ["%s is missing, or of the wrong kind" % k for k, t in FIELDS.items() if not isinstance(r.get(k), t) or not r[k]]
    out += ["there is nothing called %s in a recipe" % k for k in r if k not in FIELDS]
    if out: return out
    if not re.fullmatch(r"0x[0-9A-Fa-f]{1,8}", r["id"]) or not 0x50 <= int(r["id"], 0) <= 0xFF: out.append("id has to be from 0x50 to 0xFF")
    if len(r["summary"].encode()) > 199 or "\n" in r["summary"]: out.append("summary has to be one line of at most 199 bytes")
    if not set(r["ihu"]) <= set(packages.repo_tool.IHU_VERSIONS): out.append("ihu can have " + ", ".join(packages.repo_tool.IHU_VERSIONS))
    if not all(isinstance(m, str) and re.fullmatch(r"[A-Za-z0-9-]+", m) for m in r["maintainers"]): out.append("maintainers are GitHub names, without @")
    s, b = r["source"], r["build"]
    if not re.fullmatch(r"https://[A-Za-z0-9.-]+/[A-Za-z0-9._/-]+", str(s.get("git", ""))): out.append("source.git has to be an https:// address")
    if not re.fullmatch(r"[0-9a-f]{40}", str(s.get("commit", ""))): out.append("source.commit has to be a whole commit, 40 hex digits: a branch or a tag can change")
    if not isinstance(b.get("run"), str) or not b.get("run"): out.append("build.run is missing")
    for k in ("package", "folder"):
        v = b.get(k, "." if k == "folder" else "")
        if not isinstance(v, str) or not v or v.startswith("/") or ".." in v.split("/"): out.append("build.%s has to be a folder in the app's repository" % k)
    if not all(isinstance(p, str) and re.fullmatch(r"[A-Za-z0-9._-]+==[A-Za-z0-9.]+", p) for p in b.get("python", [])): out.append("build.python has to name versions, as in pillow==13.0.0")
    out += ["there is no source.%s" % k for k in s if k not in ("git", "commit", "submodules")] + ["there is no build.%s" % k for k in b if k not in ("run", "package", "python", "folder")]
    return out


def check():
    bad, ids, names = 0, {}, {}
    for n, a in core.config()["app"].items():
        conf = core.app_conf(a)
        ids[int(conf["PackageID"], 0)] = names[conf["ApplicationName"].lower()] = "the core's " + n
    for f in (n for n in os.listdir(os.path.join(ROOT, "apps")) if n not in recipes()):
        bad += 1; packages.github("error", "apps/%s: only folders with a recipe go there" % f)
    for n in recipes():
        r = recipe(n)
        wrong = problems(r)
        if not wrong:
            for seen, key, what in ((ids, int(r["id"], 0), "id"), (names, r["name"].lower(), "name")):
                if key in seen: wrong.append("%s has the same %s" % (seen[key], what))
                seen[key] = n
        extra = [f for f in os.listdir(os.path.join(ROOT, "apps", n)) if f != "app.toml" and not f.endswith((".patch", ".md"))]
        if extra: wrong.append("%s: next to app.toml there can be .patch and .md files only. The app's code stays in its own repository" % ", ".join(extra))
        for w in wrong: bad += 1; packages.github("error", "apps/%s: %s" % (n, w))
    print("%d recipe(s): %s" % (len(recipes()), "%d problem(s)" % bad if bad else "all good"))
    return bool(bad)


def changed(base):
    """the recipes to build. After a change to the tools or the workflows, or when it is not known what changed: all"""
    try:
        files = subprocess.run(["git", "-C", ROOT, "diff", "--name-only", "--no-renames", base, "HEAD"], check=True, stdout=subprocess.PIPE, text=True).stdout.splitlines() if base and base.strip("0") else None
    except subprocess.CalledProcessError:
        files = None
    if files is None or any(f.startswith(("tools/", ".github/")) for f in files): return recipes()
    return [n for n in recipes() if any(f.startswith("apps/%s/" % n) and not f.endswith(".md") for f in files)]


# ---- building ----

def git(*a, cwd=None): subprocess.check_call(["git", *a], cwd=cwd, stdout=subprocess.DEVNULL, env=dict(os.environ, GIT_TERMINAL_PROMPT="0"))


def build(name):
    r = recipe(name)
    if problems(r): sys.exit("apps/%s: %s" % (name, "; ".join(problems(r))))
    src, out = os.path.join(ROOT, "build", name), os.path.join(ROOT, "dist", name)
    for d in (src, out): shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    git("init", "-q", src)
    git("fetch", "-q", "--depth", "1", r["source"]["git"], r["source"]["commit"], cwd=src)
    git("-c", "advice.detachedHead=false", "checkout", "-q", "FETCH_HEAD", cwd=src)
    if r["source"].get("submodules"): git("submodule", "update", "-q", "--init", "--recursive", "--depth", "1", cwd=src)
    for p in sorted(f for f in os.listdir(os.path.join(ROOT, "apps", name)) if f.endswith(".patch")): git("apply", os.path.join(ROOT, "apps", name, p), cwd=src)
    # in an environment of its own, so that apps can need different versions; and with nothing in it that belongs to the workflow
    env_dir = os.path.join(ROOT, "build", name + ".venv")
    subprocess.check_call([sys.executable, "-m", "venv", "--clear", env_dir])
    python = os.path.join(env_dir, "bin", "python")
    subprocess.check_call([python, "-m", "pip", "install", "-q", "--disable-pip-version-check", *r["build"].get("python", TOOLS)])
    env = {k: v for k, v in os.environ.items() if not k.startswith(("GITHUB_", "ACTIONS_", "RUNNER_", "GH_"))}
    env["PATH"] = os.path.dirname(python) + os.pathsep + env["PATH"]
    where = os.path.join(src, r["build"].get("folder", "."))
    for command in r["build"]["run"].split("&&"):
        print("+ " + command.strip(), flush=True)
        subprocess.check_call(shlex.split(command), cwd=where, env=env)
    pkg = os.path.join(where, r["build"]["package"])
    if not os.path.isdir(pkg) or not os.path.realpath(pkg).startswith(os.path.realpath(src) + os.sep): sys.exit("%s: the build made no %s" % (name, r["build"]["package"]))
    data, manifest = packages.zip_package(pkg)
    version = read_version(where)
    fname = packages.file_name(int(manifest["PackageID"], 0), version)
    with open(os.path.join(out, fname), "wb") as f: f.write(data)
    look(name)
    print("%s %s (number %s), %d kB: dist/%s/%s" % (name, version, manifest["ApplicationVersion"], len(data) >> 10, name, fname))


def read_version(folder):
    path = os.path.join(folder, "app.conf")
    if os.path.isfile(path):
        with open(path, encoding="utf-8") as f: v = core.conf_of(f.read()).get("VersionName", "")
        if re.fullmatch(r"[0-9A-Za-z][0-9A-Za-z.-]{0,22}", v): return v
    sys.exit("the app has no app.conf with a VersionName")


def look(name):
    """the one package that dist has for a recipe -> (path, version, number). Builds run other people's code, so what comes out of
    one is not trusted: it has to be the app that the recipe names, or it could replace another one"""
    r, folder = recipe(name), os.path.join(ROOT, "dist", name)
    files = os.listdir(folder) if os.path.isdir(folder) else []
    m = re.fullmatch(r"0x([0-9A-F]{8})-([0-9A-Za-z][0-9A-Za-z.-]{0,22})\.zip", files[0]) if len(files) == 1 else None
    if not m: sys.exit("dist/%s does not hold one package: %s" % (name, files))
    path = os.path.join(folder, files[0])
    with open(path, "rb") as f: manifest = packages.repo_tool.check_package(f.read())
    if {int(m.group(1), 16), int(manifest["PackageID"], 0)} != {int(r["id"], 0)}: sys.exit("%s: the package has the ID %s, the recipe %s" % (name, manifest["PackageID"], r["id"]))
    if manifest["ApplicationName"] != r["name"]: sys.exit("%s: the package calls itself %s, the recipe %s" % (name, manifest["ApplicationName"], r["name"]))
    return path, m.group(2), int(manifest["ApplicationVersion"])


# ---- what is out ----

def repo():
    r = os.environ.get("GITHUB_REPOSITORY", "")
    if r and not re.fullmatch(r"[A-Za-z0-9._-]+/[A-Za-z0-9._-]+", r): sys.exit("GITHUB_REPOSITORY is not owner/name")
    return r


def feed():
    """the index that is out now, or None"""
    return packages.fetch("https://raw.githubusercontent.com/%s/feed/%s" % (repo(), packages.INDEX)) if repo() else None


def listed(raw): return {int(a["id"], 0): a for a in json.loads(raw)["apps"]} if raw else {}


def built(): return [n for n in recipes() if os.path.isdir(os.path.join(ROOT, "dist", n))]


def conflicts(names, base=None):
    names, raw, bad = names or built(), feed(), 0
    here = [packages.app_of("", n, look(n)[0]) for n in names]
    ids = {a.id for a in here}
    there = packages.apps_of_index("the community", raw, "", skip=ids) if raw else []
    owner = os.environ.get("CORE_REPO") or (repo().split("/")[0] + "/sensus-core" if repo() else "")
    url = "https://github.com/%s/releases/latest/download/apps.json" % owner
    raw_core = packages.fetch(url) if owner else None
    if raw_core: there += packages.apps_of_index("the core", raw_core, url)
    else: print("the core has no releases to compare with")
    out = listed(raw)
    for n in names:
        _, version, code = look(n)
        old = out.get(int(recipe(n)["id"], 0))
        if old and code < int(old["versionCode"]): bad += 1; packages.github("error", "%s: number %d is below that of %s, which is out (%s). No car would be offered it" % (n, code, old["version"], old["versionCode"]))
        elif old and code == int(old["versionCode"]): packages.github("notice", "%s %s is out already, so nothing will be released. For an update raise Version in the app's app.conf" % (n, version))
    return bool(packages.conflicts(here, there) + bad)


def publish(folder):
    """folder/feed: the new index. folder/<tag>: the package of each release to make. Apps without a recipe leave the index; cars that
    have them keep them"""
    if not repo(): sys.exit("GITHUB_REPOSITORY has to be set: owner/name")
    shutil.rmtree(folder, ignore_errors=True)
    index, raw, tags = os.path.join(folder, "feed"), feed(), []
    os.makedirs(index)
    if raw:
        with open(os.path.join(index, packages.INDEX), "wb") as f: f.write(raw)
    else: packages.init(index, "Sensus community")
    out = listed(raw)
    for n in built():
        r, (path, version, code) = recipe(n), look(n)
        old = out.get(int(r["id"], 0))
        if old and code <= int(old["versionCode"]):
            print("%s %s: %s is out, nothing to do" % (n, version, old["version"])); continue
        tag = "%s-%s" % (n, version)
        os.makedirs(os.path.join(folder, tag))
        shutil.copy(path, os.path.join(folder, tag))
        packages.add(index, path, "https://github.com/%s/releases/download/%s/%s" % (repo(), tag, os.path.basename(path)), version, r["summary"], r["author"], ",".join(r["ihu"]), "Sensus community")
        with open(os.path.join(folder, tag + ".md"), "w", encoding="utf-8", newline="\n") as f:
            f.write("**%s %s** by %s, built from %s at `%s`. Licence: %s.\n\nTried: %s\n\nA community app: nobody has reviewed its code, and apps have full access to the head unit.\n" % (
                r["name"], version, r["author"], r["source"]["git"], r["source"]["commit"], r["license"], r["tried"]))
        tags.append(tag)
    keep = {int(recipe(n)["id"], 0) for n in recipes()}
    for i in sorted(set(out) - keep): subprocess.check_call([sys.executable, packages.REPO_TOOL, "remove", index, "0x%08X" % i], stdout=subprocess.DEVNULL)
    packages.check_index(index)
    print("to release: " + (", ".join(tags) or "nothing"))
    return tags


# ---- for people ----

def newest(url):
    text = subprocess.run(["git", "ls-remote", url, "HEAD"], check=True, stdout=subprocess.PIPE, text=True, env=dict(os.environ, GIT_TERMINAL_PROMPT="0")).stdout
    if not text: sys.exit("%s has no commits" % url)
    return text.split()[0]


def new(name, url):
    path = os.path.join(ROOT, "apps", name, "app.toml")
    if os.path.exists(path): sys.exit("apps/%s is there already" % name)
    text = RECIPE % (name, url, newest(url), ", ".join(TOOLS))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f: f.write(text)
    print("fill in apps/%s/app.toml, then: python tools/feed.py check && python tools/feed.py build %s" % (name, name))


def update(name):
    r, path = recipe(name), os.path.join(ROOT, "apps", name, "app.toml")
    old, now = r["source"]["commit"], newest(r["source"]["git"])
    with open(path, encoding="utf-8", newline="") as f: text = f.read()
    with open(path, "w", encoding="utf-8", newline="") as f: f.write(text.replace(old, now))
    print("%s: %s" % (name, "is at the newest commit" if old == now else "%s -> %s" % (old[:12], now[:12])))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    q = sub.add_parser("new"); q.add_argument("name"); q.add_argument("address")
    for c in ("update", "build"): sub.add_parser(c).add_argument("name")
    sub.add_parser("check"); sub.add_parser("conflicts").add_argument("names", nargs="*")
    sub.add_parser("changed").add_argument("--base")
    sub.add_parser("publish").add_argument("folder")
    o = p.parse_args()
    if o.cmd == "new": return new(o.name, o.address)
    if o.cmd == "update": return update(o.name)
    if o.cmd == "check": return check()
    if o.cmd == "build": return build(o.name)
    if o.cmd == "conflicts": return conflicts(o.names)
    if o.cmd == "publish": publish(os.path.abspath(o.folder)); return 0
    names = changed(o.base)
    core.output(apps=names, any="true" if names else "false")


if __name__ == "__main__":
    sys.exit(main())
