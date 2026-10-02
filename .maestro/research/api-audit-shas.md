# SHA-pinned audit — run 2026-09-29 19:47 ET

Method: `/repos/{o}/{r}` -> default branch head SHA; `/git/trees/{SHA}?recursive=1`
(all `truncated:false`); `/commits?per_page=20`. Counts are file counts by extension,
vendor-excluded, **not** parser-based executable LOC. Every count below is pinned to the
tree SHA named on its row, so it is reproducible.

## sindresorhus/p-queue
- **head SHA `180ab9e25cd10b6f548767d7176076b50d25e188`** (branch `main`), tree truncated: `False`
- impl files **6**, test files **8**, total blobs 24 — pinned at `180ab9e25cd1`
- last push `2026-07-22` · newest commit `2026-07-22`
- commits (SHA — date — title):
    - `180ab9e25cd1` 2026-07-22  9.3.3
    - `89a10bb7ade7` 2026-07-22  Fix rate limiter delaying tasks in a fresh window when `intervalCap > 1`
    - `98ccb4887710` 2026-07-21  Meta tweaks
    - `78d494a392f4` 2026-07-20  9.3.2
    - `9efde425e233` 2026-07-20  Fix per-task timeout validation
    - `a06fbc928725` 2026-07-03  9.3.1

## psf/pyperf
- **head SHA `cbf4a09c17c076ded32da38009d37d5e1e5f65f0`** (branch `main`), tree truncated: `False`
- impl files **32**, test files **13**, total blobs 86 — pinned at `cbf4a09c17c0`
- last push `2026-09-28` · newest commit `2026-09-28`
- commits (SHA — date — title):
    - `cbf4a09c17c0` 2026-09-28  Optimized the `_common_metadata()` function (#261)
    - `438034aeca17` 2026-09-13  Optimize the format_number() function (#258)
    - `7a2a0e1e9028` 2026-09-13  Allow zero mem_max_rss metadata values (#260)
    - `07b44301bb3f` 2026-09-01  Bump the actions group with 2 updates (#256)
    - `5a6b56090f9c` 2026-08-31  Made _T_DIST_95_CONF_LEVELS a tuple (#254)
    - `3c3c16397a88` 2026-08-05  Bump build from 1.4.4 to 1.5.0 in /.github/workflows in the pip group (#249)

## triton-inference-server/core
- **head SHA `3af839d613da6995051f9bcfab00efe2eac87d4c`** (branch `main`), tree truncated: `False`
- impl files **120**, test files **16**, total blobs 152 — pinned at `3af839d613da`
- last push `2026-09-17` · newest commit `2026-09-17`
- commits (SHA — date — title):
    - `3af839d613da` 2026-09-17  feat: check request cancellation before backend dispatch (#522)
    - `177068011d28` 2026-09-15  build: migrate tritonserver wheel to hatchling with PEP 639 metadata (#527)
    - `4809f7d96aef` 2026-09-11  build: Update C++ standard from c++17 to c++20 (#525)
    - `9ca3b3ec1e7b` 2026-09-02  fix: reserve completion-queue slot at enqueue to restore preserve_ordering (#5
    - `23069fcf67fc` 2026-08-17  ci: enable secret-scan-trufflehog pre-commit hook (#521)
    - `bb85687948a8` 2026-08-13  fix: Do not autofill default_model_filename for Python-runtime PyTorch models 

## trekhleb/javascript-algorithms
- **head SHA `85293e3e2b88f4d2ce330d956b139cf628aa1e82`** (branch `master`), tree truncated: `False`
- impl files **178**, test files **183**, total blobs 679 — pinned at `85293e3e2b88`
- last push `2026-07-26` · newest commit `2026-07-26`
- commits (SHA — date — title):
    - `85293e3e2b88` 2026-07-26  Remove Project Backers section
    - `e087629d2a41` 2026-07-26  Add links to sattelite apps (thinking and drawing)
    - `5fcf3d713606` 2026-07-26  Add links to sattelite apps (thinking and drawing)
    - `0f52fbaced5d` 2026-06-26  Recompute graph edge key after reverse to reflect new direction
    - `dc12f1f5da28` 2026-06-26  Fix graph reverse method
    - `705c3bec5619` 2026-06-26  Add test for graph reverse with cycle of length two

## giltene/wrk2
- **head SHA `44a94c17d8e6a0bac8559b53da76848e430cb7a7`** (branch `master`), tree truncated: `False`
- impl files **30**, test files **0**, total blobs 239 — pinned at `44a94c17d8e6`
- last push `2024-03-03` · newest commit `2019-09-24`
- commits (SHA — date — title):
    - `44a94c17d8e6` 2019-09-24  Merge pull request #80 from giltene/jr/status
    - `d52c97732b50` 2019-09-21  Add build status badge to README.md
    - `5bca7d766391` 2019-08-17  Update .travis.yml
    - `39bacf27f43e` 2019-08-17  Create .travis.yml
    - `281c6b7ab024` 2019-08-17  Merge pull request #66 from AnderEnder/fix/macosx-mojave
    - `24f993fc897d` 2018-11-22  fix #65 build on macosx on Mojave

## donnemartin/system-design-primer
- **head SHA `ae9bbd7b02d90b9866215de185217d33f39ab733`** (branch `master`), tree truncated: `False`
- impl files **26**, test files **0**, total blobs 139 — pinned at `ae9bbd7b02d9`
- last push `2026-09-15` · newest commit `2026-03-20`
- commits (SHA — date — title):
    - `ae9bbd7b02d9` 2026-03-20  Fix link for UDP vs TCP (#1153)
    - `83046eba2aca` 2026-03-15  Fix broken link to PayPal Developer Blog (#1189)
    - `19a26e66e7d8` 2026-03-12  Update link for understanding latency vs throughput (#1163)
    - `02a4319e0cb8` 2026-03-12  Fix URL for Layer 4 load balancing (#1181)
    - `bf0262c8c66b` 2026-03-11  Fix link for push and pull CDNs (#1190)
    - `daa1233680a3` 2026-03-08  Fix grammar in Motivation section (#1203)


## Triton test inventory, pinned at `3af839d613da`

- `python/test/test_api.py`
- `python/test/test_api_models/test/1/model.py`
- `python/test/test_binding.py`
- `python/test/test_logging_callback.py`
- `src/test/async_work_queue_test.cc`
- `src/test/backend_output_detail_test.cc`
- `src/test/input_byte_size_test.cc`
- `src/test/instance_queue_test.cc`
- `src/test/memory_test.cc`
- `src/test/metrics_api_test.cc`
- `src/test/pinned_memory_manager_test.cc`
- `src/test/query_test.cc`
- `src/test/register_api_test.cc`
- `src/test/repo_agent_test.cc`
- `src/test/request_cancellation_test.cc`
- `src/test/response_cache_test.cc`

### Fetched contents of `python/test/test_api.py` at `3af839d613da` (blob sha `3baf301114d2`, 26292 bytes)
Assertion lines found: **50**. First 14 verbatim:

```python
assert server.ready()
assert (
assert fp16_input[0][0] == fp16_output[0][0]
assert server.ready()
assert gpu_array.device == cupy.cuda.Device(0)
numpy.testing.assert_array_equal(cpu_array, gpu_array.get())
assert gpu_array.__cuda_array_interface__["data"][0] == memory_buffer.data_ptr
assert torch_tensor.data_ptr() == tensor.data_ptr
assert torch_tensor.nbytes == tensor.size
assert torch_tensor.__dlpack_device__() == tensor.__dlpack_device__()
numpy.testing.assert_array_equal(torch_tensor.numpy(), cpu_array)
assert torch_tensor.data_ptr() == cpu_array.ctypes.data
assert len(tensor_objects) == 0, "Leaked Tensors"
assert sys.getrefcount(owner) - 1 == 1, "Invalid Count"
```
