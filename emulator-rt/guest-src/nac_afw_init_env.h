/* nac_afw_init_env.h - pure parser for the NAC_AFW_INIT opt-in contract.
 *
 * Shared by the guest preload (nac_afw_init.c) and the offline host test
 * (test_afw_init_env.c), so the test exercises the exact classification the
 * guest runs. No libc, no Qt, no global state.
 *
 * Contract (explicit enable/disable):
 *   unset / "" / "1" / "default" / "on" / "yes" / "true"
 *       -> default 8-library list, dependency order (enabled)
 *   "0" / "off" / "no" / "false"
 *       -> disabled; no library is loaded
 *   "/abs/path[:/abs/path...]"
 *       -> custom list; every item must be an absolute path
 *   anything else
 *       -> invalid; the caller logs it and falls back to the default list
 *
 * Why: hmi-start.sh used to hand over NAC_AFW_INIT=1 for enabled mode, and
 * the old parser treated every nonempty value except "0" as a colon-separated
 * path list. It therefore called dlopen("1"), the default list never ran, and
 * terra-fix-e1/e2 could not validate the shim (evidence NO-CLAIM).
 */
#ifndef NAC_AFW_INIT_ENV_H
#define NAC_AFW_INIT_ENV_H

#define NAC_AFW_INIT_DEFAULT  0
#define NAC_AFW_INIT_DISABLED 1
#define NAC_AFW_INIT_CUSTOM   2
#define NAC_AFW_INIT_INVALID  3

static int nac_afw_init_streq(const char *a, const char *b)
{
    unsigned long i = 0;

    while (a[i] && a[i] == b[i]) i++;
    return a[i] == b[i];
}

static int nac_afw_init_classify(const char *value)
{
    if (!value || !*value) return NAC_AFW_INIT_DEFAULT;
    if (nac_afw_init_streq(value, "1") ||
        nac_afw_init_streq(value, "default") ||
        nac_afw_init_streq(value, "on") ||
        nac_afw_init_streq(value, "yes") ||
        nac_afw_init_streq(value, "true"))
        return NAC_AFW_INIT_DEFAULT;
    if (nac_afw_init_streq(value, "0") ||
        nac_afw_init_streq(value, "off") ||
        nac_afw_init_streq(value, "no") ||
        nac_afw_init_streq(value, "false"))
        return NAC_AFW_INIT_DISABLED;
    if (value[0] == '/') return NAC_AFW_INIT_CUSTOM;
    return NAC_AFW_INIT_INVALID;
}

/* A custom-list item is only a library path when it is absolute. This keeps a
 * bare token such as "1" out of dlopen even inside a malformed list. */
static int nac_afw_init_item_is_abs_path(const char *item)
{
    return item && item[0] == '/';
}

#endif
