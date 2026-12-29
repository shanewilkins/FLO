# Vendored ELK runtime

FLO distributions include `elkjs` 0.12.1's `lib/elk.bundled.js` so rendering
needs neither an adjacent `node_modules` directory nor a Node.js runtime. The
generated bundle and its `ELKJS_LICENSE.md` are downloaded from the npm registry
tarball by `scripts/release/vendor_elkjs.py --fetch`. The committed files are verified
against pinned sha256 digests, so sdists and wheels are reproducible without
network access.

Source: <https://github.com/kieler/elkjs/tree/0.12.1>

License: EPL-2.0 OR GPL-3.0-or-later, as declared by `elkjs` 0.12.1.

Do not edit the generated files by hand. The bundle, worker, and license are
committed so sdists and wheels are reproducible from a clean checkout. The
default `python scripts/release/vendor_elkjs.py` run only verifies them against the
recorded sha256 digests and makes no network call.

To upgrade ELK, change `ELKJS_VERSION`, `ELKJS_INTEGRITY`, and the `ELKJS_SHA256`
digests in `scripts/release/vendor_elkjs.py`. Then run `python scripts/release/vendor_elkjs.py --fetch`
to download the tarball, verify its sha512 integrity, and rewrite the files.
Record the printed digests, commit the regenerated files, and exercise the
clean-wheel render smoke test.
