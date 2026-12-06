/*
 * test_afw_init_env.c - host-side unit test for the NAC_AFW_INIT contract.
 *
 * The guest shim is ARM and -nostdlib, so this compiles the pure parser it
 * includes (nac_afw_init_env.h) for the host and checks the contract that
 * terra-fix-e1/e2 violated: enabled mode (NAC_AFW_INIT=1 from hmi-start.sh)
 * must select the default library list, never dlopen the literal path "1",
 * and disable/custom modes must stay explicit.
 *
 * Build/run: cc -o /tmp/t_afw_env emulator-rt/guest-src/test_afw_init_env.c
 */
#include <stdio.h>

#include "nac_afw_init_env.h"

static int failures = 0;

static void expect_mode(const char *value, int want)
{
    int got = nac_afw_init_classify(value);
    const char *label = value ? value : "(unset)";

    if (got != want) {
        printf("FAIL classify %-24s want %d got %d\n", label, want, got);
        failures++;
    } else {
        printf("ok   classify %-24s %d\n", label, got);
    }
}

static void expect_path(const char *item, int want)
{
    int got = nac_afw_init_item_is_abs_path(item);
    const char *label = item ? item : "(null)";

    if (got != want) {
        printf("FAIL path     %-24s want %d got %d\n", label, want, got);
        failures++;
    } else {
        printf("ok   path     %-24s %d\n", label, got);
    }
}

int main(void)
{
    /* Enabled: unset, empty, and the explicit tokens hmi-start.sh may pass. */
    expect_mode(NULL, NAC_AFW_INIT_DEFAULT);
    expect_mode("", NAC_AFW_INIT_DEFAULT);
    expect_mode("1", NAC_AFW_INIT_DEFAULT);
    expect_mode("default", NAC_AFW_INIT_DEFAULT);
    expect_mode("on", NAC_AFW_INIT_DEFAULT);
    expect_mode("yes", NAC_AFW_INIT_DEFAULT);
    expect_mode("true", NAC_AFW_INIT_DEFAULT);

    /* Disabled: explicit, never an empty-string accident. */
    expect_mode("0", NAC_AFW_INIT_DISABLED);
    expect_mode("off", NAC_AFW_INIT_DISABLED);
    expect_mode("no", NAC_AFW_INIT_DISABLED);
    expect_mode("false", NAC_AFW_INIT_DISABLED);

    /* Custom lists are absolute paths; a bare token is invalid, not a path. */
    expect_mode("/usr/lib/ovip/AppFwk/Core/private/Extensions/libAEC.so",
                NAC_AFW_INIT_CUSTOM);
    expect_mode("/usr/lib/a.so:/usr/lib/b.so", NAC_AFW_INIT_CUSTOM);
    expect_mode("1:/usr/lib/a.so", NAC_AFW_INIT_INVALID);
    expect_mode("libAEC.so", NAC_AFW_INIT_INVALID);
    expect_mode("Default", NAC_AFW_INIT_INVALID);

    /* The literal "1" can never reach dlopen through the custom-list path. */
    expect_path(NULL, 0);
    expect_path("", 0);
    expect_path("1", 0);
    expect_path("default", 0);
    expect_path("libAEC.so", 0);
    expect_path("/usr/lib/ovip/AppFwk/Core/private/Extensions/libAEC.so", 1);

    printf(failures ? "RESULT FAIL (%d)\n" : "RESULT PASS (%d)\n", failures);
    return failures ? 1 : 0;
}
