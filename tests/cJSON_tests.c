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

int main(void)
{
    reset_hooks();
    UNITY_BEGIN();
    RUN_TEST(cjson_version_reports_non_empty);
    return UNITY_END();
}
