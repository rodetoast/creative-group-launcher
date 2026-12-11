"""Stable desktop links for verified managed tool releases."""
from dataclasses import dataclass
import ctypes
import json
import os
from pathlib import Path
import re
import subprocess

from .common import LauncherError, identifier, inside
from .paths import AppPaths
from .self_update import APP_ID, SelfUpdater


def launch_tool(home, channel, app_id):
    from .catalog_trust import CatalogVerifier
    from .channel_bridge import BridgedAppVerifier, legacy_binding
    from .installer import Installer

    identifier(app_id)
    if app_id == APP_ID:
        raise LauncherError("런처 자체는 도구 바로가기로 실행할 수 없습니다.")
    updater = SelfUpdater(home, channel=channel)
    engine = Installer(AppPaths(updater.data_root))
    engine.catalog_verifier = CatalogVerifier(channel["policy"], updater.data_root / "catalog-trust.json")
    if legacy_binding(updater.home, updater.data_root):
        engine.catalog_verifier = BridgedAppVerifier(channel["policy"], inside(updater.home, "app-catalog-trust.json"))
    if engine.is_running(app_id):
        return ("열린 도구 창으로 이동했습니다." if engine.processes.activate(engine.paths.app(app_id))
                else "이미 실행 중입니다. 작업 표시줄에서 확인해 주세요.")
    engine.launch(app_id, verify_receipt=True)
    return None



@dataclass(frozen=True)
class ShortcutResult:
    state: str
    desktop: Path
    paths: tuple[Path, ...]


def _notify_shell(desktop, paths, state):
    if state not in {"created", "updated", "removed"}:
        return
    event = {"created": 0x0002, "updated": 0x2000, "removed": 0x0004}[state]
    notify = ctypes.WinDLL("shell32").SHChangeNotify
    notify.argtypes = (ctypes.c_long, ctypes.c_uint, ctypes.c_wchar_p, ctypes.c_void_p)
    notify.restype = None
    for path in paths:
        notify(event, 0x0005, str(path), None)  # SHCNF_PATHW
    notify(0x1000, 0x0005, str(desktop), None)  # SHCNE_UPDATEDIR


def desktop_shortcuts(bootstrap, app_id, *, action, display_name="", icon=None, legacy_icon=None, desktop=None):
    identifier(app_id)
    bootstrap = Path(bootstrap).resolve()
    if app_id == APP_ID or action not in {"create", "refresh", "remove"}:
        raise LauncherError("도구 바로가기 요청이 올바르지 않습니다.")
    if os.name != "nt" or not bootstrap.is_file():
        raise LauncherError("도구 바로가기를 지원하는 Windows Bootstrap을 확인할 수 없습니다.")
    title = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", display_name).strip(". ")[:96] or app_id
    env = {**os.environ, "SOUTHPAW_LINK_ACTION": action, "SOUTHPAW_LINK_TARGET": str(bootstrap),
           "SOUTHPAW_LINK_ARGS": f"--launch-tool {app_id}", "SOUTHPAW_LINK_MARK": f"SouthpawToolsLauncher:tool:{app_id}",
           "SOUTHPAW_LINK_NAME": f"{title} (Southpaw).lnk",
           "SOUTHPAW_LINK_ICON": str(icon) if icon is not None else "",
           "SOUTHPAW_LINK_LEGACY_ICO": str(legacy_icon) if legacy_icon is not None else "",
           "SOUTHPAW_LINK_FOLDER": str(desktop) if desktop is not None else ""}
    # The script is constant. Display names, paths and arguments always travel as data.
    script = r"""
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [Text.UTF8Encoding]::new($false)
$phase = 'desktop'
try {
    $desktop = $env:SOUTHPAW_LINK_FOLDER
    if (-not $desktop) { $desktop = [Environment]::GetFolderPath('DesktopDirectory') }
    if (-not $desktop -or -not [IO.Directory]::Exists($desktop)) { throw 'Desktop directory is unavailable' }
    $desktop = [IO.Path]::GetFullPath($desktop)
    $action = $env:SOUTHPAW_LINK_ACTION
    $target = $env:SOUTHPAW_LINK_TARGET
    $argsText = $env:SOUTHPAW_LINK_ARGS
    $mark = $env:SOUTHPAW_LINK_MARK
    $work = [IO.Path]::GetDirectoryName($target)
    $path = Join-Path $desktop $env:SOUTHPAW_LINK_NAME
    $icon = $env:SOUTHPAW_LINK_ICON
    $legacy = $env:SOUTHPAW_LINK_LEGACY_ICO
    $phase = 'inspect'
    $shell = New-Object -ComObject WScript.Shell
    $owned = @()
    $compatible = $false
    foreach ($item in Get-ChildItem -LiteralPath $desktop -Filter '*.lnk' -File -Force) {
        if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) { continue }
        try { $link = $shell.CreateShortcut($item.FullName) } catch {
            if ($item.FullName -eq $path) { throw }
            continue
        }
        if ($link.TargetPath -ne $target -or $link.Arguments -cne $argsText -or $link.WorkingDirectory -ne $work) { continue }
        if ($item.FullName -eq $path) { $compatible = $true }
        $legacyOwned = $legacy -and -not $link.Description -and $item.Name.EndsWith(' (Southpaw).lnk',
            [StringComparison]::OrdinalIgnoreCase) -and (($link.IconLocation -replace ',\s*0$','') -eq $legacy)
        if ($link.Description -ceq $mark -or $legacyOwned) { $owned += $item.FullName }
    }
    $touched = @()
    $phase = $action
    $state = if ($owned.Count) { 'exists' } else { 'none' }
    if ($action -eq 'remove' -or ($icon -and $owned.Count)) {
        foreach ($ownedPath in $owned) {
            $entry = Get-Item -LiteralPath $ownedPath -Force
            if ($entry.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw 'Shortcut was replaced during the action' }
            $link = $shell.CreateShortcut($ownedPath)
            if ($link.TargetPath -ne $target -or $link.Arguments -cne $argsText -or $link.WorkingDirectory -ne $work) {
                throw 'Shortcut identity changed during the action'
            }
            $stillOwned = $link.Description -ceq $mark -or ($legacy -and -not $link.Description -and
                $entry.Name.EndsWith(' (Southpaw).lnk',[StringComparison]::OrdinalIgnoreCase) -and
                (($link.IconLocation -replace ',\s*0$','') -eq $legacy))
            if (-not $stillOwned) { throw 'Shortcut ownership changed during the action' }
            if ($action -eq 'remove') {
                [IO.File]::Delete($ownedPath)
                $state = 'removed'
                $touched += $ownedPath
            } elseif (($link.IconLocation -replace ',\s*0$','') -ne $icon -or $link.Description -cne $mark) {
                $link.IconLocation = $icon + ',0'
                $link.Description = $mark
                $link.Save()
                $state = 'updated'
                $touched += $ownedPath
            }
        }
    }
    if ($action -eq 'create' -and -not $owned.Count) {
        if (Test-Path -LiteralPath $path) {
            $state = if ($compatible) { 'unmanaged' } else { 'conflict' }
        } else {
            $temp = Join-Path $desktop ('.southpaw-' + [Guid]::NewGuid().ToString('N') + '.lnk')
            try {
                $link = $shell.CreateShortcut($temp)
                $link.TargetPath = $target
                $link.Arguments = $argsText
                $link.WorkingDirectory = $work
                $link.Description = $mark
                if ($icon) { $link.IconLocation = $icon + ',0' }
                $link.Save()
                [IO.File]::Move($temp, $path)
                $state = 'created'
                $touched += $path
            } finally {
                [IO.File]::Delete($temp)
            }
        }
    }
    $paths = if ($touched.Count) { $touched } elseif ($owned.Count) { $owned } elseif ($action -eq 'create') { $path }
    @{state=$state;desktop=$desktop;paths=@($paths | Where-Object { $_ })} | ConvertTo-Json -Compress
} catch {
    [Console]::Error.WriteLine($phase + ': ' + $_.Exception.Message)
    exit 1
}
"""
    powershell = Path(os.environ.get("WINDIR", r"C:\Windows")) / "System32/WindowsPowerShell/v1.0/powershell.exe"
    try:
        result = subprocess.run([str(powershell), "-NoProfile", "-NonInteractive", "-Command", script],
                                env=env, capture_output=True, timeout=10, creationflags=subprocess.CREATE_NO_WINDOW)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise LauncherError(f"바탕화면 바로가기 도구를 실행하지 못했습니다. ({type(exc).__name__})") from exc
    if result.returncode:
        reason = result.stderr.decode("utf-8", errors="replace").strip().splitlines()
        raise LauncherError(f"바로가기 작업 실패 ({result.returncode}) · {(reason[0] if reason else 'Windows Shell')[:240]}")
    try:
        row = json.loads(result.stdout)
        item = ShortcutResult(row["state"], Path(row["desktop"]), tuple(map(Path, row["paths"])))
    except (KeyError, TypeError, ValueError) as exc:
        raise LauncherError("Windows 바로가기 작업 결과를 읽을 수 없습니다.") from exc
    try:
        _notify_shell(item.desktop, item.paths, item.state)
    except OSError:
        # The operation's file result remains valid even if notification fails.
        return ShortcutResult(item.state + "_no_notify", item.desktop, item.paths)
    return item
