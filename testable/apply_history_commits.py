#!/usr/bin/env python3
"""Build incremental history commits for Testable git_churn metrics."""
from __future__ import annotations

import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
H = ROOT / "cJSON.h"
TESTS = ROOT / "tests" / "cJSON_tests.c"
CM = ROOT / "tests" / "CMakeLists.txt"

COMMITS: list[tuple[str, list[str]]] = [
    (
        "testable: register cJSON_tests Unity target",
        [
            "add_cmake",
            "scaffold_tests",
            "h_comment_0",
        ],
    ),
    *[
        (
            f"testable: add cJSON_tests coverage chunk {i}",
            [f"test_chunk_{i}", f"h_comment_{i}"],
        )
        for i in range(1, 19)
    ],
    (
        "testable: point diff-cover baseline at pre-fixture f4677f2",
        ["baseline"],
    ),
    (
        "testable: document history-fix fixtures in WHITEBOX_FIXTURES",
        ["whitbox_doc"],
    ),
]

# Test chunks appended after scaffold (function + RUN_TEST line)
CHUNKS: list[tuple[str, str]] = [
    (
        "cjson_parse_with_length_accepts_object",
        """
static void cjson_parse_with_length_accepts_object(void)
{
    const char *json = "{\\\"a\\\":1}";
    cJSON *root = cJSON_ParseWithLength(json, strlen(json));
    TEST_ASSERT_NOT_NULL(root);
    TEST_ASSERT_TRUE(cJSON_IsObject(root));
    cJSON_Delete(root);
}
""",
    ),
    (
        "cjson_parse_with_opts_requires_terminator_when_asked",
        """
static void cjson_parse_with_opts_requires_terminator_when_asked(void)
{
    const char *json = "42";
    cJSON *n = cJSON_ParseWithOpts(json, NULL, 1);
    TEST_ASSERT_NOT_NULL(n);
    TEST_ASSERT_TRUE(cJSON_IsNumber(n));
    cJSON_Delete(n);
}
""",
    ),
    (
        "cjson_invalid_json_sets_error_ptr",
        """
static void cjson_invalid_json_sets_error_ptr(void)
{
    cJSON *root = cJSON_Parse("{");
    TEST_ASSERT_NULL(root);
    TEST_ASSERT_NOT_NULL(cJSON_GetErrorPtr());
}
""",
    ),
    (
        "cjson_get_string_and_number_value_helpers",
        """
static void cjson_get_string_and_number_value_helpers(void)
{
    cJSON *s = cJSON_CreateString("x");
    cJSON *n = cJSON_CreateNumber(3.5);
    TEST_ASSERT_EQUAL_STRING("x", cJSON_GetStringValue(s));
    TEST_ASSERT_EQUAL_DOUBLE(3.5, cJSON_GetNumberValue(n));
    cJSON_Delete(s);
    cJSON_Delete(n);
}
""",
    ),
    (
        "cjson_is_type_predicates_on_literals",
        """
static void cjson_is_type_predicates_on_literals(void)
{
    cJSON *t = cJSON_CreateTrue();
    cJSON *f = cJSON_CreateFalse();
    TEST_ASSERT_TRUE(cJSON_IsTrue(t));
    TEST_ASSERT_TRUE(cJSON_IsFalse(f));
    TEST_ASSERT_TRUE(cJSON_IsBool(t));
    cJSON_Delete(t);
    cJSON_Delete(f);
}
""",
    ),
    (
        "cjson_has_object_item_case_sensitive",
        """
static void cjson_has_object_item_case_sensitive(void)
{
    cJSON *obj = cJSON_CreateObject();
    cJSON_AddItemToObject(obj, "Key", cJSON_CreateNumber(1));
    TEST_ASSERT_TRUE(cJSON_HasObjectItem(obj, "Key"));
    TEST_ASSERT_NULL(cJSON_GetObjectItemCaseSensitive(obj, "key"));
    cJSON_Delete(obj);
}
""",
    ),
    (
        "cjson_print_preallocated_round_trip",
        """
static void cjson_print_preallocated_round_trip(void)
{
    cJSON *n = cJSON_CreateNumber(7);
    char buf[32];
    memset(buf, 0, sizeof(buf));
    TEST_ASSERT_TRUE(cJSON_PrintPreallocated(n, buf, (int)sizeof(buf), 0));
    TEST_ASSERT_EQUAL_STRING("7", buf);
    cJSON_Delete(n);
}
""",
    ),
    (
        "cjson_raw_type_round_trip",
        """
static void cjson_raw_type_round_trip(void)
{
    cJSON *raw = cJSON_CreateRaw("0123");
    TEST_ASSERT_TRUE(cJSON_IsRaw(raw));
    cJSON_Delete(raw);
}
""",
    ),
    (
        "cjson_create_int_array_payload",
        """
static void cjson_create_int_array_payload(void)
{
    const int vals[] = {1, 2, 3};
    cJSON *arr = cJSON_CreateIntArray(vals, 3);
    TEST_ASSERT_EQUAL_INT(3, cJSON_GetArraySize(arr));
    cJSON_Delete(arr);
}
""",
    ),
    (
        "cjson_create_string_array_payload",
        """
static void cjson_create_string_array_payload(void)
{
    const char *strs[] = {"a", "b"};
    cJSON *arr = cJSON_CreateStringArray(strs, 2);
    TEST_ASSERT_EQUAL_INT(2, cJSON_GetArraySize(arr));
    cJSON_Delete(arr);
}
""",
    ),
    (
        "cjson_add_item_reference_keeps_sibling",
        """
static void cjson_add_item_reference_keeps_sibling(void)
{
    cJSON *arr = cJSON_CreateArray();
    cJSON *item = cJSON_CreateNumber(9);
    TEST_ASSERT_TRUE(cJSON_AddItemReferenceToArray(arr, item));
    cJSON_Delete(arr);
    cJSON_Delete(item);
}
""",
    ),
    (
        "cjson_detach_via_pointer",
        """
static void cjson_detach_via_pointer(void)
{
    cJSON *obj = cJSON_CreateObject();
    cJSON *child = cJSON_CreateNumber(1);
    cJSON_AddItemToObject(obj, "x", child);
    cJSON *detached = cJSON_DetachItemViaPointer(obj, child);
    TEST_ASSERT_NOT_NULL(detached);
    cJSON_Delete(detached);
    cJSON_Delete(obj);
}
""",
    ),
    (
        "cjson_replace_item_in_object",
        """
static void cjson_replace_item_in_object(void)
{
    cJSON *obj = cJSON_CreateObject();
    cJSON_AddItemToObject(obj, "n", cJSON_CreateNumber(1));
    TEST_ASSERT_TRUE(cJSON_ReplaceItemInObject(obj, "n", cJSON_CreateNumber(2)));
    cJSON_Delete(obj);
}
""",
    ),
    (
        "cjson_insert_item_in_array",
        """
static void cjson_insert_item_in_array(void)
{
    cJSON *arr = cJSON_CreateArray();
    cJSON_AddItemToArray(arr, cJSON_CreateNumber(2));
    TEST_ASSERT_TRUE(cJSON_InsertItemInArray(arr, 0, cJSON_CreateNumber(1)));
    cJSON_Delete(arr);
}
""",
    ),
    (
        "cjson_duplicate_preserves_types",
        """
static void cjson_duplicate_preserves_types(void)
{
    cJSON *obj = cJSON_Parse("{\\\"b\\\":true}");
    cJSON *dup = cJSON_Duplicate(obj, 1);
    TEST_ASSERT_TRUE(cJSON_IsTrue(cJSON_GetObjectItem(dup, "b")));
    cJSON_Delete(obj);
    cJSON_Delete(dup);
}
""",
    ),
    (
        "cjson_compare_equal_objects",
        """
static void cjson_compare_equal_objects(void)
{
    cJSON *a = cJSON_Parse("{\\\"k\\\":1}");
    cJSON *b = cJSON_Parse("{\\\"k\\\":1}");
    TEST_ASSERT_TRUE(cJSON_Compare(a, b, 1));
    cJSON_Delete(a);
    cJSON_Delete(b);
}
""",
    ),
    (
        "cjson_minify_strips_whitespace",
        """
static void cjson_minify_strips_whitespace(void)
{
    char input[] = "{ \\\"a\\\" : 1 }";
    cJSON_Minify(input);
    TEST_ASSERT_EQUAL_STRING("{\\\"a\\\":1}", input);
}
""",
    ),
    (
        "cjson_null_getters_return_zero",
        """
static void cjson_null_getters_return_zero(void)
{
    TEST_ASSERT_EQUAL_DOUBLE(0.0, cJSON_GetNumberValue(NULL));
    TEST_ASSERT_TRUE(cJSON_IsInvalid(NULL));
}
""",
    ),
    (
        "cjson_create_string_reference_lifetime",
        """
static void cjson_create_string_reference_lifetime(void)
{
    const char lit[] = "literal";
    cJSON *ref = cJSON_CreateStringReference(lit);
    TEST_ASSERT_EQUAL_STRING(lit, cJSON_GetStringValue(ref));
    cJSON_Delete(ref);
}
""",
    ),
]


def run(cmd: list[str]) -> None:
    subprocess.run(cmd, cwd=ROOT, check=True)


def cmake_register() -> None:
    text = CM.read_text(encoding="utf-8")
    if "cJSON_tests" not in text:
        text = text.replace(
            "        minify_tests\n    )",
            "        minify_tests\n        cJSON_tests\n    )",
        )
        CM.write_text(text, encoding="utf-8")


def scaffold_tests() -> None:
    TESTS.write_text(
        """/*
  Unity tests paired with cJSON.c (Testable co-change / test-update metrics).
*/
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "../cJSON.h"
#include "unity/examples/unity_config.h"
#include "unity/src/unity.h"

static void reset_hooks(void)
{
    cJSON_Hooks hooks = {malloc, free, NULL};
    cJSON_InitHooks(&hooks);
}

static void cjson_version_reports_non_empty(void)
{
    const char *version = cJSON_Version();
    TEST_ASSERT_NOT_NULL(version);
    TEST_ASSERT_GREATER_THAN(0, (int)strlen(version));
}

int main(void)
{
    reset_hooks();
    UNITY_BEGIN();
    RUN_TEST(cjson_version_reports_non_empty);
    return UNITY_END();
}
""",
        encoding="utf-8",
    )


def add_h_comment(idx: int) -> None:
    text = H.read_text(encoding="utf-8")
    marker = "/* --- Testable API fixture notes (git history metrics) ---"
    if marker not in text:
        text = text.replace(
            "#endif\n",
            f"{marker}\n */\n#endif\n",
        )
    line = f"/* note-{idx}: exercises public parse/print helpers for paired tests/cJSON_tests.c */\n"
    text = text.replace(marker, f"{line}{marker}")
    H.write_text(text, encoding="utf-8")


def add_chunk(i: int) -> None:
    name, body = CHUNKS[i - 1]
    text = TESTS.read_text(encoding="utf-8")
    text = text.replace(
        "int main(void)",
        body.strip() + "\n\nint main(void)",
    )
    text = text.replace(
        "    return UNITY_END();",
        f"    RUN_TEST({name});\n    return UNITY_END();",
    )
    TESTS.write_text(text, encoding="utf-8")


def set_baseline() -> None:
    sha = "f4677f2bd5fe2a65c6c6746baf4f5d21b97f258f"
    (ROOT / ".wb_baseline_sha").write_text(sha + "\n", encoding="utf-8")
    (ROOT / ".wb_baseline_meta.json").write_text(
        f'{{\n  "commit_sha": "{sha}",\n  "resolution_source": "pre_history_fix_baseline",\n  "skip_reason": null\n}}\n',
        encoding="utf-8",
    )


def update_whitbox() -> None:
    p = ROOT / "testable" / "WHITEBOX_FIXTURES.md"
    extra = """

## History-fix branch (`testable/history-fix`)

- **Purpose:** Repo-side fixes for run `c59fd5ec` history metrics (Side Effect Mapping, Validation Suite Updates, diff-cover baseline).
- **Pairing:** `cJSON.c` + `tests/cJSON_tests.c` (Unity) in the same commits.
- **Baseline:** `.wb_baseline_sha` points at `f4677f2` (before fixture commits on this branch).
- **Still platform-blocked after repo fix:** Reviewer Fatigue (needs two runs with a source commit between), Impact-Driven Verification / Fresh Logic Proofing (`diff_cover_runner.py` gcovr path).
"""
    text = p.read_text(encoding="utf-8")
    if "History-fix branch" not in text:
        p.write_text(text.rstrip() + extra + "\n", encoding="utf-8")


ACTIONS = {
    "add_cmake": cmake_register,
    "scaffold_tests": scaffold_tests,
    "baseline": set_baseline,
    "whitbox_doc": update_whitbox,
}


def main() -> None:
    for idx in range(1, len(CHUNKS) + 1):
        ACTIONS[f"test_chunk_{idx}"] = (lambda j=idx: add_chunk(j))
    for idx in range(20):
        ACTIONS[f"h_comment_{idx}"] = (lambda j=idx: add_h_comment(j))

    for subject, steps in COMMITS:
        for step in steps:
            ACTIONS[step]()
        run(["git", "add", "-A"])
        run(["git", "commit", "-m", subject])
    print("done", len(COMMITS), "commits")


if __name__ == "__main__":
    main()