"""Qt Quick presentation of the existing launcher workflow."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import re
import sys

from PySide6.QtCore import QBuffer, QIODevice, QObject, Property, QEventLoop, QSize, Qt, QTimer, QUrl, Signal, Slot
from PySide6.QtGui import QDesktopServices, QFontDatabase, QIcon, QImage
from PySide6.QtQuick import QQuickImageProvider
from PySide6.QtQuickWidgets import QQuickWidget
from PySide6.QtWidgets import QApplication

from . import __version__
from .branding import ICON_FILENAME
from .common import LauncherError, app_lock, atomic_bytes, atomic_json, inside, read_json
from .ui import ASSETS, REFRESH_OPERATIONS, MainWindow, NotesDocument, app_icon


def _shortcut_icon(executable, root, app_id):
    """Copy the verified PE's icon into the stable per-user shortcut directory."""
    if sys.platform != "win32":
        return None
    import ctypes
    from ctypes import wintypes

    extract = ctypes.WinDLL("shell32").ExtractIconExW
    extract.argtypes = (wintypes.LPCWSTR, ctypes.c_int, ctypes.POINTER(wintypes.HICON),
                        ctypes.POINTER(wintypes.HICON), wintypes.UINT)
    extract.restype = wintypes.UINT
    handle = wintypes.HICON()
    if extract(str(executable), 0, ctypes.byref(handle), None, 1) != 1 or not handle:
        return None
    try:
        image = QImage.fromHICON(handle.value)
        buffer = QBuffer()
        if image.isNull() or not buffer.open(QIODevice.OpenModeFlag.WriteOnly) or not image.save(buffer, "ICO"):
            return None
        data = bytes(buffer.data())
        path = inside(root, f"shortcut-icons/{app_id}-{sha256(data).hexdigest()}.ico")
        if not path.is_file() or path.read_bytes() != data:
            atomic_bytes(path, data)
        return path
    finally:
        destroy = ctypes.WinDLL("user32").DestroyIcon
        destroy.argtypes = (wintypes.HICON,)
        destroy(handle)


def _set_windows_caption(hwnd, dark):
    """Apply Windows SDK DWM attributes to the existing native frame."""
    import ctypes
    from ctypes import wintypes

    # DWMWINDOWATTRIBUTE in dwmapi.h. Probe HRESULTs on the running OS.
    immersive_dark_mode, caption_color, text_color = 20, 35, 36
    default_color = 0xFFFFFFFF
    try:
        set_attribute = ctypes.WinDLL("dwmapi").DwmSetWindowAttribute
        set_attribute.argtypes = (wintypes.HWND, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD)
        set_attribute.restype = wintypes.LONG
    except (OSError, AttributeError):
        return

    def apply(attribute, value):
        return set_attribute(hwnd, attribute, ctypes.byref(value), ctypes.sizeof(value)) == 0

    def colorref(red, green, blue):
        return wintypes.DWORD(red | green << 8 | blue << 16)

    # Match Launcher.qml's dark header and text. The light theme restores OS colors.
    caption = colorref(0x1B, 0x1E, 0x2B) if dark else wintypes.DWORD(default_color)
    text = colorref(0xF5, 0xF3, 0xFF) if dark else wintypes.DWORD(default_color)
    if not apply(caption_color, caption):
        return
    if not apply(text_color, text):
        apply(caption_color, wintypes.DWORD(default_color))
        return
    apply(immersive_dark_mode, wintypes.BOOL(dark))


class Field:
    """Presentation-only port for the shared workflow's labels and actions."""
    def __init__(self, notify, text="", visible=True):
        self.notify = notify
        self.data = {"text": text, "visible": visible, "enabled": True, "tip": "", "value": 0}

    def _set(self, key, value):
        if self.data[key] != value:
            self.data[key] = value
            self.notify()

    def setText(self, value):
        self._set("text", value)

    def text(self):
        return self.data["text"]

    def setVisible(self, visible):
        self._set("visible", visible)

    def isVisible(self):
        return self.data["visible"]

    def hide(self):
        self.setVisible(False)

    def show(self):
        self.setVisible(True)

    def setEnabled(self, enabled):
        self._set("enabled", enabled)

    def setToolTip(self, text):
        self._set("tip", text)

    def toolTip(self):
        return self.data["tip"]

    def setValue(self, value):
        self._set("value", value)

    def show_notes(self, text):
        if text == getattr(self, "_notes_source", None):
            return
        self._notes_source = text
        self.groups, plain = release_note_groups(text)
        self.setText(plain)
        self.notify()


NOTE_ICONS = {
    "디자인": "palette", "신규 기능": "sparkles", "정확도": "list-checks",
    "편의성": "mouse-pointer-click", "성능": "zap", "데이터 보호": "shield-check",
    "파일 처리": "scissors", "호환성": "plug", "오류 수정": "bug", "도움말": "book-open",
}
VERSION_HEADING = re.compile(
    r"(?<![\w.])v?\d+(?:\.\d+){1,3}(?:[- ]?RC\d+)?\b", re.IGNORECASE)


def release_note_groups(text):
    """Project signed Markdown onto plain text. Neither view renders links or HTML."""
    source = re.sub(r"(?im)^Build source commit:\s*\n\s*`?[0-9a-f]{7,40}`?\s*\n", "", text)
    document = NotesDocument()
    document.setMarkdown(source, NotesDocument.MarkdownFeature.MarkdownDialectGitHub
                         | NotesDocument.MarkdownFeature.MarkdownNoHTML)
    groups = []
    block = document.begin()
    while block.isValid():
        raw = block.text().replace("\ufffc", "").strip()
        level = block.blockFormat().headingLevel()
        if raw:
            category, separator, title = raw.partition(":") if level else ("", "", "")
            category = category.strip()
            notice = raw if level and raw in {"보존 안내", "제한 사항"} else ""
            match = VERSION_HEADING.search(raw) if 0 < level <= 2 and not notice else None
            if match:
                suffix = (raw[:match.start()] + raw[match.end():]).strip(" −–—-:·[]()")
                groups.append({"version": match.group(), "title": suffix, "blocks": []})
            else:
                if not groups:
                    groups.append({"version": "", "title": "", "blocks": []})
                classified = level >= 3 and bool(separator and title.strip())
                icon = NOTE_ICONS.get(category, "info") if classified else "info" if level else ""
                if notice:
                    icon = "shield-check" if notice == "보존 안내" else "info"
                groups[-1]["blocks"].append({
                    "text": title.strip() if classified and category in NOTE_ICONS else raw,
                    "level": level, "bullet": block.textList() is not None, "icon": icon,
                    "notice": notice,
                })
        block = block.next()
    return [g for g in groups if g["blocks"]], document.toPlainText()


class AppImages(QQuickImageProvider):
    def __init__(self, window):
        super().__init__(QQuickImageProvider.ImageType.Image)
        self.window = window

    def requestImage(self, name, size, requested):
        app = next((a for a in self.window.apps if a.app_id == name), None)
        width = max(20, min(requested.width(), 192)) if requested.width() > 0 else 72
        icon = app_icon(app, width) if app else QIcon(str(ASSETS / ICON_FILENAME))
        image = icon.pixmap(QSize(width, width)).toImage()
        if image.isNull():
            image = QImage(width, width, QImage.Format.Format_ARGB32)
            image.fill(Qt.GlobalColor.transparent)
        if size is not None:
            size.setWidth(image.width())
            size.setHeight(image.height())
        return image


class LauncherSurface(QObject):
    rowsChanged = Signal()
    viewChanged = Signal()
    selectionChanged = Signal()
    appearanceChanged = Signal()
    workspaceChanged = Signal()
    promptChanged = Signal()

    ACTIONS = {
        "refresh": ("refresh", "refresh_button"),
        "launcher": ("update_launcher", "launcher_update_button"),
        "primary": ("primary_action", "primary"),
        "launch": ("launch", "launch_current"),
        "remove": ("remove", "remove_button"),
        "versions": ("choose_version", "versions_button"),
        "folder": ("open_folder", "folder_button"),
        "shortcut": ("create_shortcut", None),
        "activate": ("activate_selected", None),
        "pinHelp": ("pin_help", None),
        "configure": ("configure", "connection_button"),
        "cancel": ("cancel_task", "cancel_button"),
        "details": ("show_details", None),
    }

    def __init__(self, window):
        super().__init__(window)
        self.window = window
        self._rows = []
        self._all_rows = []
        self._workspace_filter = 0
        self._workspace_sort = 0
        self._preferences = {}
        self._selected = -1
        self._prompt = {}
        self._reply = None
        self._loop = None
        font_id = QFontDatabase.addApplicationFont(str(ASSETS / "fonts" / "PretendardVariable.ttf"))
        bundled_families = QFontDatabase.applicationFontFamilies(font_id) if font_id >= 0 else []
        if bundled_families:
            self._font = bundled_families[0]
        else:
            families = QFontDatabase.families()
            self._font = next((name for name in ("Segoe UI Variable", "Segoe UI",
                                                 "Malgun Gothic") if name in families), "sans-serif")
        self._flush = QTimer(self)
        self._flush.setSingleShot(True)
        self._flush.timeout.connect(self.viewChanged)
        self._dark = True
        try:
            self._prefs = inside(window.paths.root, "ui-preferences.json")
            if self._prefs.is_file() and self._prefs.stat().st_size < 2048:
                self._preferences = read_json(self._prefs)
                self._dark = self._preferences.get("theme") != "light"
                self._workspace_filter = self._load_choice("workspace_filter")
                self._workspace_sort = self._load_choice("workspace_sort")
        except (LauncherError, OSError, AttributeError):
            self._prefs = None

    def _load_choice(self, name):
        value = self._preferences.get(name, 0)
        return value if type(value) is int and value in range(3) else 0

    def _save_preferences(self, **changes):
        if self._prefs is None:
            raise LauncherError("환경 설정 경로를 사용할 수 없습니다.")
        updated = {**self._preferences, **changes}
        atomic_json(self._prefs, updated)
        self._preferences = updated

    @Property(int, notify=workspaceChanged)
    def workspaceFilter(self):
        return self._workspace_filter

    @Property(int, notify=workspaceChanged)
    def workspaceSort(self):
        return self._workspace_sort

    @Property("QVariantList", notify=workspaceChanged)
    def workspaceCounts(self):
        return [len(self._all_rows), sum(row["installed"] for row in self._all_rows),
                sum(row["update"] for row in self._all_rows)]

    @Property(bool, notify=workspaceChanged)
    def missingReleaseDates(self):
        return any(row["publishedAt"] is None for row in self._rows)

    @Slot(int, int)
    def setWorkspace(self, choice, sort):
        if choice not in range(3) or sort not in range(3):
            return
        try:
            self._save_preferences(workspace_filter=choice, workspace_sort=sort)
        except (LauncherError, OSError):
            self.window.message.setText("목록 설정을 저장하지 못했습니다.")
            return
        self._workspace_filter, self._workspace_sort = choice, sort
        self._display_rows()
        self.invalidate()

    def invalidate(self):
        if not self._flush.isActive():
            self._flush.start(0)

    @Property("QVariantList", notify=rowsChanged)
    def rows(self):
        return self._rows

    @Property(int, notify=selectionChanged)
    def selectedIndex(self):
        return self._selected

    @Property(str, constant=True)
    def companyMark(self):
        mark = ASSETS / "southpaw-games-company-mark.png"
        return QUrl.fromLocalFile(str(mark)).toString() if mark.is_file() else ""

    @Property(bool, notify=appearanceChanged)
    def dark(self):
        return self._dark

    @Property(str, constant=True)
    def uiFont(self):
        return self._font

    @Property(str, constant=True)
    def productVersion(self):
        return __version__

    @Property("QVariantMap", notify=viewChanged)
    def view(self):
        w = self.window
        result = {name: dict(getattr(w, name).data) for name in w.FIELDS}
        result.update({name: field.text() for name, field in w.info.items()})
        app = w.selected()
        selected_installed = any(row["id"] == app.app_id and row["installed"] for row in self._all_rows) if app else False
        result.update(selectedInstalled=selected_installed, online=w.online, busy=w.task is not None or w._launcher_handoff,
                      catalogError=bool(w.catalog_error), hasSelection=app is not None,
                      selectedId=app.app_id if app else "", connectedRepo=w.config.get("github_repository", ""),
                      testing=w.github_test_mode, knownProgress=w.known_progress,
                      bridgeBusy=getattr(w, "bridge_in_progress", False),
                      activeApp=w.active_app if w.task else "",
                      checking=w.task is not None and w.operation in REFRESH_OPERATIONS,
                      lastCheck=w._last_catalog_check.get("result", "") if w._last_catalog_check else "",
                      latestVerified=w.launcher_verified_version == __version__,
                      verifiedVersion=w.launcher_target or w.launcher_verified_version or "",
                      selectedVisible=any(row["id"] == app.app_id for row in self._rows) if app else False,
                      selectedRunning=bool(app and not w.github_test_mode and app.app_id in w.running_tools),
                      selectedUpdate=not w.catalog_error and any(
                          row["id"] == app.app_id and row["update"] for row in self._all_rows) if app else False,
                      installNotice=dict(w.install_notice),
                      shortcutFeedback=w.shortcut_feedback.get(app.app_id, {}) if app else {},
                      noticeShortcutFeedback=w.shortcut_feedback.get(w.install_notice.get("id"), {}),
                      shortcutAvailable=bool(w.tool_entry and not w.github_test_mode),
                      issues=dict(w.app_issues), noteGroups=getattr(w.notes, "groups", []))
        return result

    @Property("QVariantMap", notify=promptChanged)
    def prompt(self):
        return self._prompt

    def sync_rows(self):
        rows = []
        for app in self.window.apps:
            installed = None
            pending = update = problem = False
            try:
                installed = self.window.installer.installed(app.app_id)
                pending = self.window.installer.pending_recovery(app.app_id)
                update = bool(installed and app.is_new_release(installed))
            except (LauncherError, OSError):
                problem = True
            rows.append({"id": app.app_id, "title": app.display_name, "category": app.category,
                         "description": app.description, "version": installed.version if installed else "",
                         "providedVersion": app.version,
                         "publishedAt": (self.release_stamp(app.published_at) if app.published and
                                         app.app_id in self.window.verified_catalog_app_ids else None),
                         "running": app.app_id in self.window.running_tools,
                         "pending": pending, "problem": problem, "update": update, "published": app.published,
                         "installed": installed is not None})
        self._all_rows = rows
        self._display_rows()

    @staticmethod
    def release_stamp(value):
        try:
            stamp = datetime.fromisoformat(value)
            return stamp.timestamp() if stamp.utcoffset() is not None else None
        except (TypeError, ValueError, OverflowError, OSError):
            return None

    def _display_rows(self):
        field = {1: "installed", 2: "update"}.get(self._workspace_filter)
        rows = [row for row in self._all_rows if field is None or row[field]]
        if self._workspace_sort == 0:
            rows.sort(key=lambda row: not row["installed"])
        elif self._workspace_sort == 1:
            rows.sort(key=lambda row: row["title"].casefold())
        else:
            rows.sort(key=lambda row: (row["publishedAt"] is None, -(row["publishedAt"] or 0)))
        if rows != self._rows:
            self._rows = rows
            self.rowsChanged.emit()
        self.workspaceChanged.emit()

    def populate(self, selected_id):
        self.sync_rows()
        position = next((i for i, app in enumerate(self.window.apps) if app.app_id == selected_id), 0)
        self.select(position if self.window.apps else -1)

    @Slot(int)
    def select(self, position):
        if self._loop is not None or not -1 <= position < len(self.window.apps):
            return
        if position != self._selected:
            self._selected = position
            self.selectionChanged.emit()
        self.window.render()

    @Slot(str, result=bool)
    def selectApp(self, app_id):
        if self._loop is not None:
            return False
        position = next((index for index, entry in enumerate(self.window.apps)
                         if entry.app_id == app_id), -1)
        if position < 0:
            return False
        self.select(position)
        return True

    @Slot(str, str)
    def actOnApp(self, app_id, command):
        if (command in {"primary", "launch", "activate", "shortcut"} and not self.window.task
                and not self.window._launcher_handoff
                and not getattr(self.window, "bridge_in_progress", False)
                and self.selectApp(app_id)):
            self.act(command)

    @Slot()
    def launchInstalledNotice(self):
        notice = self.window.install_notice
        app_id = notice.get("id")
        if not app_id:
            return
        if self._loop is not None:
            notice["feedback"] = "열린 확인 창을 닫은 뒤 다시 시도해 주세요."
        else:
            previous = self.window.selected()
            if self.selectApp(app_id) and self.window.launch():
                self.dismissInstall()
                return
            notice["feedback"] = (self.window.message.text() if self.window.selected()
                                   and self.window.selected().app_id == app_id
                                   else "설치된 프로그램을 목록에서 확인할 수 없습니다.")
            if previous is not None and previous.app_id != app_id:
                self.selectApp(previous.app_id)
        self.invalidate()

    @Slot(str)
    def openShortcutFolder(self, app_id):
        result = self.window.shortcut_feedback.get(app_id, {})
        folder = result.get("folder")
        if folder and not QDesktopServices.openUrl(QUrl.fromLocalFile(folder)):
            result["text"] += " · 바탕화면 폴더를 열지 못했습니다."
            self.invalidate()

    @Slot(str)
    def act(self, command):
        if self._loop is not None or getattr(self.window, "bridge_in_progress", False):
            return
        methods = self.ACTIONS.get(command)
        if not methods:
            return
        action, field = methods
        if field:
            state = getattr(self.window, field).data
            if not state["visible"] or not state["enabled"]:
                return
        getattr(self.window, action)()
        self.invalidate()

    @Slot(result=str)
    def versionNotice(self):
        app = self.window.selected()
        if app is None:
            return ""
        installer = self.window.installer
        try:
            current = installer.installed(app.app_id)
            if current and any(item != current for item in installer.retained_versions(app.app_id)):
                return ""
        except (LauncherError, OSError):
            return "보관된 버전을 확인할 수 없습니다."
        return "전환 가능한 보관 버전이 없습니다."

    @Slot(bool)
    def setDark(self, dark):
        if self._dark == dark:
            return
        try:
            self._save_preferences(theme="dark" if dark else "light")
        except (LauncherError, OSError):
            self.window.message.setText("테마를 저장하지 못했습니다. 환경 설정 파일을 확인해 주세요.")
            return
        self._dark = dark
        self.appearanceChanged.emit()

    @Slot()
    def dismissInstall(self):
        self.window.install_notice = {}
        self.invalidate()

    def ask(self, title, text, choices=(), *, information=False, update=None):
        if self._loop is not None:
            return None
        loop = self._loop = QEventLoop(self)
        self._reply = None
        self._prompt = {"title": title, "text": text, "choices": list(choices),
                        "information": information, "update": update or {}}
        self.promptChanged.emit()
        try:
            if self._prompt:
                loop.exec()
            return self._reply
        finally:
            self._prompt = {}
            self._loop = None
            self.promptChanged.emit()
            loop.deleteLater()

    @Slot(bool, int)
    def reply(self, accepted, index):
        if self._loop is None or not self._prompt:
            return
        choices = self._prompt["choices"]
        if accepted:
            self._reply = choices[index] if choices and 0 <= index < len(choices) else (True if not choices else None)
        self._prompt = {}
        self._loop.quit()


class QuickLauncherWindow(MainWindow):
    """Widget host retains the established window/handshake and uses a Quick scene."""
    FIELDS = (
        "title", "description", "notes", "server_status", "refresh_button", "connection_button",
        "launcher_update_button", "launcher_versions", "latest_app_label", "message",
        "folder_button", "remove_button", "cancel_button", "launch_current", "versions_button",
        "primary", "progress",
    )
    HIDDEN_FIELDS = {"launcher_update_button", "cancel_button", "launch_current", "progress"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.timer.timeout.disconnect(self.render)
        self.timer.timeout.connect(self._scan_tools)
        self._scan_tools()

    def _build(self):
        self.running_tools = set()
        self.install_notice = {}
        self.shortcut_feedback = {}
        self._scan = None
        self._process_pool = ThreadPoolExecutor(max_workers=1)
        self._process_poll = QTimer(self, interval=100)
        self._process_poll.timeout.connect(self._collect_scan)
        session = self.managed_session
        self.tool_entry = None
        if (session and session.mode == "normal" and session.context.get("tool_shortcuts") is True):
            home = session.legacy_home or session.updater.home
            candidate = inside(home.parent, "CGLBootstrap.exe")
            if candidate.is_file():
                self.tool_entry = candidate
        self.known_progress = False
        self.active_app = ""
        self.app_issues = {}
        self.surface = LauncherSurface(self)
        self.surface.appearanceChanged.connect(self._apply_caption)
        for name in self.FIELDS:
            setattr(self, name, Field(self.surface.invalidate, visible=name not in self.HIDDEN_FIELDS))
        self.info = {key: Field(self.surface.invalidate, "—")
                     for key in ("설치 상태", "설치 버전", "승인 버전", "다운로드", "배포 식별자")}
        self.message.setText(self._load_warning)
        self.refresh_button.setText("업데이트 확인")
        self.connection_button.setText("연결 설정")
        self.connection_button.setVisible(not self.managed_session)
        self.launcher_versions.setText(f"런처 설치 버전 v{__version__} · 최신 버전 미확인")
        self._first_frame = False
        self._frame_callback = None
        self.resize(1200, 780)
        self.setMinimumSize(620, 540)
        view = self.quick = QQuickWidget(self)
        view.setResizeMode(QQuickWidget.ResizeMode.SizeRootObjectToView)
        view.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        view.setClearColor("#151822")
        if getattr(sys, "frozen", False):
            view.engine().addImportPath(str(Path(sys._MEIPASS) / "q"))
        view.engine().addImageProvider("southpaw", AppImages(self))
        view.rootContext().setContextProperty("launcher", self.surface)
        view.sceneGraphError.connect(self._scene_error)
        view.setSource(QUrl.fromLocalFile(str(Path(__file__).with_name("quick") / "Launcher.qml")))
        if view.status() != QQuickWidget.Status.Ready or view.rootObject() is None:
            raise LauncherError("QML 화면 준비 실패: " + " / ".join(error.toString() for error in view.errors()))
        view.quickWindow().afterRendering.connect(self._frame_rendered, Qt.ConnectionType.QueuedConnection)
        self.setCentralWidget(view)

    def showEvent(self, event):
        self._apply_caption()
        super().showEvent(event)

    def _apply_caption(self):
        if sys.platform == "win32" and QApplication.platformName() == "windows":
            _set_windows_caption(int(self.winId()), self.surface.dark)

    def _scene_error(self, _, message):
        print(f"QML 장면 초기화 실패: {message}")
        QTimer.singleShot(0, lambda: QApplication.instance().exit(11))

    def when_quick_frame(self, callback):
        self._frame_callback = callback
        if self._first_frame:
            callback()

    def _frame_rendered(self):
        if not self._first_frame:
            self._first_frame = True
            if self._frame_callback:
                self._frame_callback()

    def _scan_tools(self):
        snapshot = getattr(self.installer.processes, "running_images", None)
        if snapshot is not None and self._scan is None:
            roots = {app.app_id: self.paths.app(app.app_id) for app in self.apps}
            self._scan = self._process_pool.submit(
                lambda: {app_id for image in snapshot().values()
                         for app_id, path in roots.items() if image.is_relative_to(path)})
            self._process_poll.start()

    def _collect_scan(self):
        if not self._scan.done():
            return
        self._process_poll.stop()
        scan, self._scan = self._scan, None
        try:
            running = scan.result()
        except (LauncherError, OSError):
            return  # Preserve last known state; engine mutation paths recheck the OS.
        if running != self.running_tools:
            self.running_tools = running
            self.surface.sync_rows()
        self.render()

    def _app_running(self, app_id):
        return app_id in self.running_tools

    def activate_selected(self):
        return self.launch()

    def launch(self):
        app = self.selected()
        if self.task or self._launcher_handoff or getattr(self, "bridge_in_progress", False):
            self.message.setText("진행 중인 작업을 마친 뒤 실행해 주세요.")
            return False
        if not app or self.github_test_mode:
            self.message.setText("격리 시험 모드에서는 EXE 실행이 차단됩니다." if self.github_test_mode
                                 else "실행할 프로그램을 선택해 주세요.")
            return False
        try:
            if self.installer.pending_recovery(app.app_id):
                raise LauncherError("설치 복구를 마친 뒤 실행해 주세요.")
            if self.installer.is_running(app.app_id):
                if not self.installer.processes.activate(self.paths.app(app.app_id)):
                    raise LauncherError("이미 실행 중입니다. 작업 표시줄에서 확인해 주세요.")
                self.message.setText("열린 창으로 이동했습니다.")
            else:
                self.installer.launch(app.app_id)
                self.message.setText(f"{app.display_name} 실행 요청 완료")
            self._scan_tools()
            return True
        except (LauncherError, OSError) as exc:
            self.message.setText(str(exc))
            return False

    def _update_shortcut(self, app_id, action, display_name=""):
        from .tool_shortcuts import desktop_shortcuts

        if not self.tool_entry or self.github_test_mode:
            raise LauncherError("지원 Bootstrap으로 시작한 런처에서 바로가기를 관리할 수 있습니다.")
        with app_lock(self.paths.lock(app_id)):
            current = self.installer.installed(app_id)
            if self.installer.pending_recovery(app_id):
                raise LauncherError("설치 복구를 먼저 완료해 주세요.")
            if action == "remove" and current:
                raise LauncherError("활성 설치가 있어 바로가기를 보존했습니다.")
            icon = None
            if action != "remove":
                if not current:
                    raise LauncherError("설치 후 바탕화면 바로가기를 만들 수 있습니다.")
                executable, _ = self.installer.resolve_verified_launch(current)
                try:
                    icon = _shortcut_icon(executable, self.paths.root, app_id)
                except (LauncherError, OSError, RuntimeError, ValueError):
                    pass  # Existing links keep their icon; new links use Bootstrap's default.
            legacy = inside(self.paths.root, f"shortcut-icons/{app_id}.ico")
            return desktop_shortcuts(self.tool_entry, app_id, action=action, display_name=display_name,
                                     icon=icon, legacy_icon=legacy if legacy.is_file() else None), icon

    def _shortcut_status(self, app_id, action, display_name=""):
        state = "failed"
        try:
            result, icon = self._update_shortcut(app_id, action, display_name)
            state = result.state
            messages = {
                "created": "바로가기를 만들었습니다." if icon else "바로가기를 만들었습니다. 기본 아이콘을 사용합니다.",
                "updated": "기존 바로가기의 아이콘을 갱신했습니다.",
                "exists": ("아이콘을 가져오지 못해 기존 바로가기를 유지했습니다." if action == "refresh" and not icon
                           else "기존 바로가기를 유지했습니다."),
                "unmanaged": "같은 실행 대상의 기존 링크를 보존했습니다. 런처 관리 표식은 없습니다.",
                "conflict": "같은 이름의 기존 파일을 보존했습니다.",
                "removed": "런처 관리 바로가기를 정리했습니다.",
                "none": "",
            }
            message = messages[state.removesuffix("_no_notify")]
            if state.endswith("_no_notify"):
                message += " Windows 바탕화면 갱신 요청을 전달하지 못했습니다."
            if message:
                folder = str(result.desktop)
                location = str(result.paths[0]) if len(result.paths) == 1 else folder
                self.shortcut_feedback[app_id] = {"text": f"{message} · {location}", "folder": folder}
            else:
                self.shortcut_feedback.pop(app_id, None)
        except (LauncherError, OSError) as exc:
            prefix = {"create": "", "refresh": "프로그램 업데이트 완료 · 바로가기 아이콘 갱신 실패 · ",
                      "remove": "프로그램 제거 완료 · 바로가기 정리 실패 · "}[action]
            self.shortcut_feedback[app_id] = {"text": prefix + str(exc)}
        feedback = self.shortcut_feedback.get(app_id, {})
        message = feedback.get("text")
        if message:
            original = self.message.text()
            self.message.setText(f"{original} · {message}" if action != "create" and original else message)
        try:
            atomic_json(inside(self.paths.root, f"diagnostics/shortcut-{app_id}.json"), {
                "app_id": app_id, "version": __version__, "action": action, "result": state,
                "at_utc": datetime.now(timezone.utc).isoformat(), **feedback,
            })
        except (LauncherError, OSError):
            pass  # A diagnostic write cannot change the outcome.

    def create_shortcut(self):
        app = self.selected()
        if not app:
            return
        if self.task or self._launcher_handoff or getattr(self, "bridge_in_progress", False):
            self.shortcut_feedback[app.app_id] = {"text": "진행 중인 작업을 마친 뒤 다시 시도해 주세요."}
            return
        self._shortcut_status(app.app_id, "create", app.display_name)

    def pin_help(self):
        self.surface.ask("작업 표시줄 고정 방법",
                         "바탕화면 바로가기는 설치된 버전을 실행합니다. 바로가기 메뉴에 ‘작업 표시줄에 고정’이 표시되면 사용할 수 있습니다. "
                         "실행 중인 도구 아이콘을 직접 고정하면 이전 버전을 가리킬 수 있습니다.",
                         information=True)

    def _populate(self, selected_id=None):
        self.surface.populate(selected_id)

    def _show_app_icon(self, app):
        pass  # Icons are provided by app_id through the Quick image provider.

    def selected(self):
        i = self.surface.selectedIndex
        return self.apps[i] if 0 <= i < len(self.apps) else None

    def render(self, *_):
        super().render()
        app = self.selected()
        if app and app.app_id in self.running_tools and not self.github_test_mode:
            self.primary.setText("열린 창으로 이동")
            self.primary.setEnabled(not self.task and not self._launcher_handoff)
        self.surface.invalidate()

    def _begin(self, operation, action, success):
        if self.task is None:
            self.known_progress = False
            app = self.selected()
            self.active_app = (app.app_id if app and (": " in operation or operation in
                              {"복구 확인", "버전 전환", "제거"}) else "")
            self.app_issues.pop(self.active_app, None)
        super()._begin(operation, action, success)

    def _progress(self, done, total):
        self.known_progress = total > 0
        super()._progress(done, total)
        self.surface.invalidate()

    def _finished(self):
        result = self.task.result
        if self.active_app and self.task.error:
            self.app_issues[self.active_app] = self.task.error
        elif self.operation.startswith("설치: ") and result and not self.github_test_mode:
            self.install_notice = {"id": result.app_id, "title": result.display_name}
        operation, app_id = self.operation, self.active_app
        completed = not self.task.error and bool(result)
        super()._finished()
        if completed and app_id and self.tool_entry and not self.github_test_mode:
            if operation.startswith("제거: "):
                if self.install_notice.get("id") == app_id:
                    self.install_notice = {}
                self._shortcut_status(app_id, "remove")
            elif operation.startswith(("업데이트: ", "복구 설치: ")) or operation == "버전 전환":
                self._shortcut_status(app_id, "refresh")
        self.surface.sync_rows()

    def _automatic_refresh(self):
        if not self.surface.prompt:
            super()._automatic_refresh()

    def _ask(self, title, message, *, default_no=False):
        return bool(self.surface.ask(title, message))

    def _confirm_app_change(self, app, installed, title, text, *, can_launch):
        if installed is None:
            return super()._confirm_app_change(app, installed, title, text, can_launch=can_launch)
        action = "복구 설치" if title == "복구 설치" else "업데이트"
        return self._ask_update("프로그램 " + action, app, installed.version, app.version,
                                text.split("\n", 1)[-1] if "\n" in text else "",
                                "기존 버전 실행" if can_launch else "", action)

    def _confirm_launcher_update(self, session, candidate, change):
        bridge = self._is_bridge_update(candidate)
        target = (self.launcher_target or "미확인") if bridge else candidate.version
        transition = (f"전환 단계 v{candidate.version}을 자동 적용합니다. " if bridge else "")
        return self._ask_update("런처 업데이트", candidate, session.current.version, target,
                                transition + "업데이트를 검증한 후 런처를 재시작합니다. 설치 앱과 사용자 데이터는 유지됩니다.",
                                "기존 버전 계속 사용", "업데이트") == "update"

    def _ask_update(self, title, app, current, target, guidance, secondary, action):
        groups, _ = release_note_groups(app.release_notes)
        target_notes = [g for g in groups if g["version"].removeprefix("v").removeprefix("V") == app.version]
        notes_heading = "대상 릴리스 변경 내역" if target_notes else "카탈로그 변경 내역"
        is_launcher = app.app_id == "creative-group-launcher"
        return self.surface.ask(title, "", ("launch", "update"), update={
            "name": app.display_name, "description": app.description, "appId": app.app_id,
            "current": current, "target": target, "groups": target_notes or groups, "notesHeading": notes_heading,
            "guidance": guidance, "secondary": secondary, "action": action, "launcher": is_launcher,
        })

    def _choose_item(self, title, message, choices):
        return self.surface.ask(title, message, choices)

    def show_details(self):
        app = self.selected()
        if app:
            self.surface.ask("프로그램 상세 정보",
                             f"{app.display_name}\n앱 ID: {app.app_id}\n릴리스 ID: {app.release_id}\n"
                             f"패키지 SHA-256: {app.sha256}\n\n연결: {self.server_status.text()}\n"
                             f"{self.server_status.toolTip()}\n\n진단 기록 쓰기: {self._diagnostic_write_error or '정상'}"
                             f"\n\n릴리스 노트 원문\n{app.release_notes}", information=True)

    def closeEvent(self, event):
        if self.surface.prompt:
            self.surface.reply(False, -1)
            event.ignore()
        else:
            super().closeEvent(event)
            if event.isAccepted():
                self.timer.stop()
                self._process_poll.stop()
                self._process_pool.shutdown(wait=False, cancel_futures=True)
