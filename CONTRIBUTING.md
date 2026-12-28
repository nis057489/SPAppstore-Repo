# Your app in here

Your code stays in your own public git repository. What comes here is one small file, `apps/<name>/app.toml`.

You need Python 3.11 or later, Git, and the core repository in a folder beside this one: `git clone https://github.com/<organisation>/sensus-core`

## Add

```sh
python tools/feed.py new my-app https://github.com/me/my-app      # makes apps/my-app/app.toml: fill it in
python tools/feed.py check
python tools/feed.py build my-app                                  # what GitHub will do, in build/ and dist/
python tools/feed.py conflicts my-app
```

Then open a pull request. If **ok** is green, it can be merged: a maintainer looks at the recipe, not at your code.

## Update

Raise `Version` and `VersionName` in your app's `app.conf`, push that to your repository, then here:

```sh
python tools/feed.py update my-app       # takes your newest commit
```

and a pull request again. Without a higher `Version` nothing is released, as no car would be offered it.

## What an app needs

* **Its source is public**, with a licence that lets others pass it on, and GitHub can build it: on Ubuntu, with Python, and no step by hand. No finished programs, nothing of Volvo's.
  The recipe's tools come in fixed versions (`build.python`).
* **Values of its own.** Apps are often started from a copy of another one, and what is left of the old one gets in the way of it: the `PackageID` (`0x50` to `0xFF`), name, names of its
  programs, folders, port on `127.0.0.1`, shared memory, mutexes and events, and the GUID of its firewall sublayer. `conflicts` looks for these, in the core's apps too.
* **Icons that fit:** square, with at least 8 % of the canvas clear on every side.
* **An honest `tried`:** which car, which IHU version, or "not in a car yet". People decide by it.

It may have small `.patch` files next to `app.toml`, for what a build here needs and your repository should not have.

## Taking an app out

Delete its folder. It leaves the list with the next merge; cars that have it keep it. Maintainers take an app out if it harms units, if it is not what it says, if it breaks the
rules above, or if it has not built for a month and its maintainers do not answer.
