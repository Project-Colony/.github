<div align="center">

**The Project Colony organization profile, plus the security policy and contributing guide that every repository falls back on.**

</div>

[![License: GPL-3.0-or-later](https://img.shields.io/badge/License-GPL--3.0--or--later-blue.svg)](LICENSE)

This is the community health repository of the [Project-Colony](https://github.com/Project-Colony) organization.
[`profile/README.md`](profile/README.md) is the organization page, [`SECURITY.md`](SECURITY.md) and [`CONTRIBUTING.md`](CONTRIBUTING.md) are the defaults for every repository that has none of its own, and [`.github/FUNDING.yml`](.github/FUNDING.yml) holds the funding links.

The organization page is text and shows none of the pictures in [`profile/assets`](profile/assets). [Colony's README](https://github.com/Project-Colony/Colony) shows `themes.svg` from there, so keep that file at its address. [`tools/draw.py`](tools/draw.py) draws them all:

```sh
tools/draw.py path/to/Project-Colony-Resources
```

The colony behind the programs is a 3D scene, made from numbers by [`tools/scene.py`](tools/scene.py). It has to be rendered again only when a ring gets or loses a program, or changes place. Both are set in [`tools/orbits.py`](tools/orbits.py). Render first, then run `draw.py`:

```sh
blender --background --python tools/scene.py -- tools/render
```

> **Status:** documentation only. The scripts here draw the pictures, and nothing is released from this repository.

## Privacy

This repository holds documentation. It collects, stores and sends nothing.

## License

Licensed under the [GNU General Public License v3.0 or later](LICENSE).
