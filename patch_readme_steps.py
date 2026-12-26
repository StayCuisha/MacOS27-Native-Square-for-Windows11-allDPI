import pathlib
import sys
import os

os.chdir(sys.argv[1])

# README.md Chinese
r = pathlib.Path("README.md")
t = r.read_text(encoding="utf-8")
old_zh = """### 全系统安装

右键 `install.inf` → 安装。需要管理员权限，文件落到 `%SystemRoot%\\Cursors\\MacOS27-Native-Square`。

> `install.inf` 的 `CopyFiles` 按 INF 自身所在目录解析文件名，所以 `.cur` / `.ani`
> 必须与 `install.inf` 同级。`install_hkcu.cmd` 会自动把它们挪到位；手工安装的话请先把
> `cur\\` 和 `ani\\` 里的文件复制到包根目录。"""
new_zh = """### 全系统安装

> **请先完成上面的免管理员安装，再执行这一步。** `install_hkcu.cmd` 会把 `cur\\` 和 `ani\\`
> 复制到包根目录，供 `install.inf` 的 `CopyFiles` 读取；如果手工安装，请先把它们从
> `cur\\` 和 `ani\\` 复制到包根目录。

右键 `install.inf` → 安装。需要管理员权限，文件落到 `%SystemRoot%\\Cursors\\MacOS27-Native-Square`。"""
assert old_zh in t, "zh block not found"
t = t.replace(old_zh, new_zh)

old_en = """Install: unzip, run `out_native/MacOS27-Native-Square/install_hkcu.cmd`
(no admin, no sign-out). `restore.cmd` puts the defaults back."""
new_en = """Install: unzip, first run `out_native/MacOS27-Native-Square/install_hkcu.cmd`
(no admin, no sign-out); then, if you also need the system-wide install,
right-click `out_native/MacOS27-Native-Square/install.inf` → Install (admin).
`restore.cmd` puts the defaults back."""
assert old_en in t, "en block not found"
t = t.replace(old_en, new_en)
r.write_bytes(t.encode("utf-8"))

# build_native.py README template + generated README.txt
p = pathlib.Path("source/build_native.py")
s = p.read_text(encoding="utf-8")
old_tpl = """  System-wide
    Right-click install.inf > Install. Needs administrator rights; files go to
    %%SystemRoot%%\\\\Cursors\\\\MacOS27-Native-%s."""
new_tpl = """  System-wide
    Run the admin-free install above first: install_hkcu.cmd copies cur\\\\ and
    ani\\\\ next to install.inf. Then right-click install.inf > Install. Needs
    administrator rights; files go to %%SystemRoot%%\\\\Cursors\\\\MacOS27-Native-%s."""
assert old_tpl in s, "build_native template block not found"
s = s.replace(old_tpl, new_tpl)
p.write_bytes(s.encode("utf-8"))

q = pathlib.Path("out_native/MacOS27-Native-Square/README.txt")
t = q.read_text(encoding="utf-8")
old_txt = """  System-wide
    Right-click install.inf > Install. Needs administrator rights; files go to
    %SystemRoot%\\Cursors\\MacOS27-Native-Square."""
new_txt = """  System-wide
    Run the admin-free install above first: install_hkcu.cmd copies cur\\ and
    ani\\ next to install.inf. Then right-click install.inf > Install. Needs
    administrator rights; files go to %SystemRoot%\\Cursors\\MacOS27-Native-Square."""
assert old_txt in t, "README.txt block not found"
t = t.replace(old_txt, new_txt)
q.write_bytes(t.encode("utf-8"))
print("README patches applied")
