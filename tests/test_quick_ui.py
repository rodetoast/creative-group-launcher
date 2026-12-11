"""Exercise the actual Quick controls against the existing Python workflow."""
from dataclasses import replace
import os
import unittest
from unittest.mock import patch

os.environ.setdefault("QT_QUICK_BACKEND", "software")

from PySide6.QtCore import QObject, QPointF, QTimer, Qt
from PySide6.QtQuick import QQuickItem
from PySide6.QtTest import QTest

from southpaw_tools.catalog import catalog_document
from southpaw_tools.common import LauncherError, atomic_json
from southpaw_tools.quick_ui import QuickLauncherWindow
from tests import test_managed_update_gui, test_ui
from tests.support import LocalProvider, package


class QuickUiTests(unittest.TestCase):
    setUp = test_ui.UiTests.setUp
    close_windows = test_ui.UiTests.close_windows
    wait_task = test_ui.UiTests.wait_task

    def window(self, **options):
        window = QuickLauncherWindow(self.paths, auto_connect=False, installer=self.engine, **options)
        self.windows.append(window)
        window.show()
        QTest.qWait(50)
        self.assertTrue(window._first_frame)
        return window

    def control(self, window, name):
        root = window.quick.rootObject()
        item = root.findChild(QQuickItem, name)
        if item is None:
            # Repeater delegates are visual children of the grid.
            items = [root]
            for popup in root.findChildren(QObject):
                if popup.objectName() in {"settingsDialog", "approvalDialog", "toolDetail"}:
                    content = popup.property("contentItem")
                    if isinstance(content, QQuickItem):
                        items.append(content)
            while items:
                candidate = items.pop(0)
                if not isinstance(candidate, QQuickItem):
                    continue
                if candidate.objectName() == name:
                    item = candidate
                    break
                items.extend(candidate.childItems())
        return item

    def click(self, window, name):
        item = self.control(window, name)
        self.assertIsNotNone(item, name)
        self.assertTrue(item.isVisible() and item.isEnabled(), name)
        point = item.mapToScene(QPointF(item.width() / 2, item.height() / 2)).toPoint()
        self.assertTrue(window.quick.rect().contains(point), name)
        QTest.mouseClick(window.quick, Qt.MouseButton.LeftButton, pos=point)
        test_ui.APPLICATION.processEvents()

    def test_five_apps_theme_persistence_and_minimum_layout(self):
        window = self.window()
        self.assertEqual(len(window.surface.rows), 5)
        window.surface.select(2)
        self.assertEqual(window.surface.view["title"]["text"], "AsepriteTagMaster")
        window.resize(800, 570)
        self.assertEqual(window.quick.rootObject().findChild(QQuickItem, "toolGrid").property("columns"), 2)
        self.click(window, "settingsAction")
        self.click(window, "lightThemeAction")
        self.assertFalse(window.surface.dark)
        self.assertFalse(self.window().surface.dark)

    def test_workspace_filters_and_published_date_sort_persist(self):
        window = self.window()
        first, second, third = window.apps[:3]
        window.apps[:3] = [
            replace(first, published=True, published_at=""),
            replace(second, published=True, published_at="2026-11-24T12:00:00+09:00"),
            replace(third, published=True, published_at="2026-11-24T07:00:00+00:00"),
        ]
        window.verified_catalog_app_ids = {first.app_id, second.app_id, third.app_id}
        installed = {first.app_id: replace(first, release_id="older-fixture"), second.app_id: second}
        with patch.object(self.engine, "installed", side_effect=installed.get):
            window.surface.sync_rows()
            self.assertEqual(window.surface.workspaceCounts, [5, 2, 1])
            window.surface.setWorkspace(1, 2)
            self.assertEqual([row["id"] for row in window.surface.rows], [second.app_id, first.app_id])
            self.assertTrue(window.surface.missingReleaseDates)
            window.surface.setWorkspace(2, 1)
            self.assertEqual([row["id"] for row in window.surface.rows], [first.app_id])
            restored = self.window()
            self.assertEqual((restored.surface.workspaceFilter, restored.surface.workspaceSort), (2, 1))
        self.assertIsNone(window.surface.release_stamp("2026-11-24T06:00:00"))

    def test_install_toast_does_not_move_library_and_can_be_dismissed(self):
        window = self.window()
        root = window.quick.rootObject()
        grid = root.findChild(QQuickItem, "toolGrid")
        before = grid.mapToScene(QPointF())
        app = window.apps[0]
        window.install_notice = {"id": app.app_id, "title": app.display_name}
        window.surface.invalidate()
        QTest.qWait(20)
        notice = root.findChild(QQuickItem, "installToast")
        self.assertTrue(notice.isVisible())
        self.assertEqual(grid.mapToScene(QPointF()), before)
        self.click(window, "dismissInstallToast")
        QTest.qWait(20)
        self.assertFalse(notice.isVisible())
        self.assertEqual(grid.mapToScene(QPointF()), before)

    def test_install_notice_runs_the_installed_app_and_preserves_failure(self):
        source, app = package(self.root / "packages")
        catalog = self.root / "catalog.json"
        atomic_json(catalog, catalog_document([app]))
        window = self.window(catalog_path=catalog)
        window.provider, window.online = LocalProvider(source), True
        window.render()
        QTest.qWait(60)
        QTimer.singleShot(100, lambda: self.click(window, "confirmAction"))
        self.click(window, "primaryAction")
        self.wait_task(window)
        QTest.qWait(60)
        self.assertFalse(window.launch_current.isVisible())
        with patch.object(self.engine, "pending_recovery", return_value=True):
            self.click(window, "launchInstalledToast")
        self.assertEqual(window.install_notice["id"], app.app_id)
        self.assertIn("복구", window.install_notice["feedback"])
        self.assertFalse(self.processes.calls)
        self.click(window, "launchInstalledToast")
        self.assertEqual(self.processes.calls, [self.engine.resolve_launch(app)])
        self.assertEqual(window.install_notice, {})

    def test_shortcut_result_in_notice_and_cleanup_only_after_success(self):
        from southpaw_tools.tool_shortcuts import ShortcutResult

        source, app = package(self.root / "packages")
        catalog = self.root / "catalog.json"
        atomic_json(catalog, catalog_document([app]))
        window = self.window(catalog_path=catalog)
        window.tool_entry = self.root / "CGLBootstrap.exe"
        window.tool_entry.touch()
        window.install_notice = {"id": app.app_id, "title": app.display_name}
        self.engine.install(app, LocalProvider(source))
        window.render()
        QTest.qWait(60)
        with (patch.object(self.engine, "resolve_verified_launch", wraps=self.engine.resolve_launch),
              patch("southpaw_tools.quick_ui._shortcut_icon", side_effect=OSError("no icon")),
              patch("southpaw_tools.tool_shortcuts.desktop_shortcuts",
                    return_value=ShortcutResult("created", self.root, (self.root / "Dummy (Southpaw).lnk",))) as links):
            self.click(window, "shortcutInstallToast")
            links.assert_called_once()
            self.assertIsNone(links.call_args.kwargs["icon"])
        view = window.surface.view
        self.assertIn("기본 아이콘", view["noticeShortcutFeedback"]["text"])
        self.assertEqual(view["shortcutFeedback"]["folder"], str(self.root))

        with patch.object(window, "_shortcut_status") as status:
            with patch.object(window, "_ask", return_value=False):
                window.remove()
            status.assert_not_called()
            self.assertEqual(self.engine.installed(app.app_id), app)
            with (patch.object(window, "_ask", return_value=True),
                  patch.object(self.engine, "uninstall", side_effect=LauncherError("removal failed"))):
                window.remove()
                self.wait_task(window)
            status.assert_not_called()
            with patch.object(window, "_ask", return_value=True):
                window.remove()
                self.wait_task(window)
            status.assert_called_once_with(app.app_id, "remove")
        self.assertIsNone(self.engine.installed(app.app_id))

    def test_settings_dismissal_consumes_click_and_returns_focus(self):
        window = self.window()
        root = window.quick.rootObject()
        popup = root.findChild(QObject, "settingsDialog")
        self.click(window, "settingsAction")
        self.click(window, "updateSourceAction")
        self.assertTrue(self.control(window, "updateSourceValue").isVisible())
        self.click(window, "closeSettingsAction")
        self.assertFalse(popup.property("visible"))
        for dismissal in ("outside", "anchor", "escape"):
            self.click(window, "settingsAction")
            self.assertTrue(popup.property("visible"), dismissal)
            if dismissal == "escape":
                QTest.keyClick(window.quick, Qt.Key.Key_Escape)
            else:
                self.click(window, "detailsAction" if dismissal == "outside" else "settingsAction")
            self.assertFalse(popup.property("visible"), dismissal)
            self.assertFalse(root.property("detailOpen"), dismissal)
            self.assertEqual(window.quick.quickWindow().activeFocusItem().objectName(), "settingsAction")
        self.click(window, "detailsAction")
        self.assertTrue(root.property("detailOpen"))
        self.assertFalse(self.control(window, "managementAction").isVisible())

    def test_theme_save_failure_keeps_previous_choice(self):
        window = self.window()
        self.click(window, "settingsAction")
        with patch("southpaw_tools.quick_ui.atomic_json", side_effect=OSError):
            self.click(window, "lightThemeAction")
        self.assertTrue(window.surface.dark)
        self.assertTrue(self.control(window, "darkThemeAction").property("selected"))

    def test_workspace_card_addresses_app_by_id_and_opens_detail(self):
        window = self.window()
        row = window.surface.rows[1]
        with patch.object(window, "primary_action"), patch.object(window, "render") as render:
            render.side_effect = lambda: window.primary.setEnabled(True)
            window.surface.actOnApp(row["id"], "primary")
            window.primary_action.assert_called_once_with()
            self.assertEqual(window.selected().app_id, row["id"])
        self.click(window, "detailsAction")
        QTest.qWait(180)
        self.assertEqual(window.surface.view["title"]["text"], window.surface.rows[0]["title"])
        self.click(window, "notesDisclosure")
        self.assertTrue(window.surface.view["noteGroups"])
        drawer = window.quick.rootObject().findChild(QObject, "toolDetail")
        self.assertTrue(drawer.property("visible"))
        QTest.keyClick(window.quick, Qt.Key.Key_Escape)
        QTest.qWait(180)
        self.assertFalse(drawer.property("visible"))

    def test_detail_docks_on_wide_window_and_restores_card_focus(self):
        window = self.window()
        window.resize(1510, 840)
        QTest.qWait(100)
        scene = window.quick.rootObject()
        grid = scene.findChild(QQuickItem, "toolGrid")
        dock = scene.findChild(QQuickItem, "dockedDetail")
        self.assertEqual(grid.property("columns"), 3)
        self.click(window, "detailsAction")
        QTest.qWait(180)
        self.assertTrue(dock.isVisible())
        self.assertEqual(grid.property("columns"), 3)
        self.click(window, "notesDisclosure")
        self.assertTrue(window.surface.view["noteGroups"])
        window.resize(620, 540)
        QTest.qWait(180)
        drawer = scene.findChild(QObject, "toolDetail")
        self.assertTrue(drawer.property("visible"))
        self.assertFalse(dock.isVisible())
        self.assertEqual(grid.property("columns"), 1)
        QTest.keyClick(window.quick, Qt.Key.Key_Escape)
        QTest.qWait(180)
        self.assertFalse(drawer.property("visible"))
        self.assertEqual(window.quick.quickWindow().activeFocusItem().objectName(), "detailsAction")

    def test_install_update_and_offline_launch_using_primary_control(self):
        source, app = package(self.root / "packages")
        catalog = self.root / "catalog.json"
        atomic_json(catalog, catalog_document([app]))
        window = self.window(catalog_path=catalog)
        window.provider, window.online = LocalProvider(source), True
        window.render()
        test_ui.APPLICATION.processEvents()
        # Confirm after QML has opened its real modal dialog.
        QTimer.singleShot(100, lambda: self.click(window, "confirmAction"))
        self.click(window, "primaryAction")
        self.wait_task(window)
        self.assertEqual(self.engine.installed("dummy"), app)
        source, upgraded = package(self.root / "packages", "r2", version="1.1")
        window.apps = [upgraded]
        window.provider = LocalProvider(source)
        window._populate("dummy")
        test_ui.APPLICATION.processEvents()
        QTimer.singleShot(100, lambda: self.click(window, "confirmAction"))
        self.click(window, "primaryAction")
        self.wait_task(window)
        self.assertEqual(self.engine.installed("dummy"), upgraded)
        window.online = False
        window.render()
        test_ui.APPLICATION.processEvents()
        self.click(window, "primaryAction")
        self.assertEqual(len(self.processes.calls), 1)
        self.processes.running = False
        window.render()
        test_ui.APPLICATION.processEvents()
        self.click(window, "detailsAction")
        QTest.qWait(180)
        self.click(window, "managementAction")
        QTest.qWait(100)
        self.assertTrue(self.control(window, "managementActions").isVisible())
        with patch.object(window, "open_folder") as open_folder:
            self.click(window, "folderAction")
            open_folder.assert_called_once_with()
        self.assertFalse(self.control(window, "versionsAction").isEnabled())
        self.click(window, "managementAction")
        with (patch.object(self.engine, "retained_versions", return_value=[app, upgraded]),
              patch.object(window, "choose_version") as choose_version):
            self.click(window, "managementAction")
            QTest.qWait(100)
            self.click(window, "versionsAction")
            choose_version.assert_called_once_with()
        QTest.keyClick(window.quick, Qt.Key.Key_Escape)
        self.assertFalse(self.control(window, "managementActions").isVisible())
        self.assertEqual(window.quick.quickWindow().activeFocusItem().objectName(), "managementAction")
        self.click(window, "managementAction")
        QTest.qWait(100)
        observed = []

        def dismiss_removal():
            popup = window.quick.rootObject().findChild(QObject, "approvalDialog")
            self.click(window, "refreshAction")
            observed.append((popup.property("visible"), window.quick.quickWindow().activeFocusItem().objectName()))
            self.click(window, "closeApprovalAction")

        QTimer.singleShot(100, dismiss_removal)
        self.click(window, "removeAction")
        self.assertEqual(observed, [(True, "cancelApprovalAction")])
        self.assertEqual(self.engine.installed("dummy"), upgraded)
        self.assertEqual(window.quick.quickWindow().activeFocusItem().objectName(), "removeAction")
        QTimer.singleShot(100, lambda: self.click(window, "confirmAction"))
        self.click(window, "removeAction")
        self.wait_task(window)
        self.assertIsNone(self.engine.installed("dummy"))

    def test_update_choice_launches_current_without_consuming_update(self):
        original, app = package(self.root / "packages")
        self.engine.install(app, LocalProvider(original))
        source, upgraded = package(self.root / "packages", "r2", version="1.1")
        upgraded = replace(upgraded, release_notes="## v1.1\n### 디자인: 새 화면\n동작 유지")
        catalog = self.root / "catalog.json"
        atomic_json(catalog, catalog_document([upgraded]))
        window = self.window(catalog_path=catalog)
        window.provider, window.online = LocalProvider(source), True
        window.render()
        test_ui.APPLICATION.processEvents()

        def dismiss_with_escape():
            QTest.keyClick(window.quick, Qt.Key.Key_Return)
            self.assertTrue(window.surface.prompt)
            QTest.keyClick(window.quick, Qt.Key.Key_Escape)

        QTimer.singleShot(100, dismiss_with_escape)
        self.click(window, "primaryAction")
        self.assertEqual(self.processes.calls, [])
        self.assertEqual(self.engine.installed("dummy"), app)
        QTimer.singleShot(100, lambda: self.click(window, "runCurrentUpdateAction"))
        self.click(window, "primaryAction")
        self.assertEqual(len(self.processes.calls), 1)
        self.assertEqual(self.engine.installed("dummy"), app)
        self.assertTrue(window.surface.rows[0]["update"])

        def starts_while_waiting():
            self.processes.running = True
            self.click(window, "confirmAction")

        self.processes.running = False
        window.render()
        test_ui.APPLICATION.processEvents()
        QTimer.singleShot(100, starts_while_waiting)
        self.click(window, "primaryAction")
        self.assertIsNone(window.task)
        self.assertEqual(self.engine.installed("dummy"), app)
        self.assertIn("실행 중", window.message.text())


    def test_release_notes_groups_keep_structured_and_legacy_text(self):
        from southpaw_tools.quick_ui import release_note_groups

        groups, _ = release_note_groups(
            "## v1.1\n### 디자인: 새 화면\n문구 [링크](https://example.invalid)\n"
            "### 제한 사항\n설명\n### 사용자 분류: 알림\n**강조**\n"
            "## v1.0\n- 기존 항목\n![이미지](https://example.invalid/image.png)\n"
        )
        self.assertEqual([group["version"] for group in groups], ["v1.1", "v1.0"])
        self.assertEqual(groups[0]["blocks"][0]["text"], "새 화면")
        self.assertEqual(groups[0]["blocks"][0]["icon"], "palette")
        self.assertEqual(groups[0]["blocks"][2]["notice"], "제한 사항")
        self.assertEqual(groups[0]["blocks"][4]["icon"], "info")
        self.assertTrue(groups[1]["blocks"][0]["bullet"])
        self.assertNotIn("https://", str(groups))
        self.assertEqual(release_note_groups("   ")[0], [])

    def test_refresh_button_recovers_after_failure_and_queries_again(self):
        window = self.window()
        status = window.quick.rootObject().findChild(QQuickItem, "connectionState")
        self.assertEqual(status.property("text"), "업데이트 확인 전")
        window.config = {"transport": "lan", "server_url": "http://127.0.0.1:8080"}
        failure = LauncherError("controlled offline failure")
        with patch("southpaw_tools.ui.HttpProvider.health", side_effect=failure) as request:
            for _ in range(2):
                self.click(window, "refreshAction")
                self.wait_task(window)
                test_ui.APPLICATION.processEvents()
                self.assertTrue(window.surface.view["refresh_button"]["enabled"])
                self.assertIn(str(failure), window.surface.view["message"]["text"])
                self.assertEqual(status.property("text"), "업데이트 확인 실패")
        self.assertEqual(request.call_count, 2)

    def test_launcher_approval_reaches_existing_bootstrap_handoff(self):
        managed = test_managed_update_gui.ManagedUpdateGuiTests()
        self.addCleanup(managed.doCleanups)
        with patch.object(test_managed_update_gui, "MainWindow", QuickLauncherWindow):
            managed.setUp()
        window = managed.window
        window.show()
        QTest.qWait(50)
        with (
            patch("southpaw_tools.github_provider.urllib.request.build_opener",
                  return_value=managed.transport),
            patch.object(test_ui.QApplication, "exit") as exit_app,
            managed.updater._runtime_lock(),
        ):
            QTimer.singleShot(100, lambda: self.click(window, "confirmAction"))
            self.click(window, "updateLauncherAction")
            self.wait_task(window)
            test_ui.APPLICATION.processEvents()
            exit_app.assert_called_once_with(20)
        self.assertTrue((managed.session.file.parent / "request.json").exists())
        managed.assert_preserved()
