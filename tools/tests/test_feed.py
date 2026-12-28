"""The rules for recipes and the publishing in tools/feed.py, without a network and without building.  python -m unittest discover -s tools/tests"""
import contextlib
import hashlib
import io
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import feed  # noqa: E402
import packages  # noqa: E402

GOOD = {"id": "0x50", "name": "One", "summary": "s", "author": "a", "maintainers": ["a-b"], "license": "MIT", "ihu": ["3.2"], "tried": "no",
        "source": {"git": "https://example.org/a/b.git", "commit": "a" * 40}, "build": {"run": "python build.py", "package": "build/pkg"}}


def quiet(f, *a):
    with contextlib.redirect_stdout(io.StringIO()): return f(*a)


class Recipes(unittest.TestCase):
    def wrong(self, part=None, **new):
        r = {**GOOD, part: {**GOOD[part], **new}} if part else {**GOOD, **new}
        return feed.problems(r)

    def test_rules(self):
        self.assertEqual(self.wrong(), [])
        for new in ({"id": "0x4F"}, {"id": "0x100"}, {"id": "80"}, {"ihu": ["4.0"]}, {"summary": "x" * 200}, {"summary": ""}, {"maintainers": ["@a"]}, {"colour": "red"}, {"tried": ""}):
            self.assertTrue(self.wrong(**new), new)
        for new in ({"commit": "main"}, {"commit": "v1.0"}, {"git": "git@github.com:a/b"}, {"git": "https://example.org/a --upload-pack=x"}, {"branch": "main"}):
            self.assertTrue(self.wrong("source", **new), new)
        for new in ({"package": "../x"}, {"package": "/etc"}, {"folder": "a/../../b"}, {"run": ""}, {"python": ["pillow"]}, {"python": ["-r x==1"]}):
            self.assertTrue(self.wrong("build", **new), new)

    def test_this_repository(self): self.assertFalse(quiet(feed.check))


class Publishing(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root, self.index = tmp.name, None
        for p in (mock.patch.object(feed, "ROOT", self.root), mock.patch.object(feed, "feed", lambda: self.index), mock.patch.object(packages, "check_index", lambda d: None),
                  mock.patch.dict(os.environ, {"GITHUB_REPOSITORY": "o/community"})):
            p.start(); self.addCleanup(p.stop)
        self.app("one", "0x50", "One", 1, "1.0.0"); self.app("two", "0x51", "Two", 1, "1.0.0")

    def app(self, folder, app_id, title, code, version, says=None):
        """a recipe, and what its build made; says: what the package says of itself, if that is something else"""
        os.makedirs(os.path.join(self.root, "apps", folder), exist_ok=True)
        with open(os.path.join(self.root, "apps", folder, "app.toml"), "w") as f:
            f.write('id = "%s"\nname = "%s"\nsummary = "s"\nauthor = "a"\nmaintainers = ["a"]\nlicense = "MIT"\nihu = ["3.2"]\ntried = "no"\n[source]\ngit = "https://example.org/a.git"\ncommit = "%s"\n'
                    '[build]\nrun = "x"\npackage = "p"\n' % (app_id, title, "a" * 40))
        pid, name = says or (app_id, title)
        manifest = 'PackageID = 0x%08X\nApplicationName = "%s"\nApplicationVersion = %d\nViewProcessName = "a.exe"\nIconPath = "app_pane.png"\nIconPathOTA = "icon.png"\n' % (int(pid, 0), name, code)
        pkg, dist = os.path.join(self.root, "pkg"), os.path.join(self.root, "dist", folder)
        os.makedirs(pkg, exist_ok=True); os.makedirs(dist, exist_ok=True)
        for f in os.listdir(dist): os.remove(os.path.join(dist, f))
        for f, data in (("ManifestFile.ini", manifest.encode("utf-16")), ("a.exe", version.encode()), ("app_pane.png", b"\x89PNG\r\n\x1a\n"), ("icon.png", b"\x89PNG\r\n\x1a\n")):
            with open(os.path.join(pkg, f), "wb") as h: h.write(data)
        with open(os.path.join(dist, "0x%08X-%s.zip" % (int(pid, 0), version)), "wb") as f: f.write(packages.zip_package(pkg)[0])

    def go(self):
        out = os.path.join(self.root, "publish")
        tags = quiet(feed.publish, out)
        with open(os.path.join(out, "feed", packages.INDEX), "rb") as f: self.index = f.read()
        for a in json.loads(self.index)["apps"]:            # what was released now is what the index means
            tag, name = a["url"].split("/")[-2:]
            if tag in tags:
                with open(os.path.join(out, tag, name), "rb") as f: self.assertEqual(hashlib.sha256(f.read()).hexdigest(), a["sha256"])
        return tags, {a["name"]: [a["version"]] + [v["version"] for v in a.get("versions", [])] for a in json.loads(self.index)["apps"]}

    def test_updates(self):
        self.assertEqual(self.go(), (["one-1.0.0", "two-1.0.0"], {"One": ["1.0.0"], "Two": ["1.0.0"]}))
        self.assertEqual(self.go()[0], [])
        self.app("two", "0x51", "Two", 2, "1.1.0")
        self.assertEqual(self.go(), (["two-1.1.0"], {"One": ["1.0.0"], "Two": ["1.1.0", "1.0.0"]}))
        self.app("two", "0x51", "Two", 1, "0.9.0")
        self.assertEqual(self.go()[0], [])                  # never downwards

    def test_a_recipe_that_goes_takes_its_app_along(self):
        self.go()
        for d in ("apps", "dist"):
            for f in os.listdir(os.path.join(self.root, d, "one")): os.remove(os.path.join(self.root, d, "one", f))
            os.rmdir(os.path.join(self.root, d, "one"))
        self.assertEqual(self.go(), ([], {"Two": ["1.0.0"]}))

    def test_a_build_cannot_pass_as_another_app(self):
        for says in (("0x51", "One"), ("0x50", "Two"), ("0xC1", "Homebrew")):
            self.app("one", "0x50", "One", 9, "9.0.0", says)
            self.assertRaises(SystemExit, self.go)


if __name__ == "__main__":
    unittest.main()
