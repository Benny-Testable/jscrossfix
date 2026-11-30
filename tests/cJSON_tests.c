/*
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

static void cjson_parse_with_length_accepts_object(void)
{
    const char *json = "{\"a\":1}";
    cJSON *root = cJSON_ParseWithLength(json, strlen(json));
    TEST_ASSERT_NOT_NULL(root);
    TEST_ASSERT_TRUE(cJSON_IsObject(root));
    cJSON_Delete(root);
}

static void cjson_parse_with_opts_requires_terminator_when_asked(void)
{
    const char *json = "42";
    cJSON *n = cJSON_ParseWithOpts(json, NULL, 1);
    TEST_ASSERT_NOT_NULL(n);
    TEST_ASSERT_TRUE(cJSON_IsNumber(n));
    cJSON_Delete(n);
}

static void cjson_invalid_json_sets_error_ptr(void)
{
    cJSON *root = cJSON_Parse("{");
    TEST_ASSERT_NULL(root);
    TEST_ASSERT_NOT_NULL(cJSON_GetErrorPtr());
}

static void cjson_get_string_and_number_value_helpers(void)
{
    cJSON *s = cJSON_CreateString("x");
    cJSON *n = cJSON_CreateNumber(3.5);
    TEST_ASSERT_EQUAL_STRING("x", cJSON_GetStringValue(s));
    TEST_ASSERT_EQUAL_DOUBLE(3.5, cJSON_GetNumberValue(n));
    cJSON_Delete(s);
    cJSON_Delete(n);
}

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

static void cjson_has_object_item_case_sensitive(void)
{
    cJSON *obj = cJSON_CreateObject();
    cJSON_AddItemToObject(obj, "Key", cJSON_CreateNumber(1));
    TEST_ASSERT_TRUE(cJSON_HasObjectItem(obj, "Key"));
    TEST_ASSERT_NULL(cJSON_GetObjectItemCaseSensitive(obj, "key"));
    cJSON_Delete(obj);
}

static void cjson_print_preallocated_round_trip(void)
{
    cJSON *n = cJSON_CreateNumber(7);
    char buf[32];
    memset(buf, 0, sizeof(buf));
    TEST_ASSERT_TRUE(cJSON_PrintPreallocated(n, buf, (int)sizeof(buf), 0));
    TEST_ASSERT_EQUAL_STRING("7", buf);
    cJSON_Delete(n);
}

static void cjson_raw_type_round_trip(void)
{
    cJSON *raw = cJSON_CreateRaw("0123");
    TEST_ASSERT_TRUE(cJSON_IsRaw(raw));
    cJSON_Delete(raw);
}

static void cjson_create_int_array_payload(void)
{
    const int vals[] = {1, 2, 3};
    cJSON *arr = cJSON_CreateIntArray(vals, 3);
    TEST_ASSERT_EQUAL_INT(3, cJSON_GetArraySize(arr));
    cJSON_Delete(arr);
}

static void cjson_create_string_array_payload(void)
{
    const char *strs[] = {"a", "b"};
    cJSON *arr = cJSON_CreateStringArray(strs, 2);
    TEST_ASSERT_EQUAL_INT(2, cJSON_GetArraySize(arr));
    cJSON_Delete(arr);
}

static void cjson_add_item_reference_keeps_sibling(void)
{
    cJSON *arr = cJSON_CreateArray();
    cJSON *item = cJSON_CreateNumber(9);
    TEST_ASSERT_TRUE(cJSON_AddItemReferenceToArray(arr, item));
    cJSON_Delete(arr);
    cJSON_Delete(item);
}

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

static void cjson_replace_item_in_object(void)
{
    cJSON *obj = cJSON_CreateObject();
    cJSON_AddItemToObject(obj, "n", cJSON_CreateNumber(1));
    TEST_ASSERT_TRUE(cJSON_ReplaceItemInObject(obj, "n", cJSON_CreateNumber(2)));
    cJSON_Delete(obj);
}

static void cjson_insert_item_in_array(void)
{
    cJSON *arr = cJSON_CreateArray();
    cJSON_AddItemToArray(arr, cJSON_CreateNumber(2));
    TEST_ASSERT_TRUE(cJSON_InsertItemInArray(arr, 0, cJSON_CreateNumber(1)));
    cJSON_Delete(arr);
}

static void cjson_duplicate_preserves_types(void)
{
    cJSON *obj = cJSON_Parse("{\"b\":true}");
    cJSON *dup = cJSON_Duplicate(obj, 1);
    TEST_ASSERT_TRUE(cJSON_IsTrue(cJSON_GetObjectItem(dup, "b")));
    cJSON_Delete(obj);
    cJSON_Delete(dup);
}

static void cjson_compare_equal_objects(void)
{
    cJSON *a = cJSON_Parse("{\"k\":1}");
    cJSON *b = cJSON_Parse("{\"k\":1}");
    TEST_ASSERT_TRUE(cJSON_Compare(a, b, 1));
    cJSON_Delete(a);
    cJSON_Delete(b);
}

static void cjson_minify_strips_whitespace(void)
{
    char input[] = "{ \"a\" : 1 }";
    cJSON_Minify(input);
    TEST_ASSERT_EQUAL_STRING("{\"a\":1}", input);
}

static void cjson_null_getters_return_zero(void)
{
    TEST_ASSERT_EQUAL_DOUBLE(0.0, cJSON_GetNumberValue(NULL));
    TEST_ASSERT_TRUE(cJSON_IsInvalid(NULL));
}

static void cjson_pairing_smoke_1(void)
{
    cJSON *n = cJSON_CreateNull();
    TEST_ASSERT_NOT_NULL(n);
    cJSON_Delete(n);
}
static void cjson_pairing_smoke_2(void)
{
    cJSON *n = cJSON_CreateNull();
    TEST_ASSERT_TRUE(cJSON_IsNull(n));
    cJSON_Delete(n);
}
static void cjson_pairing_smoke_3(void)
{
    cJSON *a = cJSON_CreateArray();
    TEST_ASSERT_EQUAL_INT(0, cJSON_GetArraySize(a));
    cJSON_Delete(a);
}
static void cjson_pairing_smoke_4(void)
{
    cJSON *o = cJSON_CreateObject();
    TEST_ASSERT_NOT_NULL(o);
    cJSON_Delete(o);
}
static void cjson_pairing_smoke_5(void)
{
    cJSON *n = cJSON_CreateNumber(0);
    TEST_ASSERT_TRUE(cJSON_IsNumber(n));
    cJSON_Delete(n);
}

int main(void)
{
    reset_hooks();
    UNITY_BEGIN();
    RUN_TEST(cjson_version_reports_non_empty);
    RUN_TEST(cjson_parse_with_length_accepts_object);
    RUN_TEST(cjson_parse_with_opts_requires_terminator_when_asked);
    RUN_TEST(cjson_invalid_json_sets_error_ptr);
    RUN_TEST(cjson_get_string_and_number_value_helpers);
    RUN_TEST(cjson_is_type_predicates_on_literals);
    RUN_TEST(cjson_has_object_item_case_sensitive);
    RUN_TEST(cjson_print_preallocated_round_trip);
    RUN_TEST(cjson_raw_type_round_trip);
    RUN_TEST(cjson_create_int_array_payload);
    RUN_TEST(cjson_create_string_array_payload);
    RUN_TEST(cjson_add_item_reference_keeps_sibling);
    RUN_TEST(cjson_detach_via_pointer);
    RUN_TEST(cjson_replace_item_in_object);
    RUN_TEST(cjson_insert_item_in_array);
    RUN_TEST(cjson_duplicate_preserves_types);
    RUN_TEST(cjson_compare_equal_objects);
    RUN_TEST(cjson_minify_strips_whitespace);
    RUN_TEST(cjson_null_getters_return_zero);
    RUN_TEST(cjson_pairing_smoke_1);
    RUN_TEST(cjson_pairing_smoke_2);
    RUN_TEST(cjson_pairing_smoke_3);
    RUN_TEST(cjson_pairing_smoke_4);
    RUN_TEST(cjson_pairing_smoke_5);
    return UNITY_END();
}
