//! Pure, std-only UI logic helpers for the native launcher's GPUI views.
//!
//! This module is deliberately standalone: it imports nothing from the rest
//! of the crate, so it can be compiled and unit-tested on its own with
//! `rustc --edition 2024 --test launcher-rs/src/ui_logic.rs`. The views in
//! `main.rs` call these helpers to render build progress, the running timer,
//! log severity colours and shortened setup issue strings. Wire it in with
//! `mod ui_logic;` in `main.rs`.

use std::path::Path;
use std::time::Duration;

/// Issue prefixes from `setup::validate_assets` whose payload is a path under
/// the unpacked rootfs directory and can therefore be shortened for display.
const ROOTFS_ISSUE_PREFIXES: [&str; 1] = ["missing unpacked rootfs file: "];

/// Error keywords for [`classify_log_line`], matched case-insensitively.
const ERROR_PATTERNS: [&str; 3] = ["error", "fail", "fatal"];
/// Warning keywords for [`classify_log_line`], matched case-insensitively.
const WARN_PATTERNS: [&str; 1] = ["warn"];
/// Success keywords for [`classify_log_line`], matched case-insensitively.
const SUCCESS_PATTERNS: [&str; 5] = ["ok", "ready", "reached", "restored", "exited cleanly"];

/// Parse the last ninja progress token (`[done/total]`) out of a log line or
/// a whole log tail, returning `(done, total)`.
///
/// The entire input is scanned, so passing a multi-line tail yields the most
/// recent token. The last token found is authoritative: it is validated
/// (`total` must be positive and `done` must not exceed `total`), and `None`
/// is returned when it is invalid even if an earlier token was valid.
/// Bracketed text that is not exactly `<digits>/<digits>` — including tokens
/// whose numbers overflow `u32` — is not a token at all and is skipped.
///
/// ```text
/// parse_build_progress("[1204/2071] Compiling C object x.c.o") == Some((1204, 2071))
/// parse_build_progress("[1/2] a\n[3/4] b")                     == Some((3, 4))
/// parse_build_progress("ninja: build stopped")                 == None
/// parse_build_progress("[9/3]")                                == None
/// ```
pub fn parse_build_progress(line: &str) -> Option<(u32, u32)> {
    let bytes = line.as_bytes();
    let mut last = None;
    let mut i = 0;
    while i < bytes.len() {
        if bytes[i] == b'[' {
            if let Some((done, total, next)) = scan_progress_token(bytes, i) {
                last = Some((done, total));
                i = next;
                continue;
            }
        }
        i += 1;
    }
    match last {
        Some((done, total)) if total > 0 && done <= total => Some((done, total)),
        _ => None,
    }
}

/// Scan one `[done/total]` token starting at `bytes[start]` (which must be
/// `b'['`), returning the two numbers and the index just past the closing
/// `]`. Returns `None` when the text at `start` is not exactly such a token.
fn scan_progress_token(bytes: &[u8], start: usize) -> Option<(u32, u32, usize)> {
    let (done, mut i) = scan_u32(bytes, start + 1)?;
    if bytes.get(i) != Some(&b'/') {
        return None;
    }
    i += 1;
    let (total, next) = scan_u32(bytes, i)?;
    if bytes.get(next) != Some(&b']') {
        return None;
    }
    Some((done, total, next + 1))
}

/// Read the run of ASCII digits at `bytes[start..]` as a `u32`, returning the
/// value and the index of the first non-digit byte. Returns `None` when there
/// are no digits or the value overflows `u32`.
fn scan_u32(bytes: &[u8], start: usize) -> Option<(u32, usize)> {
    let mut value: u32 = 0;
    let mut i = start;
    let mut digits = 0;
    while let Some(&byte) = bytes.get(i) {
        if !byte.is_ascii_digit() {
            break;
        }
        value = value.checked_mul(10)?.checked_add(u32::from(byte - b'0'))?;
        i += 1;
        digits += 1;
    }
    (digits > 0).then_some((value, i))
}

/// Format a duration as a running timer: `MM:SS` below one hour and
/// `HH:MM:SS` at or above one hour, with two-digit fields. Sub-second
/// precision is truncated.
///
/// ```text
/// format_elapsed(Duration::ZERO)           == "00:00"
/// format_elapsed(Duration::from_secs(221))  == "03:41"
/// format_elapsed(Duration::from_secs(3599)) == "59:59"
/// format_elapsed(Duration::from_secs(3661)) == "01:01:01"
/// ```
pub fn format_elapsed(duration: Duration) -> String {
    let total_seconds = duration.as_secs();
    let hours = total_seconds / 3600;
    let minutes = (total_seconds % 3600) / 60;
    let seconds = total_seconds % 60;
    if hours > 0 {
        format!("{hours:02}:{minutes:02}:{seconds:02}")
    } else {
        format!("{minutes:02}:{seconds:02}")
    }
}

/// Severity of a log line, used to colour it in the logs drawer.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum LogSeverity {
    /// Contains an error keyword; rendered in the fault colour.
    Error,
    /// Contains a warning keyword; rendered in the amber colour.
    Warn,
    /// Contains a success keyword; rendered in the go colour.
    Success,
    /// Anything else; rendered in the default ink colour.
    Normal,
}

/// Classify a log line for the logs drawer.
///
/// Matching is case-insensitive substring containment, checked in order: a
/// line containing `error`, `fail` or `fatal` is [`LogSeverity::Error`];
/// otherwise a line containing `warn` is [`LogSeverity::Warn`]; otherwise a
/// line containing `ok`, `ready`, `reached`, `restored` or `exited cleanly`
/// is [`LogSeverity::Success`]; everything else is [`LogSeverity::Normal`].
/// Earlier categories win, so a line mentioning both `error` and `ok` is
/// `Error`. Because matching is by substring, inflections are caught too
/// (`fail` matches `failed`, `warn` matches `warning`), and so are matches
/// inside larger words — keep that in mind when writing log copy.
///
/// ```text
/// classify_log_line("FAILED: src/foo.c")         == LogSeverity::Error
/// classify_log_line("warn: low memory")          == LogSeverity::Warn
/// classify_log_line("loadvm: snapshot restored") == LogSeverity::Success
/// classify_log_line("gate: slot 1 acquired")     == LogSeverity::Normal
/// ```
pub fn classify_log_line(line: &str) -> LogSeverity {
    let lower = line.to_lowercase();
    if ERROR_PATTERNS
        .iter()
        .any(|pattern| lower.contains(*pattern))
    {
        LogSeverity::Error
    } else if WARN_PATTERNS.iter().any(|pattern| lower.contains(*pattern)) {
        LogSeverity::Warn
    } else if SUCCESS_PATTERNS
        .iter()
        .any(|pattern| lower.contains(*pattern))
    {
        LogSeverity::Success
    } else {
        LogSeverity::Normal
    }
}

/// Shorten a `setup::validate_assets` issue string for the setup report.
///
/// The short form applies only when all of these hold: the issue starts with
/// a known prefix (currently `"missing unpacked rootfs file: "`), `rootfs_dir`
/// is `Some` and non-empty, and the path in the issue lies under `rootfs_dir`
/// (compared per path component). The result is then that path relative to
/// `rootfs_dir`, e.g. `lib/libdl.so.2`. In every other case — unknown prefix,
/// no `rootfs_dir`, path outside `rootfs_dir`, or the path equal to
/// `rootfs_dir` itself — the original issue text is returned, trimmed of
/// surrounding whitespace.
///
/// ```text
/// shorten_setup_issue("missing unpacked rootfs file: /r/lib/libdl.so.2", Some(/r))
///     == "lib/libdl.so.2"
/// shorten_setup_issue("missing Pixel artwork: provide ui-pixel-hd.tar.gz", None)
///     == "missing Pixel artwork: provide ui-pixel-hd.tar.gz"
/// ```
pub fn shorten_setup_issue(issue: &str, rootfs_dir: Option<&Path>) -> String {
    let trimmed = issue.trim();
    let shortened = rootfs_dir
        .filter(|rootfs| !rootfs.as_os_str().is_empty())
        .and_then(|rootfs| {
            ROOTFS_ISSUE_PREFIXES.iter().find_map(|prefix| {
                let rest = trimmed.strip_prefix(*prefix)?;
                let relative = Path::new(rest).strip_prefix(rootfs).ok()?;
                if relative.as_os_str().is_empty() {
                    None
                } else {
                    Some(slash_string(relative))
                }
            })
        });
    shortened.unwrap_or_else(|| trimmed.to_string())
}

/// Replace a leading home directory in `path` with `~` for display.
///
/// When `home` is `Some`, non-empty, and a component-wise prefix of `path`,
/// the home prefix is replaced: an exact match becomes `~` and a longer path
/// becomes `~/…` with the remaining components joined by `/`. In every other
/// case `path` is returned unchanged. The comparison is per path component,
/// so `/Users/example2` does not match a home of `/Users/example`.
///
/// ```text
/// shorten_home_path("/Users/example/PSA-NAC-Assets", Some(/Users/example)) == "~/PSA-NAC-Assets"
/// shorten_home_path("/Users/example", Some(/Users/example))                == "~"
/// shorten_home_path("/etc/hosts", Some(/Users/example))                    == "/etc/hosts"
/// ```
pub fn shorten_home_path(path: &str, home: Option<&Path>) -> String {
    let Some(home) = home else {
        return path.to_string();
    };
    if home.as_os_str().is_empty() {
        return path.to_string();
    }
    match Path::new(path).strip_prefix(home) {
        Ok(relative) if relative.as_os_str().is_empty() => "~".to_string(),
        Ok(relative) => format!("~/{}", slash_string(relative)),
        Err(_) => path.to_string(),
    }
}

/// Summarise the last emulator exit for the display well's meta strip:
/// `None` (no run yet) becomes `"No runs yet"`, exit code `0` becomes
/// `"Exited cleanly"`, and any other code becomes `"Exited with code N"`.
pub fn format_exit_summary(exit_code: Option<i32>) -> String {
    match exit_code {
        None => "No runs yet".to_string(),
        Some(0) => "Exited cleanly".to_string(),
        Some(code) => format!("Exited with code {code}"),
    }
}

/// The single lock note shown under the option rows while the emulator is
/// running or QEMU is building, or `None` when the rows are interactive.
/// `running` wins when both flags are set.
pub fn options_lock_note(running: bool, building: bool) -> Option<&'static str> {
    if running {
        Some("Options are locked while running.")
    } else if building {
        Some("Options are locked while building.")
    } else {
        None
    }
}

/// Render a relative path with `/` separators on every platform, for display.
fn slash_string(path: &Path) -> String {
    path.components()
        .map(|component| component.as_os_str().to_string_lossy())
        .collect::<Vec<_>>()
        .join("/")
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::path::PathBuf;
    use std::time::Duration;

    #[test]
    fn parses_real_ninja_lines() {
        assert_eq!(
            parse_build_progress(
                "[1204/2071] Compiling C object libqemu-arm-softmmu.a.p/hw_arm_nac_w4.c.o"
            ),
            Some((1204, 2071))
        );
        assert_eq!(
            parse_build_progress("[1204/2071] hw/arm/nac_w4.c"),
            Some((1204, 2071))
        );
        assert_eq!(parse_build_progress("[1/2]"), Some((1, 2)));
        assert_eq!(parse_build_progress("[0/1] start"), Some((0, 1)));
        assert_eq!(parse_build_progress("[2071/2071] done"), Some((2071, 2071)));
    }

    #[test]
    fn returns_none_when_there_is_no_token() {
        for line in [
            "",
            "ninja: build stopped, subcommand failed.",
            "[FAILED] src/foo.c",
            "array[0] = 1",
            "[]",
            "[/]",
            "[1/]",
            "[/2]",
            "[1/2",
            "[1/2/3]",
            "[1 204/2071]",
        ] {
            assert_eq!(parse_build_progress(line), None, "{line:?}");
        }
    }

    #[test]
    fn last_token_wins_across_the_whole_input() {
        assert_eq!(parse_build_progress("[1/2] a [3/4] b"), Some((3, 4)));
        let tail = "[1201/2071] Compiling a.c\n[1204/2071] Compiling b.c\n";
        assert_eq!(parse_build_progress(tail), Some((1204, 2071)));
        let tail = "[10/20] Compiling a.c\r\nFAILED: b.c\r\nninja: build stopped\r\n";
        assert_eq!(parse_build_progress(tail), Some((10, 20)));
    }

    #[test]
    fn last_token_is_validated() {
        assert_eq!(parse_build_progress("[5/0]"), None);
        assert_eq!(parse_build_progress("[0/0]"), None);
        assert_eq!(parse_build_progress("[9/3]"), None);
        // An invalid last token yields None even when an earlier token was valid.
        assert_eq!(parse_build_progress("[1/2] a [5/3] b"), None);
        assert_eq!(parse_build_progress("[1/2] a [5/0] b"), None);
    }

    #[test]
    fn skips_tokens_that_overflow_u32() {
        assert_eq!(parse_build_progress("[99999999999/2]"), None);
        assert_eq!(
            parse_build_progress("[4294967295/4294967295]"),
            Some((u32::MAX, u32::MAX))
        );
        // The overflowing token is not a token, so the earlier one still counts.
        assert_eq!(parse_build_progress("[1/2] [99999999999/2]"), Some((1, 2)));
    }

    #[test]
    fn handles_attached_and_nested_brackets() {
        assert_eq!(parse_build_progress("[1/2]Compiling"), Some((1, 2)));
        assert_eq!(parse_build_progress("x[3/4]y"), Some((3, 4)));
        assert_eq!(parse_build_progress("[[1/2]]"), Some((1, 2)));
    }

    #[test]
    fn formats_sub_hour_durations_as_mm_ss() {
        assert_eq!(format_elapsed(Duration::ZERO), "00:00");
        assert_eq!(format_elapsed(Duration::from_secs(1)), "00:01");
        assert_eq!(format_elapsed(Duration::from_secs(59)), "00:59");
        assert_eq!(format_elapsed(Duration::from_secs(60)), "01:00");
        assert_eq!(format_elapsed(Duration::from_secs(221)), "03:41");
        assert_eq!(format_elapsed(Duration::from_secs(3599)), "59:59");
    }

    #[test]
    fn formats_hour_plus_durations_as_hh_mm_ss() {
        assert_eq!(format_elapsed(Duration::from_secs(3600)), "01:00:00");
        assert_eq!(format_elapsed(Duration::from_secs(3661)), "01:01:01");
        assert_eq!(format_elapsed(Duration::from_secs(35999)), "09:59:59");
        assert_eq!(format_elapsed(Duration::from_secs(360_000)), "100:00:00");
    }

    #[test]
    fn truncates_sub_second_precision() {
        assert_eq!(format_elapsed(Duration::from_millis(500)), "00:00");
        assert_eq!(format_elapsed(Duration::from_millis(61_500)), "01:01");
        assert_eq!(format_elapsed(Duration::from_millis(3_599_999)), "59:59");
    }

    #[test]
    fn classifies_error_keywords_case_insensitively() {
        for line in [
            "error: boom",
            "Error: boom",
            "ERROR boom",
            "FAILED: src/foo.c",
            "fail",
            "fatal: abort",
            "a Failure occurred",
            "2 errors, 1 warning",
        ] {
            assert_eq!(classify_log_line(line), LogSeverity::Error, "{line:?}");
        }
    }

    #[test]
    fn classifies_warn_keywords() {
        for line in ["warn: low memory", "WARNING: unused variable", "Warn"] {
            assert_eq!(classify_log_line(line), LogSeverity::Warn, "{line:?}");
        }
        // Warn beats Success when both appear.
        assert_eq!(classify_log_line("warn but ready"), LogSeverity::Warn);
    }

    #[test]
    fn classifies_success_keywords() {
        for line in [
            "ok",
            "OK",
            "build ok",
            "Ready to launch",
            "ui: HOME screen reached",
            "loadvm: HOME snapshot restored in 1.8 s",
            "Exited cleanly",
            "exited cleanly with code 0",
        ] {
            assert_eq!(classify_log_line(line), LogSeverity::Success, "{line:?}");
        }
    }

    #[test]
    fn error_beats_warn_and_success() {
        assert_eq!(classify_log_line("error but ok"), LogSeverity::Error);
        assert_eq!(classify_log_line("error and warn"), LogSeverity::Error);
        assert_eq!(
            classify_log_line("failed to reach ready state"),
            LogSeverity::Error
        );
    }

    #[test]
    fn classifies_other_lines_as_normal() {
        for line in [
            "",
            "   ",
            "gate: slot 1 acquired · snapshot=on",
            "vuc: CAN link up, BSI loop waiting",
            "run-native-qemu.sh --arch native --mem 2G",
            "[1204/2071] Compiling C object libqemu-arm-softmmu.a.p/hw_arm_nac_w4.c.o",
        ] {
            assert_eq!(classify_log_line(line), LogSeverity::Normal, "{line:?}");
        }
    }

    #[test]
    fn substring_matching_also_hits_inside_words() {
        // Documented consequence of substring matching (the design colours
        // lines "containing" a keyword): inflections and larger words match.
        assert_eq!(classify_log_line("all warnings cleared"), LogSeverity::Warn);
        assert_eq!(classify_log_line("token refreshed"), LogSeverity::Success);
    }

    #[test]
    fn shortens_rootfs_issues_to_relative_paths() {
        let rootfs = Path::new("/tmp/assets/firmware/w4/unpacked/rootfs-nand/ubifs-root");
        assert_eq!(
            shorten_setup_issue(
                "missing unpacked rootfs file: /tmp/assets/firmware/w4/unpacked/rootfs-nand/ubifs-root/lib/libdl.so.2",
                Some(rootfs)
            ),
            "lib/libdl.so.2"
        );
        assert_eq!(
            shorten_setup_issue(
                "missing unpacked rootfs file: /tmp/assets/firmware/w4/unpacked/rootfs-nand/ubifs-root/bin/busybox",
                Some(rootfs)
            ),
            "bin/busybox"
        );
        // Surrounding whitespace is trimmed before the prefix is matched.
        assert_eq!(
            shorten_setup_issue(
                "  missing unpacked rootfs file: /abs/rootfs/lib/x  ",
                Some(Path::new("/abs/rootfs"))
            ),
            "lib/x"
        );
    }

    #[test]
    fn shortens_every_rootfs_file_from_setup_rs() {
        // Mirrors setup.rs: format!("missing unpacked rootfs file: {}", path.display())
        // with path = rootfs.join(relative) for each ROOTFS_FILES entry.
        let rootfs = PathBuf::from(
            "/Users/example/PSA-NAC-Assets/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root",
        );
        for relative in [
            "bin/busybox",
            "lib/libc.so.6",
            "lib/libdl.so.2",
            "usr/lib/libdbus-1.so.3",
        ] {
            let issue = format!(
                "missing unpacked rootfs file: {}",
                rootfs.join(relative).display()
            );
            assert_eq!(shorten_setup_issue(&issue, Some(&rootfs)), relative);
        }
    }

    #[test]
    fn preserves_original_text_when_shortening_does_not_apply() {
        let rootfs = Path::new("/abs/rootfs");
        // Unknown prefix.
        assert_eq!(
            shorten_setup_issue(
                "missing or empty boot artifact: /abs/emulator/images/zImage",
                Some(rootfs)
            ),
            "missing or empty boot artifact: /abs/emulator/images/zImage"
        );
        // Known prefix but no rootfs_dir.
        assert_eq!(
            shorten_setup_issue(
                "missing unpacked rootfs file: /abs/rootfs/lib/libdl.so.2",
                None
            ),
            "missing unpacked rootfs file: /abs/rootfs/lib/libdl.so.2"
        );
        // Known prefix but the path is outside rootfs_dir.
        assert_eq!(
            shorten_setup_issue(
                "missing unpacked rootfs file: /elsewhere/libdl.so.2",
                Some(rootfs)
            ),
            "missing unpacked rootfs file: /elsewhere/libdl.so.2"
        );
        // Known prefix but the path equals rootfs_dir (empty remainder).
        assert_eq!(
            shorten_setup_issue("missing unpacked rootfs file: /abs/rootfs", Some(rootfs)),
            "missing unpacked rootfs file: /abs/rootfs"
        );
        // Component-wise comparison: /abs/rootfs2 is not under /abs/rootfs.
        assert_eq!(
            shorten_setup_issue(
                "missing unpacked rootfs file: /abs/rootfs2/lib/libdl.so.2",
                Some(rootfs)
            ),
            "missing unpacked rootfs file: /abs/rootfs2/lib/libdl.so.2"
        );
        // An empty rootfs_dir never shortens.
        assert_eq!(
            shorten_setup_issue(
                "missing unpacked rootfs file: /abs/rootfs/lib/libdl.so.2",
                Some(Path::new(""))
            ),
            "missing unpacked rootfs file: /abs/rootfs/lib/libdl.so.2"
        );
    }

    #[test]
    fn trims_surrounding_whitespace_of_preserved_issues() {
        assert_eq!(
            shorten_setup_issue(
                "  missing Pixel artwork: provide ui-pixel-hd.tar.gz  ",
                None
            ),
            "missing Pixel artwork: provide ui-pixel-hd.tar.gz"
        );
    }

    #[test]
    fn replaces_home_prefix_with_tilde() {
        let home = Path::new("/Users/example");
        assert_eq!(shorten_home_path("/Users/example", Some(home)), "~");
        assert_eq!(shorten_home_path("/Users/example/", Some(home)), "~");
        assert_eq!(
            shorten_home_path("/Users/example", Some(Path::new("/Users/example/"))),
            "~"
        );
        assert_eq!(
            shorten_home_path("/Users/example/PSA-NAC-Assets", Some(home)),
            "~/PSA-NAC-Assets"
        );
        assert_eq!(
            shorten_home_path(
                "/Users/example/.config/psa-nac-emulator/config.json",
                Some(home)
            ),
            "~/.config/psa-nac-emulator/config.json"
        );
    }

    #[test]
    fn leaves_other_paths_unchanged() {
        let home = Path::new("/Users/example");
        assert_eq!(
            shorten_home_path("/Users/example2/x", Some(home)),
            "/Users/example2/x"
        );
        assert_eq!(shorten_home_path("/etc/hosts", Some(home)), "/etc/hosts");
        assert_eq!(
            shorten_home_path("relative/path", Some(home)),
            "relative/path"
        );
        assert_eq!(
            shorten_home_path("/Users/example/x", None),
            "/Users/example/x"
        );
        assert_eq!(
            shorten_home_path("/Users/example/x", Some(Path::new(""))),
            "/Users/example/x"
        );
        assert_eq!(shorten_home_path("", Some(home)), "");
    }

    #[test]
    fn summarizes_last_exit() {
        assert_eq!(format_exit_summary(None), "No runs yet");
        assert_eq!(format_exit_summary(Some(0)), "Exited cleanly");
        assert_eq!(format_exit_summary(Some(1)), "Exited with code 1");
        assert_eq!(format_exit_summary(Some(-9)), "Exited with code -9");
    }

    #[test]
    fn lock_note_tracks_running_and_building() {
        assert_eq!(options_lock_note(false, false), None);
        assert_eq!(
            options_lock_note(true, false),
            Some("Options are locked while running.")
        );
        assert_eq!(
            options_lock_note(false, true),
            Some("Options are locked while building.")
        );
        // Running wins when both flags are set.
        assert_eq!(
            options_lock_note(true, true),
            Some("Options are locked while running.")
        );
    }
}
