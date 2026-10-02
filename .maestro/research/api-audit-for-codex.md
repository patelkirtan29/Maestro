# API audit for Codex — run 2026-09-29 from a REST-enabled shell

Recursive `/git/trees?recursive=1` + `/languages` + `/commits?per_page=20`.
Implementation vs test counted separately; vendored/generated paths excluded.

## sindresorhus/p-queue
- default_branch `main` · tree truncated: **False** · total blobs 24
- **implementation files: 6** · **test files: 8** (vendor-excluded)
- languages: TypeScript 100%
- last push `2026-07-22` · newest commit `2026-07-22`
- last 5 commit messages:
    - 2026-07-22  9.3.3
    - 2026-07-22  Fix rate limiter delaying tasks in a fresh window when `intervalCap > 1`
    - 2026-07-21  Meta tweaks
    - 2026-07-20  9.3.2
    - 2026-07-20  Fix per-task timeout validation
- sample test paths: test-d/index.test-d.ts, test/advanced.ts, test/basic.ts

## psf/pyperf
- default_branch `main` · tree truncated: **False** · total blobs 86
- **implementation files: 32** · **test files: 13** (vendor-excluded)
- languages: Python 100%
- last push `2026-09-28` · newest commit `2026-09-28`
- last 5 commit messages:
    - 2026-09-28  Optimized the `_common_metadata()` function (#261)
    - 2026-09-13  Optimize the format_number() function (#258)
    - 2026-09-13  Allow zero mem_max_rss metadata values (#260)
    - 2026-09-01  Bump the actions group with 2 updates (#256)
    - 2026-08-31  Made _T_DIST_95_CONF_LEVELS a tuple (#254)
- sample test paths: pyperf/tests/__init__.py, pyperf/tests/mult_list_bench.py, pyperf/tests/replay.py

## triton-inference-server/core
- default_branch `main` · tree truncated: **False** · total blobs 152
- **implementation files: 120** · **test files: 16** (vendor-excluded)
- languages: C++ 79%, C 9%, Python 8%, CMake 2%
- last push `2026-09-17` · newest commit `2026-09-17`
- last 5 commit messages:
    - 2026-09-17  feat: check request cancellation before backend dispatch (#522)
    - 2026-09-15  build: migrate tritonserver wheel to hatchling with PEP 639 metadata (#5
    - 2026-09-11  build: Update C++ standard from c++17 to c++20 (#525)
    - 2026-09-02  fix: reserve completion-queue slot at enqueue to restore preserve_orderi
    - 2026-08-17  ci: enable secret-scan-trufflehog pre-commit hook (#521)
- sample test paths: python/test/test_api.py, python/test/test_api_models/test/1/model.py, python/test/test_binding.py

## trekhleb/javascript-algorithms
- default_branch `master` · tree truncated: **False** · total blobs 679
- **implementation files: 178** · **test files: 183** (vendor-excluded)
- languages: JavaScript 100%
- last push `2026-07-26` · newest commit `2026-07-26`
- last 5 commit messages:
    - 2026-07-26  Remove Project Backers section
    - 2026-07-26  Add links to sattelite apps (thinking and drawing)
    - 2026-07-26  Add links to sattelite apps (thinking and drawing)
    - 2026-06-26  Recompute graph edge key after reverse to reflect new direction
    - 2026-06-26  Fix graph reverse method
- sample test paths: src/algorithms/cryptography/caesar-cipher/__test__/caesarCipher.test.js, src/algorithms/cryptography/hill-cipher/_test_/hillCipher.test.js, src/algorithms/cryptography/polynomial-hash/__test__/PolynomialHash.test.js

## giltene/wrk2
- default_branch `master` · tree truncated: **False** · total blobs 239
- **implementation files: 30** · **test files: 0** (vendor-excluded)
- languages: C 96%, Lua 1%, Makefile 0%, C++ 0%
- last push `2024-03-03` · newest commit `2019-09-24`
- last 5 commit messages:
    - 2019-09-24  Merge pull request #80 from giltene/jr/status
    - 2019-09-21  Add build status badge to README.md
    - 2019-08-17  Update .travis.yml
    - 2019-08-17  Create .travis.yml
    - 2019-08-17  Merge pull request #66 from AnderEnder/fix/macosx-mojave

## donnemartin/system-design-primer
- default_branch `master` · tree truncated: **False** · total blobs 139
- **implementation files: 26** · **test files: 0** (vendor-excluded)
- languages: Python 97%, Shell 2%
- last push `2026-09-15` · newest commit `2026-03-20`
- last 5 commit messages:
    - 2026-03-20  Fix link for UDP vs TCP (#1153)
    - 2026-03-15  Fix broken link to PayPal Developer Blog (#1189)
    - 2026-03-12  Update link for understanding latency vs throughput (#1163)
    - 2026-03-12  Fix URL for Layer 4 load balancing (#1181)
    - 2026-03-11  Fix link for push and pull CDNs (#1190)

