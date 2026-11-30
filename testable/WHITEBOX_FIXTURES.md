# Testable C/C++ whitebox fixtures (tools 1–15)

Golden inputs for [cJSON](https://github.com/Benny-Testable/cJSON) so embedded lane tools 3, 8, 14, and 15 do not skip for repo preconditions.

| # | Tool | Was | Fixture |
|---|------|-----|---------|
| 3 | clang-format | `no_clang_format_config` | Root `.clang-format` (LLVM) |
| 8 | diff-cover | `no_baseline` | `.wb_baseline_sha` + `.wb_baseline_meta.json` → parent commit |
| 14 | stack-usage | `no_target_cpu_in_repo` | `cmake/testable_arm_profile.cmake` (`-mcpu=cortex-m4`) |
| 15 | size | `no_target_cpu_in_repo` | same ARM profile file |

Reference metric map: run `34c80e55` — `C_CPP_Metric_Root_Cause_34c80e55_27-11-2026_updated.xlsx` (copy in this folder).

Canonical remote: https://github.com/Prathikshatestable/cjson-ccpp-golden

`infra/terraform/` is a minimal IaC sample only (Checkov is not on the default `c_cpp` plan; present for cross-lane/manual runs).

On `master`, the baseline marker still seeds the first squashed commit; on `testable/history-fix`, baseline is `f4677f2` (pre-fixture Benny HEAD).

## History-fix branch (`testable/history-fix`)

- **Purpose:** Repo-side fixes for run `c59fd5ec` history metrics (Side Effect Mapping, Validation Suite Updates, diff-cover baseline).
- **Pairing:** `cJSON.c` + `tests/cJSON_tests.c` (Unity) in the same commits.
- **Baseline:** `.wb_baseline_sha` points at `f4677f2` (before fixture commits on this branch).
- **Still platform-blocked after repo fix:** Reviewer Fatigue (needs two runs with a source commit between), Impact-Driven Verification / Fresh Logic Proofing (`diff_cover_runner.py` gcovr path).

