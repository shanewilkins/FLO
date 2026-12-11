# FLO Support Matrix

FLO supports local, trusted-source authoring with Python 3.14. Direct SVG
layout runs the bundled ELK JavaScript through QuickJS-NG, which the Python
installer installs as a native dependency.

| Environment | Status | Evidence |
| --- | --- | --- |
| Ubuntu latest, Python 3.14 | Supported target | Full test suite, clean-wheel authoring journey without Node on `PATH`, layout parity checks, and headless Chrome SVG consumption |
| macOS latest on Apple Silicon, Python 3.14 | Supported target | Clean-wheel authoring journey without Node on `PATH`, layout parity checks, and headless Chrome SVG consumption |
| Windows | Not currently supported | no CI or maintainer validation; contributions require equivalent clean-wheel and render evidence |

Supported artifacts are the combinations listed by the renderer capability matrix. Chrome consumption proves that the maintained white-belt SVG opens and rasterizes in one browser engine; it is not a claim of complete browser, print, or assistive-technology coverage.

The source trust and resource boundary is defined in `policy/source_trust.md`. Hosted uploads and arbitrary untrusted source are outside the current support claim.
