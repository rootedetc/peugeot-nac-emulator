# SPDX-License-Identifier: GPL-3.0-or-later
"""Minimal dark PySide6 desktop launcher for the PSA NAC Wave 4 Emulator."""

from __future__ import annotations

from pathlib import Path
import os
import subprocess

from tools.qemu_manifest import warning as qemu_warning

from PySide6.QtCore import QProcess, QRectF, Qt, QThread, QUrl, Signal
from PySide6.QtGui import (
    QColor,
    QDesktopServices,
    QFont,
    QIcon,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
)
from PySide6.QtWidgets import (
    QApplication,
    QButtonGroup,
    QCheckBox,
    QDialog,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from launcher import (
    APP_SUBTITLE,
    APP_TITLE,
    GITHUB_URL,
    ISSUES_URL,
    __version__,
)
from launcher.config import (
    VALID_MEMORY_OPTIONS,
    LauncherConfig,
    load_config,
    reset_defaults,
    save_config,
)
from launcher.runner import (
    REPO_ROOT,
    SetupStatus,
    build_launch_command,
    build_qemu_command,
    detect_setup_status,
    list_guest_hooks,
)
from launcher.setup import (
    find_pipeline_script,
    find_prepare_binary,
    online_pipeline_command,
    parse_report,
    prepare_command,
    validate_assets,
)

DARK_STYLESHEET = """
QMainWindow, QDialog {
    background-color: #19191b;
    color: #f4f4f6;
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", "Inter", "Segoe UI", sans-serif;
    font-size: 13px;
}

QWidget {
    color: #f4f4f6;
}

QLabel#TitleLabel {
    font-size: 20px;
    font-weight: 700;
    color: #ffffff;
}

QLabel#SubtitleLabel {
    font-size: 13px;
    color: #9c9ca6;
}

QLabel#VersionBadge {
    background-color: #26262b;
    border: 1px solid #34343a;
    border-radius: 10px;
    padding: 2px 9px;
    font-size: 11px;
    font-weight: 600;
    color: #c9c9d1;
}

QLabel#ModePill {
    background-color: #222225;
    border: 1px solid #34343a;
    border-radius: 18px;
    padding: 0 16px;
    min-height: 36px;
    font-size: 13px;
    font-weight: 600;
    color: #e4e4ea;
}

QLabel#SectionHeader {
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.6px;
    color: #8e8e98;
    text-transform: uppercase;
}

QLabel#MutedLabel {
    color: #8e8e98;
    font-size: 12px;
}

QLabel#PathDisplay {
    color: #d4d4dc;
    font-size: 12px;
}

QFrame#Card {
    background-color: #222225;
    border: 1px solid #34343a;
    border-radius: 12px;
}

QPushButton {
    background-color: #26262a;
    border: 1px solid #34343a;
    border-radius: 8px;
    padding: 6px 12px;
    color: #f4f4f6;
    font-weight: 500;
}

QPushButton:hover {
    background-color: #2f2f35;
    border-color: #46464f;
}

QPushButton:pressed {
    background-color: #1f1f23;
}

QPushButton:disabled {
    color: #6c6c75;
    background-color: #202024;
    border-color: #2b2b30;
}

QPushButton#GearButton {
    background-color: #222225;
    border: 1px solid #34343a;
    border-radius: 10px;
    min-width: 34px;
    max-width: 34px;
    min-height: 34px;
    max-height: 34px;
    font-size: 16px;
    padding: 0;
}

QPushButton#GearButton:hover {
    background-color: #2d2d33;
    border-color: #4b4b55;
}

QPushButton#LaunchButton {
    background-color: #f2f2f4;
    border: 1px solid #d4d4d8;
    border-radius: 18px;
    min-height: 40px;
    padding: 0 24px;
    color: #141416;
    font-size: 14px;
    font-weight: 700;
}

QPushButton#LaunchButton:hover {
    background-color: #ffffff;
    border-color: #e4e4e7;
}

QPushButton#LaunchButton:pressed {
    background-color: #d8d8de;
    border-color: #bdbdc6;
}

QPushButton#LaunchButton[state="setup"] {
    background: #2b2b31;
    border: 1px solid #484852;
    color: #f4f4f6;
}

QPushButton#LaunchButton[state="setup"]:hover {
    background: #35353d;
    border-color: #5b5b67;
}

QPushButton#LaunchButton[state="running"] {
    background: #3a2328;
    border: 1px solid #783b45;
    color: #ffd5dc;
}

QPushButton#LinkButton {
    background: transparent;
    border: none;
    color: #9c9ca6;
    font-size: 12px;
    padding: 2px 6px;
}

QPushButton#LinkButton:hover {
    color: #ffffff;
}

QPushButton#SegmentedButton {
    background-color: #1c1c1f;
    border: 1px solid #34343a;
    border-radius: 14px;
    padding: 5px 14px;
    font-size: 12px;
    font-weight: 600;
    color: #a6a6b0;
}

QPushButton#SegmentedButton:checked {
    background-color: #ec6b86;
    border-color: #ec6b86;
    color: #ffffff;
}

QPushButton#SegmentedButton:hover:!checked {
    background-color: #28282d;
    color: #f4f4f6;
}

QLineEdit {
    background-color: #1b1b1e;
    border: 1px solid #34343a;
    border-radius: 8px;
    padding: 6px 10px;
    color: #f4f4f6;
    font-size: 12px;
}

QLineEdit:focus {
    border-color: #a1a1aa;
}

QCheckBox {
    spacing: 10px;
    font-size: 13px;
    color: #ededf2;
}

QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border-radius: 6px;
    border: 1px solid #46464f;
    background-color: #1c1c1f;
}

QCheckBox::indicator:hover {
    border-color: #d4d4d8;
}

QCheckBox::indicator:checked {
    background-color: #e4e4e7;
    border-color: #e4e4e7;
}

QTabWidget::pane {
    border: 1px solid #34343a;
    border-radius: 12px;
    background-color: #222225;
    top: -1px;
}

QTabBar::tab {
    background-color: transparent;
    color: #9c9ca6;
    padding: 8px 18px;
    margin-right: 4px;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    font-weight: 600;
}

QTabBar::tab:selected {
    background-color: #222225;
    color: #ffffff;
    border: 1px solid #34343a;
    border-bottom-color: #222225;
}

QPlainTextEdit {
    background-color: #141416;
    border: 1px solid #34343a;
    border-radius: 8px;
    color: #d7d7df;
    font-family: "SF Mono", "JetBrains Mono", Menlo, Consolas, monospace;
    font-size: 11px;
    padding: 8px;
}

QScrollArea {
    border: none;
    background: transparent;
}
"""


def create_app_icon_pixmap(size: int = 44) -> QPixmap:
    """Load the bundled monochrome NAC icon or draw a minimal graphite emblem."""
    icon_path = Path(__file__).resolve().parent.parent / "packaging" / "assets" / "icon.png"
    if icon_path.is_file():
        loaded = QPixmap(str(icon_path))
        if not loaded.isNull():
            return loaded.scaled(
                size,
                size,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )

    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.GlobalColor.transparent)

    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

    rect = QRectF(1.5, 1.5, size - 3.0, size - 3.0)
    bg_path = QPainterPath()
    bg_path.addRoundedRect(rect, size * 0.24, size * 0.24)
    painter.fillPath(bg_path, QColor("#2a2a2f"))

    # Subtle inner dark inset to give a cockpit display feel
    inner_rect = rect.adjusted(3.5, 3.5, -3.5, -3.5)
    inner_path = QPainterPath()
    inner_path.addRoundedRect(inner_rect, size * 0.16, size * 0.16)
    painter.fillPath(inner_path, QColor("#18181b"))

    # Crisp stylized waveform / NAC screen arc
    wave = QPainterPath()
    w = inner_rect.width()
    h = inner_rect.height()
    x0 = inner_rect.left()
    y0 = inner_rect.top()
    wave.moveTo(x0 + w * 0.16, y0 + h * 0.62)
    wave.cubicTo(
        x0 + w * 0.34,
        y0 + h * 0.20,
        x0 + w * 0.50,
        y0 + h * 0.86,
        x0 + w * 0.84,
        y0 + h * 0.36,
    )

    pen = QPen(QColor("#ffffff"))
    pen.setWidthF(max(2.2, size * 0.065))
    pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    painter.setPen(pen)
    painter.drawPath(wave)

    painter.end()
    return pixmap


class QemuBuildThread(QThread):
    """Run tools/build_qemu_native.sh in the background and stream output."""

    output_line = Signal(str)
    finished_build = Signal(int)

    def __init__(self, repo_root: Path, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._repo_root = repo_root
        self._proc: subprocess.Popen[str] | None = None

    def run(self) -> None:
        cmd = build_qemu_command()
        try:
            self._proc = subprocess.Popen(
                cmd,
                cwd=str(self._repo_root),
                env=dict(os.environ, QEMU_DEST=str(Path.home() / "nac-qemu-native")),
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
            )
            assert self._proc.stdout is not None
            for line in self._proc.stdout:
                self.output_line.emit(line.rstrip("\n"))
            rc = self._proc.wait()
        except OSError as exc:
            self.output_line.emit(f"Failed to start build: {exc}")
            rc = 1
        self.finished_build.emit(rc)

    def cancel(self) -> None:
        if self._proc is not None and self._proc.poll() is None:
            self._proc.terminate()


class QemuBuildDialog(QDialog):
    """Background QEMU build dialog with a collapsible build log."""

    build_succeeded = Signal()

    def __init__(self, repo_root: Path, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Build Native QEMU")
        self.setMinimumWidth(520)
        self._repo_root = repo_root
        self._thread: QemuBuildThread | None = None

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        self._status_label = QLabel("Building patched qemu-system-arm via tools/build_qemu_native.sh…")
        self._status_label.setWordWrap(True)
        layout.addWidget(self._status_label)

        self._toggle_log_btn = QPushButton("Show build log ▾")
        self._toggle_log_btn.setCheckable(True)
        self._toggle_log_btn.setChecked(False)
        self._toggle_log_btn.toggled.connect(self._on_toggle_log)
        layout.addWidget(self._toggle_log_btn, alignment=Qt.AlignmentFlag.AlignLeft)

        self._log_view = QPlainTextEdit()
        self._log_view.setReadOnly(True)
        self._log_view.setMinimumHeight(220)
        self._log_view.setVisible(False)
        layout.addWidget(self._log_view)

        btn_row = QHBoxLayout()
        btn_row.addStretch(1)
        self._close_btn = QPushButton("Cancel")
        self._close_btn.clicked.connect(self._on_close_clicked)
        btn_row.addWidget(self._close_btn)
        layout.addLayout(btn_row)

        self._start_build()

    def _on_toggle_log(self, checked: bool) -> None:
        self._log_view.setVisible(checked)
        self._toggle_log_btn.setText("Hide build log ▴" if checked else "Show build log ▾")
        self.adjustSize()

    def _start_build(self) -> None:
        self._thread = QemuBuildThread(self._repo_root, self)
        self._thread.output_line.connect(self._append_log)
        self._thread.finished_build.connect(self._on_build_finished)
        self._thread.start()

    def _append_log(self, line: str) -> None:
        self._log_view.appendPlainText(line)

    def _on_build_finished(self, rc: int) -> None:
        if rc == 0:
            self._status_label.setText("QEMU build completed successfully.")
            self._close_btn.setText("Done")
            self.build_succeeded.emit()
        else:
            self._status_label.setText(
                f"QEMU build exited with code {rc}. Expand the build log for details."
            )
            self._toggle_log_btn.setChecked(True)
            self._close_btn.setText("Close")

    def _on_close_clicked(self) -> None:
        if self._thread is not None and self._thread.isRunning():
            self._thread.cancel()
            self._thread.wait(2000)
        self.accept()


class AssetSetupThread(QThread):
    """Run the native authorized-input preparer without blocking the GUI."""

    finished_setup = Signal(int, str, str)

    def __init__(
        self,
        repo_root: Path,
        source: Path,
        output: Path,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._repo_root = repo_root
        self._source = source
        self._output = output
        self._proc: subprocess.Popen[str] | None = None

    def run(self) -> None:
        binary = find_prepare_binary(self._repo_root)
        if binary is None:
            self.finished_setup.emit(
                2,
                "",
                "The native setup helper is missing. Rebuild the launcher with "
                "cargo build --release --manifest-path launcher-rs/Cargo.toml.",
            )
            return
        command = prepare_command(binary, self._source, self._output, self._repo_root)
        try:
            self._proc = subprocess.Popen(
                command,
                cwd=str(self._repo_root),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
            stdout, stderr = self._proc.communicate()
            rc = self._proc.returncode
        except OSError as exc:
            stdout, stderr, rc = "", str(exc), 2
        self.finished_setup.emit(rc, stdout, stderr)

    def cancel(self) -> None:
        if self._proc is not None and self._proc.poll() is None:
            self._proc.terminate()


class OnlineSetupThread(QThread):
    """Run the online official-update pipeline without blocking the GUI."""

    finished_online = Signal(int, str, str)
    log_line = Signal(str)

    def __init__(
        self,
        repo_root: Path,
        output: Path,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._repo_root = repo_root
        self._output = output
        self._proc: subprocess.Popen[str] | None = None

    def run(self) -> None:
        script = find_pipeline_script(self._repo_root)
        if script is None:
            self.finished_online.emit(
                2,
                "",
                "tools/prepare_from_update.py was not found. Run the launcher from "
                "a source checkout, or use the CLI directly:\n"
                "  python3 tools/prepare_from_update.py all --output ~/PSA-NAC-Assets",
            )
            return
        base = script.parent.parent
        command = online_pipeline_command(script, base, self._output)
        try:
            self._proc = subprocess.Popen(
                command,
                cwd=str(self._repo_root),
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
            )
            assert self._proc.stdout is not None
            lines: list[str] = []
            for line in self._proc.stdout:
                line = line.rstrip("\n")
                lines.append(line)
                self.log_line.emit(line)
            self._proc.wait()
            rc = self._proc.returncode
            stdout = "\n".join(lines)
            stderr = ""
        except OSError as exc:
            stdout, stderr, rc = "", str(exc), 2
        self.finished_online.emit(rc, stdout, stderr)

    def cancel(self) -> None:
        if self._proc is not None and self._proc.poll() is None:
            self._proc.terminate()


class AssetSetupDialog(QDialog):
    """Guided source/output picker for the shared native asset preparer."""

    setup_succeeded = Signal(str)

    def __init__(
        self,
        repo_root: Path,
        source: str = "",
        output: str = "",
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("Guided Asset Setup")
        self.setMinimumSize(620, 560)
        self._repo_root = repo_root
        self._thread: AssetSetupThread | None = None
        self._online_thread: OnlineSetupThread | None = None

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 16)
        layout.setSpacing(10)
        explanation = QLabel(
            "Prepare from an authorized extracted Wave 4 tree or a prepared asset "
            "folder below, or download and prepare directly from the official "
            "public update using the online pipeline."
        )
        explanation.setWordWrap(True)
        layout.addWidget(explanation)

        self._source_edit = QLineEdit(source)
        self._output_edit = QLineEdit(
            output or str(Path.home() / "PSA-NAC-Assets")
        )
        for label, edit, title in (
            ("Authorized source", self._source_edit, "Select Authorized Source"),
            ("New output folder", self._output_edit, "Select New Output Folder"),
        ):
            row = QHBoxLayout()
            row.addWidget(QLabel(label), 1)
            row.addWidget(edit, 3)
            browse = QPushButton("Choose…")
            browse.clicked.connect(
                lambda _checked=False, e=edit, t=title: self._browse(e, t)
            )
            row.addWidget(browse)
            layout.addLayout(row)

        note = QLabel(
            "The output must be separate and empty. Source archives are staged "
            "first; a prepared source's emulator-rt is copied before app "
            "fallback. Missing runtime pieces are reported before Launch."
        )
        note.setWordWrap(True)
        note.setObjectName("MutedLabel")
        layout.addWidget(note)

        # --- Online official-update pipeline section ---
        online_label = QLabel("Online: download from the official update")
        online_label.setStyleSheet("font-weight: 600;")
        layout.addWidget(online_label)
        online_note = QLabel(
            "Downloads the official Wave 4 44.07.33.32 update tar (~6.3 GB) from "
            "the public Stellantis CDN, verifies its SHA-256, extracts it, "
            "decrypts the S/MIME SWL files with the public community WAVE4 key, "
            "unpacks the UBIFS rootfs, and prepares assets into the output "
            "folder above. Requires python3, openssl, curl, and ubi_reader "
            "(pip3 install ubi_reader). See docs/DUMP.md for the full guide."
        )
        online_note.setWordWrap(True)
        online_note.setObjectName("MutedLabel")
        layout.addWidget(online_note)
        self._online_btn = QPushButton("Download && prepare from official update")
        self._online_btn.clicked.connect(self._start_online)
        layout.addWidget(self._online_btn)

        self._status = QLabel("Choose the source and output folders.")
        self._status.setWordWrap(True)
        layout.addWidget(self._status)
        self._report = QPlainTextEdit()
        self._report.setReadOnly(True)
        self._report.setMinimumHeight(180)
        layout.addWidget(self._report, 1)

        buttons = QHBoxLayout()
        buttons.addStretch(1)
        self._prepare_btn = QPushButton("Prepare assets")
        self._prepare_btn.clicked.connect(self._start)
        buttons.addWidget(self._prepare_btn)
        self._close_btn = QPushButton("Cancel")
        self._close_btn.clicked.connect(self._close)
        buttons.addWidget(self._close_btn)
        layout.addLayout(buttons)

    def _browse(self, edit: QLineEdit, title: str) -> None:
        chosen = QFileDialog.getExistingDirectory(
            self, title, edit.text() or str(Path.home())
        )
        if chosen:
            edit.setText(chosen)

    def _start(self) -> None:
        source = self._source_edit.text().strip()
        output = self._output_edit.text().strip()
        if not source or not output:
            self._status.setText("Choose both source and output folders.")
            return
        self._prepare_btn.setEnabled(False)
        self._close_btn.setText("Cancel")
        self._status.setText(
            "Preparing assets… Large rootfs and UI copies can take several minutes."
        )
        self._report.clear()
        self._thread = AssetSetupThread(
            self._repo_root, Path(source).expanduser(), Path(output).expanduser(), self
        )
        self._thread.finished_setup.connect(self._finished)
        self._thread.start()

    def _finished(self, rc: int, stdout: str, stderr: str) -> None:
        self._prepare_btn.setEnabled(True)
        if stderr:
            self._report.setPlainText(stderr)
        try:
            report = parse_report(stdout) if stdout.strip() else None
        except (ValueError, TypeError) as exc:
            report = None
            self._report.setPlainText(f"{stderr}\n{stdout}\n{exc}".strip())
        if report is None:
            self._status.setText(f"Preparation failed (exit code {rc}).")
            if not stderr and not stdout:
                self._report.setPlainText("The setup helper returned no report.")
            self._close_btn.setText("Close")
            return

        validation = report["validation"]
        issues = validation.get("issues", [])
        warnings = validation.get("warnings", [])
        lines = [f"Output: {report.get('output', self._output_edit.text())}"]
        lines.extend(f"Missing: {issue}" for issue in issues)
        lines.extend(f"Note: {warning}" for warning in warnings)
        self._report.setPlainText("\n".join(lines))
        if rc == 0 and validation.get("ready") is True:
            output = str(report.get("output") or self._output_edit.text())
            self._status.setText("Assets validated and ready to launch.")
            self.setup_succeeded.emit(output)
            self.accept()
            return
        self._status.setText(
            "Preparation finished, but the asset set is not ready. "
            "Review the missing items above."
        )
        self._close_btn.setText("Close")

    def _close(self) -> None:
        if self._thread is not None and self._thread.isRunning():
            self._thread.cancel()
            self._thread.wait(2000)
        if self._online_thread is not None and self._online_thread.isRunning():
            self._online_thread.cancel()
            self._online_thread.wait(2000)
        self.accept()

    def _start_online(self) -> None:
        output = self._output_edit.text().strip()
        if not output:
            self._status.setText("Choose an output folder for the online pipeline.")
            return
        self._online_btn.setEnabled(False)
        self._prepare_btn.setEnabled(False)
        self._close_btn.setText("Cancel")
        self._status.setText(
            "Online pipeline running… The 6.3 GB download, decryption, and "
            "UBIFS unpack can take 30-60 minutes."
        )
        self._report.clear()
        self._online_thread = OnlineSetupThread(
            self._repo_root, Path(output).expanduser(), self
        )
        self._online_thread.log_line.connect(self._append_online_log)
        self._online_thread.finished_online.connect(self._finished_online)
        self._online_thread.start()

    def _append_online_log(self, line: str) -> None:
        self._report.appendPlainText(line)

    def _finished_online(self, rc: int, stdout: str, stderr: str) -> None:
        self._online_btn.setEnabled(True)
        self._prepare_btn.setEnabled(True)
        if rc == 0:
            output = self._output_edit.text().strip()
            report = validate_assets(Path(output).expanduser())
            lines = [f"Output: {output}"]
            lines.extend(f"Missing: {issue}" for issue in report.issues)
            lines.extend(f"Note: {warning}" for warning in report.warnings)
            self._report.setPlainText("\n".join(lines))
            if report.ready:
                self._status.setText("Assets validated and ready to launch.")
                self.setup_succeeded.emit(output)
                self.accept()
                return
            self._status.setText(
                "Pipeline finished, but the asset set is not ready. "
                "Review the missing items above."
            )
        else:
            detail = stderr or stdout or f"exit code {rc}"
            self._status.setText(f"Online pipeline failed (exit code {rc}).")
            self._report.setPlainText(detail[-4000:])
        self._close_btn.setText("Close")


class SettingsDialog(QDialog):
    """Two-tab Settings modal (General | Controls)."""

    settings_changed = Signal(LauncherConfig)

    def __init__(
        self,
        config: LauncherConfig,
        repo_root: Path,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("Settings")
        self.setMinimumSize(560, 560)
        self._config = config.normalized()
        self._repo_root = repo_root

        outer = QVBoxLayout(self)
        outer.setContentsMargins(20, 20, 20, 16)
        outer.setSpacing(14)

        tabs = QTabWidget()
        tabs.addTab(self._build_general_tab(), "General")
        tabs.addTab(self._build_controls_tab(), "Controls")
        outer.addWidget(tabs, 1)

        # Bottom bar: helper note + Set defaults + Done
        bottom = QHBoxLayout()
        note = QLabel("Saved to ~/.config/psa-nac-emulator/config.json")
        note.setObjectName("MutedLabel")
        bottom.addWidget(note)
        bottom.addStretch(1)

        defaults_btn = QPushButton("Set defaults")
        defaults_btn.clicked.connect(self._on_reset_defaults)
        bottom.addWidget(defaults_btn)

        done_btn = QPushButton("Done")
        done_btn.clicked.connect(self.accept)
        bottom.addWidget(done_btn)

        outer.addLayout(bottom)

        self._load_into_widgets()

    def _build_general_tab(self) -> QWidget:
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(16)

        # Launch options checkboxes
        opts_header = QLabel("LAUNCH OPTIONS")
        opts_header.setObjectName("SectionHeader")
        layout.addWidget(opts_header)

        self._cb_audio_live = QCheckBox("Live audio (--audio-live)")
        self._cb_light_mode = QCheckBox("Light mode (--light)")
        self._cb_fit_screen = QCheckBox("Fit to screen (--scale 2)")
        self._cb_headless = QCheckBox("Headless console (--headless)")

        for cb in (
            self._cb_audio_live,
            self._cb_light_mode,
            self._cb_fit_screen,
            self._cb_headless,
        ):
            cb.toggled.connect(self._sync_from_widgets)
            layout.addWidget(cb)

        # Paths section
        paths_header = QLabel("PATHS")
        paths_header.setObjectName("SectionHeader")
        layout.addWidget(paths_header)

        self._fw_edit = self._add_path_row(
            layout,
            "Firmware / Assets directory",
            "Change…",
            self._pick_firmware_dir,
        )
        self._usb_edit = self._add_path_row(
            layout,
            "USB MP3 folder",
            "Select…",
            self._pick_usb_dir,
        )
        self._nav_edit = self._add_path_row(
            layout,
            "Navigation map image",
            "Select…",
            self._pick_nav_map,
        )
        self._snap_edit = self._add_path_row(
            layout,
            "Snapshot folder",
            "Select…",
            self._pick_snapshot_dir,
        )

        # Snapshot mode toggle (Off | Save | Load)
        snap_mode_row = QHBoxLayout()
        snap_mode_lbl = QLabel("Snapshot mode")
        snap_mode_lbl.setObjectName("MutedLabel")
        snap_mode_row.addWidget(snap_mode_lbl)
        snap_mode_row.addStretch(1)

        self._snap_group = QButtonGroup(self)
        self._snap_group.setExclusive(True)
        self._snap_buttons: dict[str, QPushButton] = {}
        for key, label in (("off", "Off"), ("save", "Save"), ("load", "Load")):
            btn = QPushButton(label)
            btn.setObjectName("SegmentedButton")
            btn.setCheckable(True)
            btn.clicked.connect(self._sync_from_widgets)
            self._snap_group.addButton(btn)
            self._snap_buttons[key] = btn
            snap_mode_row.addWidget(btn)
        layout.addLayout(snap_mode_row)

        # QEMU section
        qemu_header = QLabel("QEMU")
        qemu_header.setObjectName("SectionHeader")
        layout.addWidget(qemu_header)

        qemu_row = QHBoxLayout()
        self._qemu_path_label = QLabel()
        self._qemu_path_label.setObjectName("PathDisplay")
        self._qemu_path_label.setWordWrap(True)
        qemu_row.addWidget(self._qemu_path_label, 1)

        self._build_qemu_btn = QPushButton("Build QEMU")
        self._build_qemu_btn.clicked.connect(self._on_build_qemu)
        qemu_row.addWidget(self._build_qemu_btn)
        layout.addLayout(qemu_row)

        # Memory selector (1G | 2G | 4G)
        mem_header = QLabel("MEMORY")
        mem_header.setObjectName("SectionHeader")
        layout.addWidget(mem_header)

        mem_row = QHBoxLayout()
        self._mem_group = QButtonGroup(self)
        self._mem_group.setExclusive(True)
        self._mem_buttons: dict[str, QPushButton] = {}
        for mem in VALID_MEMORY_OPTIONS:
            btn = QPushButton(mem)
            btn.setObjectName("SegmentedButton")
            btn.setCheckable(True)
            btn.clicked.connect(self._sync_from_widgets)
            self._mem_group.addButton(btn)
            self._mem_buttons[mem] = btn
            mem_row.addWidget(btn)
        mem_row.addStretch(1)
        layout.addLayout(mem_row)

        layout.addStretch(1)
        scroll.setWidget(content)
        return scroll

    def _build_controls_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(12)

        sections = [
            (
                "Touch & Display",
                "Click and drag inside the QEMU window to interact with the 1920×720 "
                "NAC capacitive touchscreen. Enable 'Fit to screen (--scale 2)' to "
                "fit the panel to smaller laptop displays.",
            ),
            (
                "Quick Buttons & Virtual Car",
                "Hardware piano keys (Audio, Nav, Climate, Apps, Phone, Vehicle) can be "
                "triggered via tools/nac_quick_buttons.py while the emulator is running.",
            ),
            (
                "Snapshots",
                "Select a Snapshot folder and set Snapshot mode to 'Save' to start a "
                "snapshot-capable session, then switch to 'Load' to resume instantly.",
            ),
            (
                "Guest Hooks",
                "Place opt-in *.sh scripts in your Guest Hooks folder. They are staged "
                "RAM-only after REPORT_DONE via --guest-hook without modifying firmware.",
            ),
        ]

        for title, body in sections:
            card = QFrame()
            card.setObjectName("Card")
            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(14, 12, 14, 12)
            card_layout.setSpacing(4)

            t_lbl = QLabel(title)
            t_lbl.setStyleSheet("font-weight: 600; color: #ffffff;")
            b_lbl = QLabel(body)
            b_lbl.setObjectName("MutedLabel")
            b_lbl.setWordWrap(True)

            card_layout.addWidget(t_lbl)
            card_layout.addWidget(b_lbl)
            layout.addWidget(card)

        layout.addStretch(1)
        return widget

    def _add_path_row(
        self,
        parent_layout: QVBoxLayout,
        label_text: str,
        button_text: str,
        callback,
    ) -> QLineEdit:
        container = QVBoxLayout()
        container.setSpacing(4)

        lbl = QLabel(label_text)
        lbl.setObjectName("MutedLabel")
        container.addWidget(lbl)

        row = QHBoxLayout()
        edit = QLineEdit()
        edit.setPlaceholderText("Not configured")
        edit.editingFinished.connect(self._sync_from_widgets)
        row.addWidget(edit, 1)

        btn = QPushButton(button_text)
        btn.clicked.connect(callback)
        row.addWidget(btn)

        container.addLayout(row)
        parent_layout.addLayout(container)
        return edit

    def _load_into_widgets(self) -> None:
        self._cb_audio_live.blockSignals(True)
        self._cb_light_mode.blockSignals(True)
        self._cb_fit_screen.blockSignals(True)
        self._cb_headless.blockSignals(True)

        self._cb_audio_live.setChecked(self._config.audio_live)
        self._cb_light_mode.setChecked(self._config.light_mode)
        self._cb_fit_screen.setChecked(self._config.fit_to_screen)
        self._cb_headless.setChecked(self._config.headless)

        self._cb_audio_live.blockSignals(False)
        self._cb_light_mode.blockSignals(False)
        self._cb_fit_screen.blockSignals(False)
        self._cb_headless.blockSignals(False)

        self._fw_edit.setText(self._config.firmware_dir)
        self._usb_edit.setText(self._config.usb_mp3_dir)
        self._nav_edit.setText(self._config.nav_map_img)
        self._snap_edit.setText(self._config.snapshot_dir)

        snap_btn = self._snap_buttons.get(self._config.snapshot_mode, self._snap_buttons["off"])
        snap_btn.setChecked(True)

        mem_btn = self._mem_buttons.get(self._config.memory, self._mem_buttons["2G"])
        mem_btn.setChecked(True)

        self._refresh_qemu_status()

    def _refresh_qemu_status(self) -> None:
        status = detect_setup_status(self._config, repo_root=self._repo_root)
        if status.qemu_path is not None:
            self._qemu_path_label.setText(str(status.qemu_path))
        else:
            self._qemu_path_label.setText(
                "Not detected (expected ~/nac-qemu-native/qemu-system-arm)"
            )

    def _sync_from_widgets(self) -> None:
        snap_mode = "off"
        for key, btn in self._snap_buttons.items():
            if btn.isChecked():
                snap_mode = key
                break

        memory = "2G"
        for key, btn in self._mem_buttons.items():
            if btn.isChecked():
                memory = key
                break

        self._config = LauncherConfig(
            firmware_dir=self._fw_edit.text().strip(),
            usb_mp3_dir=self._usb_edit.text().strip(),
            nav_map_img=self._nav_edit.text().strip(),
            snapshot_dir=self._snap_edit.text().strip(),
            snapshot_mode=snap_mode,
            guest_hook_dir=self._config.guest_hook_dir,
            qemu_bin=self._config.qemu_bin,
            audio_live=self._cb_audio_live.isChecked(),
            light_mode=self._cb_light_mode.isChecked(),
            fit_to_screen=self._cb_fit_screen.isChecked(),
            headless=self._cb_headless.isChecked(),
            memory=memory,
        ).normalized()

        save_config(self._config)
        self.settings_changed.emit(self._config)

    def _pick_firmware_dir(self) -> None:
        chosen = QFileDialog.getExistingDirectory(
            self, "Select Firmware / Assets Directory", self._fw_edit.text() or str(Path.home())
        )
        if chosen:
            self._fw_edit.setText(chosen)
            self._sync_from_widgets()

    def _pick_usb_dir(self) -> None:
        chosen = QFileDialog.getExistingDirectory(
            self, "Select USB MP3 Folder", self._usb_edit.text() or str(Path.home())
        )
        if chosen:
            self._usb_edit.setText(chosen)
            self._sync_from_widgets()

    def _pick_nav_map(self) -> None:
        chosen, _ = QFileDialog.getOpenFileName(
            self, "Select Navigation Map Image", self._nav_edit.text() or str(Path.home())
        )
        if chosen:
            self._nav_edit.setText(chosen)
            self._sync_from_widgets()

    def _pick_snapshot_dir(self) -> None:
        chosen = QFileDialog.getExistingDirectory(
            self, "Select Snapshot Folder", self._snap_edit.text() or str(Path.home())
        )
        if chosen:
            self._snap_edit.setText(chosen)
            if self._snap_buttons["off"].isChecked():
                self._snap_buttons["load"].setChecked(True)
            self._sync_from_widgets()

    def _on_build_qemu(self) -> None:
        dlg = QemuBuildDialog(self._repo_root, self)
        dlg.build_succeeded.connect(self._on_qemu_built)
        dlg.exec()

    def _on_qemu_built(self) -> None:
        self._refresh_qemu_status()
        self.settings_changed.emit(self._config)

    def _on_reset_defaults(self) -> None:
        self._config = reset_defaults()
        save_config(self._config)
        self._load_into_widgets()
        self.settings_changed.emit(self._config)


class MainWindow(QMainWindow):
    """Centered minimal dark launcher window."""

    def __init__(self, repo_root: Path | None = None) -> None:
        super().__init__()
        self._repo_root = repo_root or REPO_ROOT
        self._config = load_config()
        self._status: SetupStatus = detect_setup_status(
            self._config, repo_root=self._repo_root
        )
        self._process: QProcess | None = None

        self.setWindowTitle(APP_TITLE)
        self.setMinimumSize(520, 480)
        self.resize(560, 520)

        icon_pixmap = create_app_icon_pixmap(48)
        self.setWindowIcon(QIcon(icon_pixmap))

        central = QWidget()
        self.setCentralWidget(central)

        outer = QVBoxLayout(central)
        outer.setContentsMargins(32, 28, 32, 20)
        outer.setSpacing(0)

        # Centered column container
        column = QWidget()
        column.setMaximumWidth(480)
        col_layout = QVBoxLayout(column)
        col_layout.setContentsMargins(0, 0, 0, 0)
        col_layout.setSpacing(18)

        # Header row: icon + title + version badge + settings gear
        header = QHBoxLayout()
        header.setSpacing(12)

        icon_lbl = QLabel()
        icon_lbl.setPixmap(create_app_icon_pixmap(42))
        icon_lbl.setFixedSize(42, 42)
        header.addWidget(icon_lbl)

        title_lbl = QLabel(APP_TITLE)
        title_lbl.setObjectName("TitleLabel")
        header.addWidget(title_lbl)

        ver_badge = QLabel(f"v{__version__}")
        ver_badge.setObjectName("VersionBadge")
        header.addWidget(ver_badge)

        header.addStretch(1)

        gear_btn = QPushButton("⚙")
        gear_btn.setObjectName("GearButton")
        gear_btn.setToolTip("Settings")
        gear_btn.clicked.connect(self._open_settings)
        header.addWidget(gear_btn)

        col_layout.addLayout(header)

        # Subtitle
        subtitle = QLabel(APP_SUBTITLE)
        subtitle.setObjectName("SubtitleLabel")
        col_layout.addWidget(subtitle)

        # Action row: Mode pill + big gradient Launch button
        action_row = QHBoxLayout()
        action_row.setSpacing(10)

        self._mode_pill = QLabel()
        self._mode_pill.setObjectName("ModePill")
        self._mode_pill.setAlignment(Qt.AlignmentFlag.AlignCenter)
        action_row.addWidget(self._mode_pill)

        self._launch_btn = QPushButton()
        self._launch_btn.setObjectName("LaunchButton")
        self._launch_btn.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed
        )
        self._launch_btn.clicked.connect(self._on_primary_action)
        action_row.addWidget(self._launch_btn, 1)

        col_layout.addLayout(action_row)

        # Firmware row
        fw_card = QFrame()
        fw_card.setObjectName("Card")
        fw_layout = QHBoxLayout(fw_card)
        fw_layout.setContentsMargins(14, 12, 14, 12)
        fw_layout.setSpacing(10)

        fw_text_col = QVBoxLayout()
        fw_text_col.setSpacing(2)
        fw_title = QLabel("Firmware")
        fw_title.setStyleSheet("font-weight: 600; color: #ffffff;")
        self._fw_path_lbl = QLabel()
        self._fw_path_lbl.setObjectName("MutedLabel")
        self._fw_path_lbl.setWordWrap(True)
        fw_text_col.addWidget(fw_title)
        fw_text_col.addWidget(self._fw_path_lbl)
        fw_layout.addLayout(fw_text_col, 1)

        fw_btn = QPushButton("+ Select firmware")
        fw_btn.clicked.connect(self._select_firmware)
        fw_layout.addWidget(fw_btn)
        prepare_btn = QPushButton("Prepare assets")
        prepare_btn.clicked.connect(self._open_asset_setup)
        fw_layout.addWidget(prepare_btn)

        col_layout.addWidget(fw_card)

        # Mods / Guest Hooks card
        hooks_card = QFrame()
        hooks_card.setObjectName("Card")
        hooks_layout = QVBoxLayout(hooks_card)
        hooks_layout.setContentsMargins(14, 12, 14, 14)
        hooks_layout.setSpacing(10)

        hooks_header = QHBoxLayout()
        hooks_title = QLabel("Mods / Guest Hooks")
        hooks_title.setStyleSheet("font-weight: 600; color: #ffffff;")
        hooks_header.addWidget(hooks_title)
        hooks_header.addStretch(1)

        self._clear_hook_btn = QPushButton("Clear")
        self._clear_hook_btn.clicked.connect(self._clear_guest_hook)
        self._clear_hook_btn.setVisible(False)
        hooks_header.addWidget(self._clear_hook_btn)

        add_hook_btn = QPushButton("+ Add hook")
        add_hook_btn.clicked.connect(self._select_guest_hook)
        hooks_header.addWidget(add_hook_btn)
        hooks_layout.addLayout(hooks_header)

        self._hooks_body_lbl = QLabel("No hooks installed")
        self._hooks_body_lbl.setObjectName("MutedLabel")
        self._hooks_body_lbl.setWordWrap(True)
        hooks_layout.addWidget(self._hooks_body_lbl)

        col_layout.addWidget(hooks_card)

        # Status line (subtle)
        self._status_lbl = QLabel("")
        self._status_lbl.setObjectName("MutedLabel")
        self._status_lbl.setWordWrap(True)
        col_layout.addWidget(self._status_lbl)

        col_layout.addStretch(1)

        # Footer links
        footer = QHBoxLayout()
        footer.addStretch(1)

        gh_btn = QPushButton("GitHub ↗")
        gh_btn.setObjectName("LinkButton")
        gh_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        gh_btn.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(GITHUB_URL)))
        footer.addWidget(gh_btn)

        issue_btn = QPushButton("Report an issue ↗")
        issue_btn.setObjectName("LinkButton")
        issue_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        issue_btn.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(ISSUES_URL)))
        footer.addWidget(issue_btn)

        footer.addStretch(1)
        col_layout.addLayout(footer)

        # Center the column horizontally
        center_row = QHBoxLayout()
        center_row.addStretch(1)
        center_row.addWidget(column, 1)
        center_row.addStretch(1)
        outer.addLayout(center_row, 1)

        self._refresh_ui()

    def _refresh_ui(self) -> None:
        self._status = detect_setup_status(self._config, repo_root=self._repo_root)
        self._mode_pill.setText(self._status.mode_label)

        running = (
            self._process is not None
            and self._process.state() != QProcess.ProcessState.NotRunning
        )
        if running:
            self._launch_btn.setText("■  Stop Emulator")
            self._launch_btn.setProperty("state", "running")
        elif self._status.action_state == "ready":
            self._launch_btn.setText(self._status.action_label)
            self._launch_btn.setProperty("state", "ready")
        else:
            self._launch_btn.setText(self._status.action_label)
            self._launch_btn.setProperty("state", "setup")

        self._launch_btn.style().unpolish(self._launch_btn)
        self._launch_btn.style().polish(self._launch_btn)

        if self._status.firmware_path is not None:
            self._fw_path_lbl.setText(str(self._status.firmware_path))
        else:
            self._fw_path_lbl.setText("No firmware folder selected")
        if not self._status.firmware_ready and self._status.firmware_issues:
            self._status_lbl.setText(
                f"Setup needed: {self._status.firmware_issues[0]}"
            )
        elif self._status_lbl.text().startswith("Setup needed:"):
            self._status_lbl.clear()

        hook_dir = self._config.guest_hook_dir
        if hook_dir:
            hooks = list_guest_hooks(hook_dir)
            self._clear_hook_btn.setVisible(True)
            if hooks:
                self._hooks_body_lbl.setText(
                    f"{hook_dir}\nHooks: {', '.join(hooks)}"
                )
            else:
                self._hooks_body_lbl.setText(
                    f"{hook_dir}\nNo *.sh hook scripts found in folder"
                )
        else:
            self._clear_hook_btn.setVisible(False)
            self._hooks_body_lbl.setText("No hooks installed")

    def _on_primary_action(self) -> None:
        if (
            self._process is not None
            and self._process.state() != QProcess.ProcessState.NotRunning
        ):
            self._process.terminate()
            self._status_lbl.setText("Stopping emulator…")
            return

        if self._status.action_state == "ready":
            self._launch_emulator()
        elif self._status.action_state == "missing_qemu":
            dlg = QemuBuildDialog(self._repo_root, self)
            dlg.build_succeeded.connect(self._refresh_ui)
            dlg.exec()
        elif self._status.action_state in ("missing_firmware", "setup_required"):
            self._open_asset_setup()
        else:
            self._open_settings()

    def _use_new_qemu(self) -> None:
        self._config.qemu_bin = str(Path.home() / "nac-qemu-native/qemu-system-arm")
        save_config(self._config)
        self._refresh_ui()

    def _launch_emulator(self) -> None:
        self._refresh_ui()
        binary = self._status.qemu_path
        if binary is None:
            return
        reason = qemu_warning(self._repo_root / "tools", binary)
        if reason:
            box = QMessageBox(self)
            box.setWindowTitle("Rebuild QEMU?")
            box.setIcon(QMessageBox.Icon.Warning)
            box.setText(reason)
            box.setInformativeText(
                f"{binary}\n\nRebuild with this app’s patches and use the new build from ~/nac-qemu-native?"
            )
            rebuild = box.addButton("Rebuild QEMU", QMessageBox.ButtonRole.AcceptRole)
            box.addButton(QMessageBox.StandardButton.Cancel)
            box.exec()
            if box.clickedButton() == rebuild:
                dlg = QemuBuildDialog(self._repo_root, self)
                dlg.build_succeeded.connect(self._use_new_qemu)
                dlg.exec()
            return
        argv, env_dict = build_launch_command(self._config)
        env_dict.update(NAC_QEMU=str(binary), NAC_VUC_QEMU=str(binary))
        proc = QProcess(self)
        proc.setWorkingDirectory(str(self._repo_root))

        qenv = proc.processEnvironment()
        for k, v in env_dict.items():
            qenv.insert(k, v)
        proc.setProcessEnvironment(qenv)

        proc.finished.connect(self._on_process_finished)
        proc.errorOccurred.connect(self._on_process_error)
        proc.start(argv[0], argv[1:])

        self._process = proc
        self._status_lbl.setText("Emulator running…")
        self._refresh_ui()

    def _on_process_finished(self, exit_code: int, _exit_status) -> None:
        if exit_code == 0:
            self._status_lbl.setText("Emulator exited cleanly.")
        else:
            self._status_lbl.setText(f"Emulator exited with code {exit_code}.")
        self._refresh_ui()

    def _on_process_error(self, error) -> None:
        QMessageBox.warning(
            self,
            "Launch Error",
            f"Could not start the emulator process ({error}).",
        )
        self._refresh_ui()

    def _open_asset_setup(self) -> None:
        dialog = AssetSetupDialog(
            self._repo_root,
            source=self._config.firmware_dir,
            parent=self,
        )
        dialog.setup_succeeded.connect(self._on_assets_ready)
        dialog.exec()
        self._refresh_ui()

    def _on_assets_ready(self, output: str) -> None:
        self._config.firmware_dir = output
        save_config(self._config)
        self._refresh_ui()

    def _select_firmware(self) -> None:
        chosen = QFileDialog.getExistingDirectory(
            self,
            "Select Firmware / Assets Directory",
            self._config.firmware_dir or str(Path.home()),
        )
        if chosen:
            self._config.firmware_dir = chosen
            save_config(self._config)
            self._refresh_ui()

    def _select_guest_hook(self) -> None:
        chosen = QFileDialog.getExistingDirectory(
            self,
            "Select Guest Hooks Directory (*.sh)",
            self._config.guest_hook_dir or str(Path.home()),
        )
        if chosen:
            self._config.guest_hook_dir = chosen
            save_config(self._config)
            self._refresh_ui()

    def _clear_guest_hook(self) -> None:
        self._config.guest_hook_dir = ""
        save_config(self._config)
        self._refresh_ui()

    def _open_settings(self) -> None:
        dlg = SettingsDialog(self._config, self._repo_root, self)
        dlg.settings_changed.connect(self._on_settings_changed)
        dlg.exec()
        self._refresh_ui()

    def _on_settings_changed(self, cfg: LauncherConfig) -> None:
        self._config = cfg
        self._refresh_ui()


def run_app(argv: list[str] | None = None) -> int:
    """Create and run the Qt application."""
    app = QApplication(argv if argv is not None else [])
    app.setApplicationName(APP_TITLE)
    app.setApplicationVersion(__version__)
    app.setStyleSheet(DARK_STYLESHEET)

    font = QFont()
    font.setPointSize(13)
    app.setFont(font)

    win = MainWindow()
    win.show()
    return app.exec()
