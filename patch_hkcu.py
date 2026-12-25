# -*- coding: utf-8 -*-
"""Apply the install-script fixes + README notes to the PR branch checkout."""
import pathlib

p = pathlib.Path("source/build_native.py")
s = p.read_text(encoding="utf-8")

start = "    # SPI_SETCURSORS. Writing the keys is not enough"
end = '\n\nREADME = """MacOS 27 (Apple Native) cursor scheme for Windows 11'
i = s.index(start)
j = s.index(end)
new_region = r'''    # SPI_SETCURSORS. Writing the keys is not enough -- the shell keeps the
    # cursor set cached and only reloads when told to, so every documented
    # recipe calls SystemParametersInfo(SPI_SETCURSORS) after importing.
    #
    # The refresher is a small PowerShell script. VBScript has no Declare
    # statement, so the old refresh.vbs could not even parse (every run exited
    # with a syntax error and the pointer was never reloaded). PowerShell ships
    # with Windows and Add-Type compiles the single P/Invoke needed. If it is
    # blocked, the scheme is still registered: applying it from the Pointers
    # panel is the documented fallback and works regardless.
    cmd = f"""@echo off
setlocal enabledelayedexpansion
set "DEST=%LOCALAPPDATA%\\Microsoft\\Windows\\Cursors\\MacOS27-Native-{tag}"
if not exist "%DEST%" mkdir "%DEST%"
rem Every step is checked. Printing "Installed" after a failed copy or a failed
rem regimport is worse than printing nothing: the pointer silently stays on the
rem system one and the user has no reason to suspect the installer.
copy /Y "%~dp0cur\\*.cur" "%DEST%" >nul
if errorlevel 1 goto :copyfail
copy /Y "%~dp0ani\\*.ani" "%DEST%" >nul
if errorlevel 1 goto :copyfail
reg import "%~dp0install_hkcu.reg"
if errorlevel 1 goto :regfail
rem Tell the shell to reload the pointer set now (SPI_SETCURSORS).
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0refresh.ps1"
if errorlevel 1 goto :noflush
echo.
echo   Installed. No administrator rights needed.
goto :done

:copyfail
echo.
echo   FAILED: could not write the cursor files to
echo   "%DEST%".
echo   Close anything using that folder and run this again.
goto :done

:regfail
echo.
echo   FAILED: the registry import was rejected, so nothing was applied.
echo   Close other apps that may hold the Cursors key and run this again.
goto :done

:noflush
echo.
echo   Installed, but the pointer was not reloaded (a security policy may be
echo   blocking PowerShell). The scheme is registered: apply it from
echo   Settings ^> Bluetooth ^& devices ^> Mouse ^> Additional mouse options
echo   ^> Pointers, choose "{SCHEME}", then Apply.

:done
echo.
endlocal
"""
    with open(os.path.join(root, "install_hkcu.cmd"), "w",
              newline="\r\n") as f:
        f.write(cmd)

    ps1 = r"""# Reload the pointer set after the registry was written.
# Writing HKCU\Control Panel\Cursors alone does not take effect: the shell
# caches the cursor set, and SystemParametersInfo(SPI_SETCURSORS) is what
# makes it re-read. fWinIni must be 0.
# (VBScript has no Declare statement, so the old refresh.vbs could never run.)
$src = @"
using System;
using System.Runtime.InteropServices;
public static class NativeCursors {
    [DllImport("user32.dll", SetLastError = true)]
    public static extern bool SystemParametersInfo(uint uiAction, uint uiParam, IntPtr pvParam, uint fWinIni);
}
"@
try {
    if (-not ("NativeCursors" -as [type])) { Add-Type -TypeDefinition $src }
    if (-not [NativeCursors]::SystemParametersInfo(0x57, 0, [IntPtr]::Zero, 0)) { exit 1 }
} catch { exit 2 }
exit 0
"""
    with open(os.path.join(root, "refresh.ps1"), "w", newline="\r\n") as f:
        f.write(ps1)

    roles = " ".join(f'"{s}"' for s, _, _ in SLOTS)
    # Also drop the two values write_hkcu() writes itself (Scheme Source and the
    # default value holding the scheme name) and the files it wrote. Leaving
    # them behind means "Cleared" is not actually true.
    restore = f"""@echo off
setlocal
for %%R in ({roles}) do (
  reg delete "HKCU\\Control Panel\\Cursors" /v %%R /f >nul 2>&1
)
reg delete "HKCU\\Control Panel\\Cursors" /v "Scheme Source" /f >nul 2>&1
reg delete "HKCU\\Control Panel\\Cursors" /ve /f >nul 2>&1
reg delete "HKCU\\Control Panel\\Cursors\\Schemes" /v "{SCHEME}" /f >nul 2>&1
if exist "%LOCALAPPDATA%\\Microsoft\\Windows\\Cursors\\MacOS27-Native-{tag}" (
  rd /S /Q "%LOCALAPPDATA%\\Microsoft\\Windows\\Cursors\\MacOS27-Native-{tag}"
)
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0refresh.ps1"
if errorlevel 1 goto :noflush
echo.
echo   Cleared, and the shell was told to reload. Windows falls back to the
echo   default pointer scheme.
echo.
goto :done
:noflush
echo.
echo   Cleared, but the pointer was not reloaded.
echo   Sign out and back in, or re-apply in the Pointers panel.
:done
echo.
echo   Note: this deletes the scheme, it does not back it up. If another
echo   pointer scheme was active before, reinstall that one afterwards.
echo.
endlocal
"""
    with open(os.path.join(root, "restore.cmd"), "w", newline="\r\n") as f:
        f.write(restore)'''
s = s[:i] + new_region + s[j:]
assert "refresh.vbs" in s
s = s.replace("refresh.vbs                tells the shell to reload the pointer set",
              "refresh.ps1                tells the shell to reload the pointer set")
p.write_bytes(s.encode("utf-8"))
print("patched source/build_native.py")

# README.md: document the diagonal swap and the current flat-file layout.
r = pathlib.Path("out_native/MacOS27-Native-Square/README.md")
t = r.read_text(encoding="utf-8")
if " SizeNWSE / SizeNESW" not in t and "**SizeNWSE / SizeNESW**" not in t:
    anchor = "- **Help** 用 `extras/` 里带框的问号，而不是无框那个：Windows 在「选择帮助主题」时显示它，带框更易读。"
    add = anchor + "\n- **SizeNWSE / SizeNESW** 与 macOS 原图交叉映射：原图 `SizeNWSE.cur` 画的是 `/` 方向，\n  `SizeNESW.cur` 画的是 `\\` 方向，与 Windows 角色命名相反，直接同名打包会方向互换。"
    assert anchor in t
    t = t.replace(anchor, add)
if "Two diagonal resize cursors" not in t:
    anchor2 = "  the whole page on a 64 px page and looked too large."
    add2 = anchor2 + "\n\nTwo diagonal resize cursors are cross-assigned: the dump's `SizeNWSE.cur` draws\n`/` (NE-SW) and `SizeNESW.cur` draws `\\` (NW-SE), the reverse of the Windows\nrole names, so they are swapped when packaged."
    assert anchor2 in t
    t = t.replace(anchor2, add2)
old_note = "> `install.inf` 的 `CopyFiles` 按 INF 自身所在目录解析文件名，所以 `.cur` / `.ani`\n> 必须与 `install.inf` 同级。`install_hkcu.cmd` 会自动把它们挪到位；手工安装的话请先把\n> `cur\\` 和 `ani\\` 里的文件复制到包根目录。"
new_note = "> 包根目录已附带与 `install.inf` 同级的 `.cur` / `.ani` 副本，右键安装即可；请保持解压后的目录结构，不要只移动 `install.inf`。"
if old_note in t:
    t = t.replace(old_note, new_note)
r.write_bytes(t.encode("utf-8"))
print("patched README.md")

# README.txt (generated, English only): keep the refresh.ps1 mention and note
# that the flat copies sit next to install.inf.
q = pathlib.Path("out_native/MacOS27-Native-Square/README.txt")
t = q.read_text(encoding="utf-8")
t = t.replace("refresh.vbs", "refresh.ps1")
old_en = ("    An INF resolves the names in CopyFiles relative to its own folder, so the\n"
          "    .cur and .ani files need to sit next to install.inf. install_hkcu.cmd does\n"
          "    that automatically; if you install by hand, copy them out of cur\\ and ani\\\n"
          "    into the package root first.")
new_en = ("    The package root ships a flat copy of every .cur and .ani next to\n"
          "    install.inf, which is what CopyFiles reads; keep the unpacked layout.")
t = t.replace(old_en.replace("\n", "\r\n"), new_en.replace("\n", "\r\n"))
t = t.replace(old_en, new_en)
q.write_bytes(t.encode("utf-8"))
print("patched README.txt")

# Drop the broken VBScript refresher; refresh.ps1 replaces it.
v = pathlib.Path("out_native/MacOS27-Native-Square/refresh.vbs")
if v.exists():
    v.unlink()
    print("removed refresh.vbs")
