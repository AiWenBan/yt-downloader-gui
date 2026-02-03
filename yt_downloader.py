"""
YouTube Video Downloader — Modern GUI Tool
依赖: pip install PyQt6 yt-dlp
需要: ffmpeg (需在系统 PATH 中，或与本脚本放在同一目录)
"""

import sys, os, json, shutil, subprocess, re, traceback, urllib.request, ssl
from string import Template
from pathlib import Path
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QFileDialog, QTextEdit, QFrame,
    QProgressBar, QCheckBox, QComboBox, QMessageBox, QGraphicsDropShadowEffect,
    QSpacerItem, QSizePolicy, QSplitter
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt6.QtGui import QColor, QPalette, QCursor

# ─────────────────────────────────────────────
# 配置 & 持久化路径
# ─────────────────────────────────────────────
CONFIG_PATH = Path.home() / ".yt_downloader_config.json"

TRANSLATIONS = {
    "zh_CN": {
        "title": "万能视频下载器",
        "header_title": "万能视频下载器",
        "detecting": "⏳ 检测中…",
        "not_found": "未找到",
        "yt_dlp_missing": "未找到 yt-dlp (点击下载)",
        "ffmpeg_missing": "未找到 ffmpeg",
        "video_url_label": "视频链接",
        "url_placeholder": "在此粘贴视频链接 (支持 YouTube, Bilibili, TikTok 等)...",
        "paste_btn": "粘贴",
        "clear_url_btn": "清空",
        "fetch_btn": "获取信息",
        "fetching_btn": "获取中...",
        "options_label": "下载选项",
        "audio_only": "仅下载音频 (MP3)",
        "video_quality_label": "视频画质",
        "audio_bitrate_label": "音频码率",
        "best_available": "最佳可用",
        "audio_best": "最佳 (VBR 0)",
        "save_to_label": "保存位置",
        "dir_placeholder": "选择下载目录...",
        "browse_btn": "浏览",
        "open_folder_btn": "打开目录",
        "download_video_btn": "下载视频",
        "download_audio_btn": "下载音频",
        "downloading_btn": "下载中...",
        "cancel_btn": "取消下载",
        "clear_log_btn": "清空日志",
        "copy_log_btn": "复制日志",
        "status_ready": "就绪",
        "status_fetching": "正在获取信息…",
        "status_downloading": "正在下载…",
        "status_done": "完成",
        "status_failed": "失败",
        "log_copied": "📋 日志已复制到剪贴板",
        "log_url_dropped": "📥 已拖入链接",
        "log_cancel_requested": "⏹️ 已请求取消下载…",
        "footer": "v2.3 · 万能视频下载器",
        "switch_lang": "English",
        "log_pasted": "📋 已从剪贴板粘贴链接",
        "log_folder": "📂 下载目录已设置: ",
        "log_no_url": "⚠️ 请先输入视频链接。",
        "log_no_ytdlp": "❌ 未找到 yt-dlp，正在尝试自动下载...",
        "log_fetching": "⏳ 正在获取视频信息...",
        "log_found": "✅ 已找到: ",
        "log_options": "📊 找到 {} 个质量选项",
        "log_error": "❌ 获取信息失败: ",
        "log_dl_progress": "⚠️ 下载正在进行中。",
        "log_no_folder": "⚠️ 未选择文件夹。",
        "log_start": "🚀 开始下载: ",
        "log_save": "📂 保存位置: ",
        "log_cmd": "⚙️  执行命令...",
        "log_success": "\n✅ 下载完成！",
        "log_fail": "\n❌ 下载失败 (返回码: {})",
        "log_exception": "\n💥 异常: ",
        "status_ok": "正常",
        "status_error": "缺失",
        "status_warn": "警告",
        "dl_ytdlp_start": "⏳ 开始下载 yt-dlp...",
        "dl_ytdlp_success": "✅ yt-dlp 下载成功！",
        "dl_ytdlp_fail": "❌ yt-dlp 下载失败: ",
        "vpn_hint": "⚠️ 检测到被墙平台，请确保已开启 VPN 代理！"
    },
    "en_US": {
        "title": "Universal Video Downloader",
        "header_title": "Universal Video Downloader",
        "detecting": "⏳ Detecting…",
        "not_found": "Not Found",
        "yt_dlp_missing": "yt-dlp missing (Click to Download)",
        "ffmpeg_missing": "ffmpeg not found",
        "video_url_label": "VIDEO URL",
        "url_placeholder": "Paste video link here (YouTube, Bilibili, TikTok, etc)...",
        "paste_btn": "Paste",
        "clear_url_btn": "Clear",
        "fetch_btn": "Fetch Info",
        "fetching_btn": "Fetching...",
        "options_label": "OPTIONS",
        "audio_only": "Audio Only (MP3)",
        "video_quality_label": "Video Quality",
        "audio_bitrate_label": "Audio Bitrate",
        "best_available": "Best Available",
        "audio_best": "Best (VBR 0)",
        "save_to_label": "SAVE TO",
        "dir_placeholder": "Select download folder...",
        "browse_btn": "Browse",
        "open_folder_btn": "Open Folder",
        "download_video_btn": "Download Video",
        "download_audio_btn": "Download Audio",
        "downloading_btn": "Downloading...",
        "cancel_btn": "Cancel",
        "clear_log_btn": "Clear Log",
        "copy_log_btn": "Copy Log",
        "status_ready": "Ready",
        "status_fetching": "Fetching info…",
        "status_downloading": "Downloading…",
        "status_done": "Done",
        "status_failed": "Failed",
        "log_copied": "📋 Log copied to clipboard",
        "log_url_dropped": "📥 URL dropped",
        "log_cancel_requested": "⏹️ Cancel requested…",
        "footer": "v2.3 · Universal Video Downloader",
        "switch_lang": "中文",
        "log_pasted": "📋 Link pasted from clipboard",
        "log_folder": "📂 Download folder set: ",
        "log_no_url": "⚠️ Please enter a video URL first.",
        "log_no_ytdlp": "❌ yt-dlp not found, trying to auto-download...",
        "log_fetching": "⏳ Fetching video info...",
        "log_found": "✅ Found: ",
        "log_options": "📊 Found {} quality options",
        "log_error": "❌ Error fetching info: ",
        "log_dl_progress": "⚠️ Download in progress.",
        "log_no_folder": "⚠️ No folder selected.",
        "log_start": "🚀 Start downloading: ",
        "log_save": "📂 Save path: ",
        "log_cmd": "⚙️  Executing command...",
        "log_success": "\n✅ Download Complete!",
        "log_fail": "\n❌ Download Failed (Return Code: {})",
        "log_exception": "\n💥 Exception: ",
        "status_ok": "OK",
        "status_error": "Missing",
        "status_warn": "Warning",
        "dl_ytdlp_start": "⏳ Downloading yt-dlp...",
        "dl_ytdlp_success": "✅ yt-dlp downloaded successfully!",
        "dl_ytdlp_fail": "❌ Failed to download yt-dlp: ",
        "vpn_hint": "⚠️ Blocked platform detected, please ensure VPN is ON!"
    }
}

# ─────────────────────────────────────────────
# UI TOKENS & THEMES (Strict 8pt Grid)
# ─────────────────────────────────────────────
THEME_LIGHT = {
    "space_1": 4,
    "space_2": 8,
    "space_3": 16,  # 16px (2x8)
    "space_4": 24,  # 24px (3x8)
    "space_5": 32,  # 32px (4x8)
    "space_6": 48,  # 48px (6x8)
    "radius_sm": 8,
    "radius_md": 10,
    "radius_lg": 12,
    "radius_xl": 20,
    "font_h1": 20,
    "font_h1_px": 26,
    "font_h2": 13,
    "font_h2_px": 16,
    "font_body": 12,
    "font_body_px": 15,
    "font_label": 11,
    "font_caption": 9,
    "font_mono": 10,
    "control_height": 40,      # Reduced from 48
    "control_height_lg": 50,   # Reduced from 56
    "control_height_sm": 40,   # 5x8
    "card_max_width": 960,     # Increased slightly
    "elevation_blur": 32,
    "elevation_y": 12,
    "color_bg": "#F9FAFB",     # Slightly cooler grey
    "color_surface": "#FFFFFF",
    "color_text": "#111827",   # Gray 900
    "color_text_muted": "#6B7280", # Gray 500
    "color_border": "#E5E7EB", # Gray 200
    "color_input_bg": "#FFFFFF",
    "color_input_placeholder": "#9CA3AF", # Gray 400
    "color_input_readonly_bg": "#F3F4F6", # Gray 100
    "color_input_readonly_text": "#6B7280", # Gray 500
    "color_combo_bg": "#FFFFFF",
    "color_progress_bg": "#E5E7EB", # Gray 200
    "color_popup_bg": "#FFFFFF",
    "color_popup_item_hover": "#FFF7ED", # Orange 50
    "color_scrollbar_handle": "#D1D5DB", # Gray 300
    "color_scrollbar_handle_hover": "#9CA3AF", # Gray 400
    "color_accent": "#F97316", # Orange 500
    "color_accent_hover": "#EA580C", # Orange 600
    "color_accent_pressed": "#C2410C", # Orange 700
    "color_danger": "#EF4444", # Red 500
    "color_danger_hover": "#DC2626",
    "color_danger_pressed": "#B91C1C",
    "color_success_bg": "#ECFDF5",
    "color_success_text": "#059669",
    "color_warn_bg": "#FFFBEB",
    "color_warn_text": "#D97706",
    "color_error_bg": "#FEF2F2",
    "color_error_text": "#DC2626",
    "btn_sec_bg": "#FFFFFF",
    "btn_sec_text": "#374151",
    "btn_sec_border": "#D1D5DB",
    "btn_sec_hover": "#F3F4F6",
    "color_badge_bg": "#F3F4F6", # Gray 100
    "color_badge_border": "#E5E7EB", # Gray 200
    "color_btn_primary_text": "#FFFFFF",
}

THEME_DARK = {
    "space_1": 4,
    "space_2": 8,
    "space_3": 16,
    "space_4": 24,
    "space_5": 32,
    "space_6": 48,
    "radius_sm": 8,
    "radius_md": 10,
    "radius_lg": 12,
    "radius_xl": 20,
    "font_h1": 20,
    "font_h1_px": 26,
    "font_h2": 13,
    "font_h2_px": 16,
    "font_body": 12,
    "font_body_px": 15,
    "font_label": 11,
    "font_caption": 9,
    "font_mono": 10,
    "control_height": 40,
    "control_height_lg": 50,
    "control_height_sm": 40,
    "card_max_width": 960,
    "elevation_blur": 32,
    "elevation_y": 12,
    "color_bg": "#111827",     # Gray 900
    "color_surface": "#1F2937", # Gray 800
    "color_text": "#F9FAFB",   # Gray 50
    "color_text_muted": "#9CA3AF", # Gray 400
    "color_border": "#374151", # Gray 700
    "color_input_bg": "#111827",
    "color_input_placeholder": "#6B7280", # Gray 500
    "color_input_readonly_bg": "#1F2937", # Gray 800
    "color_input_readonly_text": "#9CA3AF", # Gray 400
    "color_combo_bg": "#111827",
    "color_progress_bg": "#374151", # Gray 700
    "color_popup_bg": "#1F2937",
    "color_popup_item_hover": "#7C2D12", # Orange 900
    "color_scrollbar_handle": "#4B5563", # Gray 600
    "color_scrollbar_handle_hover": "#6B7280", # Gray 500
    "color_accent": "#F97316", # Orange 500
    "color_accent_hover": "#FB923C", # Orange 400
    "color_accent_pressed": "#EA580C", # Orange 600
    "color_danger": "#EF4444",
    "color_danger_hover": "#F87171",
    "color_danger_pressed": "#DC2626",
    "color_success_bg": "#064E3B",
    "color_success_text": "#34D399",
    "color_warn_bg": "#451A03",
    "color_warn_text": "#FBBF24",
    "color_error_bg": "#450A0A",
    "color_error_text": "#F87171",
    "btn_sec_bg": "#374151",
    "btn_sec_text": "#E5E7EB",
    "btn_sec_border": "#4B5563",
    "btn_sec_hover": "#4B5563",
    "color_badge_bg": "#374151", # Gray 700
    "color_badge_border": "#4B5563", # Gray 600
    "color_btn_primary_text": "#FFFFFF",
}

# Current active tokens (default to Light)
UI_TOKENS = THEME_LIGHT.copy()

def load_config() -> dict:
    try:
        if CONFIG_PATH.exists():
            return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except Exception:
        pass
    return {"download_dir": ""}


def save_config(cfg: dict):
    try:
        CONFIG_PATH.write_text(
            json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8"
        )
    except Exception:
        pass


# ─────────────────────────────────────────────
# yt-dlp & ffmpeg 多种方式检测
# ─────────────────────────────────────────────
def _find_executable(name: str) -> list[tuple[str, str]]:
    """多种策略查找可执行文件，返回 [(来源描述, 路径), ...]"""
    candidates: list[tuple[str, str]] = []
    exe_suffix = ".exe" if sys.platform == "win32" else ""

    # ── 策略 0: PyInstaller 临时目录 (sys._MEIPASS) ──
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        meipass_path = Path(sys._MEIPASS) / (name + exe_suffix)
        if meipass_path.exists():
            candidates.append(("内置工具 (Bundled)", str(meipass_path)))

    # ── 策略 1: shutil.which — 系统 PATH 标准查找 ──
    w = shutil.which(name)
    if w:
        candidates.append(("系统 PATH", w))

    # ── 策略 2: 本脚本所在目录 ──
    if getattr(sys, "frozen", False):
        script_dir = Path(sys.executable).parent
    else:
        script_dir = Path(__file__).resolve().parent
    local = script_dir / (name + exe_suffix)
    if local.exists():
        candidates.append(("脚本同目录", str(local)))

    # ── 策略 3: Windows 常见安装路径 ──
    if sys.platform == "win32":
        win_search = [
            Path.home() / "AppData" / "Local" / "Programs",
            Path("C:/Program Files"),
            Path("C:/Program Files (x86)"),
            Path.home() / "scoop" / "shims",
            Path.home() / "scoop" / "bin",
            Path("C:/chocolatey" if Path("C:/chocolatey").exists() else "C:/ProgramData/chocolatey") / "bin",
        ]
        for base in win_search:
            if not base.is_dir():
                continue
            # 精确匹配
            exact = base / (name + exe_suffix)
            if exact.exists():
                candidates.append((f"Win路径: {base}", str(exact)))
            # 递归搜索（限制深度，避免太慢）
            try:
                for found in base.rglob(name + exe_suffix):
                    candidates.append((f"Win递归: {found.parent}", str(found)))
                    break  # 找到一个就够
            except (PermissionError, OSError):
                pass

    # ── 策略 4: macOS 常见路径 ──
    if sys.platform == "darwin":
        for p in [Path("/usr/local/bin"), Path("/opt/homebrew/bin")]:
            candidate = p / name
            if candidate.exists():
                candidates.append((f"macOS: {p}", str(candidate)))

    # ── 策略 5: Linux 常见路径 ──
    if sys.platform == "linux":
        for p in [Path("/usr/bin"), Path("/usr/local/bin"), Path("/snap/bin")]:
            candidate = p / name
            if candidate.exists():
                candidates.append((f"Linux: {p}", str(candidate)))

    # ── 策略 6: pip 模块检测（仅 yt-dlp，且仅在非打包环境下）──
    # 注意：如果已找到内置工具，则不需要再检测 pip 模块，以避免不必要的开销
    already_found_bundled = any(c[0] == "内置工具 (Bundled)" for c in candidates)
    
    if name == "yt-dlp" and not getattr(sys, "frozen", False) and not already_found_bundled:
        try:
            r = subprocess.run(
                [sys.executable, "-m", "pip", "show", "yt-dlp"],
                capture_output=True, text=True, timeout=5
            )
            if r.returncode == 0:
                candidates.append(("pip 模块 (python -m yt_dlp)", "__pip_module__"))
        except Exception:
            pass

    return candidates


def _run_version_cmd(cmd: list[str]) -> tuple[bool, str]:
    """执行 --version 命令并提取版本字符串"""
    try:
        # Windows 上防止弹出黑窗 (仅对 pythonw 启动有效，但 subprocess 仍需注意)
        startupinfo = None
        if sys.platform == "win32":
            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW

        r = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=10,
            startupinfo=startupinfo
        )
        combined = (r.stdout or "") + "\n" + (r.stderr or "")
        combined = combined.strip()

        if r.returncode != 0 and not combined:
            return False, ""

        for line in combined.splitlines():
            line = line.strip()
            if line:
                return True, line

        return r.returncode == 0, ""
    except Exception:
        return False, ""


def verify_executable(name: str, path: str) -> tuple[bool, str]:
    """验证可执行文件是否可用并返回版本信息"""

    if path == "__pip_module__":
        return _run_version_cmd([sys.executable, "-m", "yt_dlp", "--version"])

    if name == "ffmpeg":
        for flag in ["--version", "-version"]:
            ok, ver = _run_version_cmd([path, flag])
            if ok:
                m = re.search(r"version\s+([\d.a-zA-Z_-]+)", ver)
                if m:
                    return True, m.group(1)
                return True, ver
        return False, ""

    ok, ver = _run_version_cmd([path, "--version"])
    return ok, ver


def detect_tool(name: str) -> dict:
    """返回检测结果字典"""
    candidates = _find_executable(name)
    for source, path in candidates:
        ok, version = verify_executable(name, path)
        if ok:
            return {
                "found": True,
                "path": path,
                "version": version,
                "source": source,
            }
    return {"found": False, "path": "", "version": "", "source": "未找到"}


# ─────────────────────────────────────────────
# 获取视频信息线程
# ─────────────────────────────────────────────
class InfoWorker(QThread):
    finished_signal = pyqtSignal(dict)
    error_signal = pyqtSignal(str)
    
    def __init__(self, url: str, ytdlp_path: str):
        super().__init__()
        self.url = url
        self.ytdlp_path = ytdlp_path
        self.process = None
        
    def stop(self):
        if self.process and self.process.poll() is None:
            try:
                self.process.kill()
                self.process.wait()
            except Exception:
                pass

    def run(self):
        try:
            if self.ytdlp_path == "__pip_module__":
                cmd = [sys.executable, "-m", "yt_dlp"]
            else:
                cmd = [self.ytdlp_path]
            
            # -J = --dump-json
            cmd.extend(["-J", "--no-warnings"])
            # Add -- to prevent argument injection
            cmd.extend(["--", self.url])
            
            startupinfo = None
            if sys.platform == "win32":
                startupinfo = subprocess.STARTUPINFO()
                startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            
            self.process = subprocess.Popen(
                cmd, 
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True, 
                encoding='utf-8',
                errors='replace',
                startupinfo=startupinfo
            )
            
            stdout, stderr = self.process.communicate()
            
            if self.process.returncode != 0:
                err = stderr or stdout or "无法获取视频信息"
                raise Exception(err)
                
            data = json.loads(stdout)
            self.finished_signal.emit(data)
        except Exception as e:
            self.error_signal.emit(str(e))


# ─────────────────────────────────────────────
# 下载工作线程
# ─────────────────────────────────────────────
class DownloadWorker(QThread):
    log_signal = pyqtSignal(str)
    progress_signal = pyqtSignal(float)
    finished_signal = pyqtSignal(bool, str)

    def __init__(
        self, url: str, output_dir: str, ytdlp_path: str, 
        audio_only: bool, format_id: str = None, audio_quality: str = None,
        lang_code: str = "zh_CN",
        ffmpeg_path: str | None = None,
    ):
        super().__init__()
        self.url = url
        self.output_dir = output_dir
        self.ytdlp_path = ytdlp_path
        self.audio_only = audio_only
        self.format_id = format_id
        self.audio_quality = audio_quality
        self.lang_code = lang_code
        self.texts = TRANSLATIONS[lang_code]
        self.ffmpeg_path = ffmpeg_path
        self.process = None

    def stop(self):
        if self.process and self.process.poll() is None:
            try:
                self.process.kill()
                self.process.wait()
            except Exception:
                pass

    def run(self):
        try:
            self.log_signal.emit(f"{self.texts['log_start']}{self.url}")
            self.log_signal.emit(f"{self.texts['log_save']}{self.output_dir}")

            cmd = self._build_command()
            self.log_signal.emit(f"{self.texts['log_cmd']}\n")

            startupinfo = None
            if sys.platform == "win32":
                startupinfo = subprocess.STARTUPINFO()
                startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW

            self.process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                cwd=self.output_dir,
                startupinfo=startupinfo,
                encoding='utf-8',
                errors='replace'
            )

            percent_re = re.compile(r"(\d+(?:\.\d+)?)\s*%")
            for line in iter(self.process.stdout.readline, ""):
                line = line.rstrip()
                if not line:
                    continue
                # 简化日志输出，避免刷屏
                if "[download]" in line and "%" in line:
                    m = percent_re.search(line)
                    if m:
                        self.progress_signal.emit(float(m.group(1)))
                else:
                    self.log_signal.emit(line)

            self.process.wait()
            if self.process.returncode == 0:
                self.log_signal.emit(self.texts['log_success'])
                self.finished_signal.emit(True, "Success")
            else:
                self.log_signal.emit(
                    self.texts['log_fail'].format(self.process.returncode)
                )
                self.finished_signal.emit(False, "Failed")

        except Exception as e:
            self.log_signal.emit(f"{self.texts['log_exception']}{traceback.format_exc()}")
            self.finished_signal.emit(False, str(e))

    def _resolve_ffmpeg_location(self) -> str | None:
        """
        返回可用于传给 yt-dlp 的 --ffmpeg-location 的路径。
        该参数可以是 ffmpeg 可执行文件路径或其所在目录。
        """
        exe_suffix = ".exe" if sys.platform == "win32" else ""

        # 1) 优先使用主线程检测到的 ffmpeg 路径（最可靠）
        if self.ffmpeg_path:
            try:
                p = Path(self.ffmpeg_path)
                if p.exists():
                    return str(p)
            except Exception:
                pass

        # 2) PyInstaller onefile: ffmpeg.exe 会解压到 sys._MEIPASS 根目录
        if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
            meipass_ffmpeg = Path(sys._MEIPASS) / ("ffmpeg" + exe_suffix)
            if meipass_ffmpeg.exists():
                return str(meipass_ffmpeg)

        # 3) 与 exe 同目录 / 脚本同目录旁挂
        if getattr(sys, "frozen", False):
            base_dir = Path(sys.executable).parent
        else:
            base_dir = Path(__file__).resolve().parent
        local_ffmpeg = base_dir / ("ffmpeg" + exe_suffix)
        if local_ffmpeg.exists():
            return str(local_ffmpeg)

        # 4) 最后让 yt-dlp 自己去 PATH 找（不强制传参数，避免误导到无效目录）
        return None

    def _build_command(self) -> list[str]:
        if self.ytdlp_path == "__pip_module__":
            cmd_prefix = [sys.executable, "-m", "yt_dlp"]
        else:
            cmd_prefix = [self.ytdlp_path]

        out_tpl = os.path.join(
            self.output_dir, "%(title)s [%(id)s].%(ext)s"
        )
        
        cmd = cmd_prefix + [
            "--output", out_tpl,
            "--progress",
            "--no-color",
            "--no-playlist",
        ]
        ffmpeg_location = self._resolve_ffmpeg_location()
        if ffmpeg_location:
            cmd.extend(["--ffmpeg-location", ffmpeg_location])

        if self.audio_only:
            # 音频模式
            cmd.extend(["--extract-audio", "--audio-format", "mp3"])
            if self.audio_quality:
                cmd.extend(["--audio-quality", self.audio_quality])
            else:
                cmd.extend(["--audio-quality", "0"]) # Default best
            
            # Format selection for audio
            cmd.extend(["--format", "bestaudio/best"])
        else:
            # 视频模式
            if self.format_id:
                cmd.extend(["--format", f"{self.format_id}+bestaudio/best"])
            else:
                cmd.extend(["--format", "bestvideo+bestaudio/best"])
            
            cmd.extend(["--merge-output-format", "mp4"])
        
        # Add -- to prevent argument injection
        cmd.extend(["--", self.url])
        return cmd


# ─────────────────────────────────────────────
# yt-dlp 自动下载线程
# ─────────────────────────────────────────────
class YtDlpDownloader(QThread):
    finished_signal = pyqtSignal(bool, str)
    log_signal = pyqtSignal(str)

    def __init__(self, lang_code="zh_CN"):
        super().__init__()
        self.lang_code = lang_code
        self.texts = TRANSLATIONS[lang_code]

    def run(self):
        try:
            self.log_signal.emit(self.texts["dl_ytdlp_start"])
            url = "https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp.exe"
            
            # Determine save path (same dir as executable/script)
            if getattr(sys, "frozen", False):
                base_dir = os.path.dirname(sys.executable)
            else:
                base_dir = os.path.dirname(os.path.abspath(__file__))
            
            dest = os.path.join(base_dir, "yt-dlp.exe")
            
            # Create an unverified SSL context to avoid certificate errors
            ctx = ssl.create_default_context()
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE
            
            # Download using urlopen with the unverified context
            with urllib.request.urlopen(url, context=ctx) as response, open(dest, 'wb') as out_file:
                shutil.copyfileobj(response, out_file)
            
            self.log_signal.emit(self.texts["dl_ytdlp_success"])
            self.finished_signal.emit(True, dest)
            
        except Exception as e:
            self.log_signal.emit(f"{self.texts['dl_ytdlp_fail']}{str(e)}")
            self.finished_signal.emit(False, str(e))


# ─────────────────────────────────────────────
# 主界面
# ─────────────────────────────────────────────
class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.config = load_config()
        self.ytdlp_info: dict = {}
        self.ffmpeg_info: dict = {}
        self.worker: DownloadWorker | None = None
        self.info_worker: InfoWorker | None = None
        self.dl_worker: YtDlpDownloader | None = None
        self.fetched_formats = []
        
        # 语言设置 (默认中文)
        self.current_lang = "zh_CN"
        
        self._setup_ui()
        self._detect_tools()

    def _format_tool_diag(self) -> str:
        """生成可复制的诊断信息（便于排查打包/杀软/路径问题）"""
        frozen = getattr(sys, "frozen", False)
        meipass = getattr(sys, "_MEIPASS", "")
        return "\n".join(
            [
                "=== UniversalDownloader Diagnostic ===",
                f"frozen: {frozen}",
                f"sys.executable: {sys.executable}",
                f"sys._MEIPASS: {meipass}",
                "",
                f"yt-dlp found: {self.ytdlp_info.get('found')}",
                f"yt-dlp source: {self.ytdlp_info.get('source', '')}",
                f"yt-dlp path: {self.ytdlp_info.get('path', '')}",
                f"yt-dlp version: {self.ytdlp_info.get('version', '')}",
                "",
                f"ffmpeg found: {self.ffmpeg_info.get('found')}",
                f"ffmpeg source: {self.ffmpeg_info.get('source', '')}",
                f"ffmpeg path: {self.ffmpeg_info.get('path', '')}",
                f"ffmpeg version: {self.ffmpeg_info.get('version', '')}",
            ]
        )

    def _post_detect_diagnostics(self):
        """检测后自检：给出更明确的缺失原因与建议，避免用户无从下手。"""
        frozen = getattr(sys, "frozen", False)
        texts = TRANSLATIONS[self.current_lang]

        # 将检测结果写入日志（用户可见，便于反馈问题）
        if self.ytdlp_info.get("found"):
            self._log(
                f"✅ yt-dlp: {self.ytdlp_info.get('version','')}  "
                f"({self.ytdlp_info.get('source','')})"
            )
        else:
            self._log("❌ yt-dlp: 未检测到")

        if self.ffmpeg_info.get("found"):
            self._log(
                f"✅ ffmpeg: {self.ffmpeg_info.get('version','')}  "
                f"({self.ffmpeg_info.get('source','')})"
            )
        else:
            self._log("⚠️ ffmpeg: 未检测到（仅影响音视频合并/转码）")

        # 在打包环境里缺失工具通常是：没打进去，或被杀软隔离
        if frozen and (not self.ytdlp_info.get("found") or not self.ffmpeg_info.get("found")):
            missing = []
            if not self.ytdlp_info.get("found"):
                missing.append("yt-dlp.exe")
            if not self.ffmpeg_info.get("found"):
                missing.append("ffmpeg.exe")

            diag = self._format_tool_diag()
            msg_lines = [
                "检测到运行环境缺少必要工具。",
                "",
                f"缺失: {', '.join(missing)}",
                "",
                "这通常由以下原因导致：",
                "1) 打包时未把工具加入 exe（PyInstaller binaries/--add-binary 未生效）",
                "2) 工具已打包，但被杀毒软件/Windows Defender 隔离删除",
                "3) 运行权限受限，onefile 解包失败（临时目录不可写）",
                "",
                "解决建议：",
                "A) 优先重新用 build_bundled.py 或带 binaries 的 spec 打包，并确认 ffmpeg.exe/yt-dlp.exe 在工程根目录",
                "B) 将本程序加入杀软白名单，或在隔离区恢复被拦截文件",
                "C) 尝试以普通桌面环境运行（避免受限沙箱/公司终端策略）",
                "",
                "诊断信息（请复制给开发者）：",
                diag,
            ]
            QMessageBox.warning(self, texts["status_warn"], "\n".join(msg_lines))

        # 非打包环境：缺 yt-dlp 时提示可点击下载
        if not frozen and (not self.ytdlp_info.get("found")):
            self._log(texts["log_no_ytdlp"])

    # ── 构建 UI ──
    def _setup_ui(self):
        self.setWindowTitle("YouTube Downloader")
        self.setMinimumSize(850, 900)  # 适当减小初始高度
        self.setStyleSheet(self._stylesheet())
        self.setAcceptDrops(True)

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ========== 顶部 Header ==========
        header = QFrame()
        header.setObjectName("header")
        header.setFixedHeight(80)
        h_layout = QVBoxLayout(header)
        h_layout.setContentsMargins(20, 10, 20, 10)
        h_layout.setSpacing(5)
        
        # 右上角按钮容器
        top_bar = QHBoxLayout()
        top_bar.addStretch()
        
        self.theme_btn = QPushButton("🌙")
        self.theme_btn.setObjectName("btnText")
        self.theme_btn.setFixedSize(40, 30)
        self.theme_btn.clicked.connect(self._toggle_theme)
        top_bar.addWidget(self.theme_btn)

        self.lang_btn = QPushButton("English")
        self.lang_btn.setObjectName("btnText")
        self.lang_btn.setFixedSize(70, 30)
        self.lang_btn.clicked.connect(self._toggle_language)
        top_bar.addWidget(self.lang_btn)
        h_layout.addLayout(top_bar)

        self.title_lbl = QLabel("YouTube 视频下载器")
        self.title_lbl.setObjectName("headerTitle")
        self.title_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        h_layout.addWidget(self.title_lbl)

        root.addWidget(header)

        # ========== 工具状态栏 ==========
        status_bar = QFrame()
        status_bar.setObjectName("statusBar")
        status_bar.setFixedHeight(40)
        s_layout = QHBoxLayout(status_bar)
        s_layout.setContentsMargins(20, 5, 20, 5)
        s_layout.setSpacing(15)
        s_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.ytdlp_badge = QLabel("⏳ 检测中…")
        self.ytdlp_badge.setObjectName("badge")
        self.ffmpeg_badge = QLabel("⏳ 检测中…")
        self.ffmpeg_badge.setObjectName("badge")

        s_layout.addWidget(self.ytdlp_badge)
        s_layout.addWidget(self.ffmpeg_badge)
        
        root.addWidget(status_bar)

        # ========== 主分割器 (Card vs Log) ==========
        splitter = QSplitter(Qt.Orientation.Vertical)
        splitter.setObjectName("mainSplitter")
        splitter.setChildrenCollapsible(False)
        
        # ========== 主卡片容器 ==========
        card_container = QWidget()
        card_container_layout = QVBoxLayout(card_container)
        card_container_layout.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter)
        card_container_layout.setContentsMargins(0, 20, 0, 20)

        card = QFrame()
        card.setObjectName("card")
        card.setFixedWidth(800)  # 使用固定宽度而非最大宽度
        card.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Preferred)
        
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(32)
        shadow.setColor(QColor(0, 0, 0, 30))
        shadow.setOffset(0, 8)
        card.setGraphicsEffect(shadow)
        
        c_layout = QVBoxLayout(card)
        c_layout.setContentsMargins(25, 20, 25, 20)
        c_layout.setSpacing(15)

        # ===== 1. 链接输入区 =====
        self.lbl_video_url = self._section_label("VIDEO URL")
        c_layout.addWidget(self.lbl_video_url)
        
        url_row = QHBoxLayout()
        url_row.setSpacing(10)
        
        self.url_input = QLineEdit()
        self.url_input.setObjectName("textInput")
        self.url_input.setFixedHeight(45)
        self.url_input.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.url_input.returnPressed.connect(self._fetch_info)
        url_row.addWidget(self.url_input, 1)

        self.paste_btn = QPushButton("Paste")
        self.paste_btn.setObjectName("btnSecondary")
        self.paste_btn.setFixedHeight(45)
        self.paste_btn.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        self.paste_btn.clicked.connect(self._paste_url)
        url_row.addWidget(self.paste_btn)

        self.clear_url_btn = QPushButton("Clear")
        self.clear_url_btn.setObjectName("btnSecondary")
        self.clear_url_btn.setFixedHeight(45)
        self.clear_url_btn.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        self.clear_url_btn.clicked.connect(lambda: self.url_input.setText(""))
        url_row.addWidget(self.clear_url_btn)
        
        self.fetch_btn = QPushButton("Fetch Info")
        self.fetch_btn.setObjectName("btnSecondary")
        self.fetch_btn.setFixedHeight(45)
        self.fetch_btn.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        self.fetch_btn.clicked.connect(self._fetch_info)
        url_row.addWidget(self.fetch_btn)
        
        c_layout.addLayout(url_row)

        # ===== 2. 选项区 =====
        self.lbl_options = self._section_label("OPTIONS")
        c_layout.addWidget(self.lbl_options)
        
        self.audio_only_cb = QCheckBox("Audio Only (MP3)")
        self.audio_only_cb.setObjectName("optionCheck")
        self.audio_only_cb.setFixedHeight(35)
        self.audio_only_cb.toggled.connect(self._update_quality_ui)
        c_layout.addWidget(self.audio_only_cb)
        
        # 质量选择
        quality_row = QHBoxLayout()
        quality_row.setSpacing(20)
        
        # 视频质量
        v_layout = QVBoxLayout()
        v_layout.setSpacing(5)
        self.lbl_video_quality = QLabel("Video Quality")
        self.lbl_video_quality.setObjectName("fieldLabel")
        self.video_quality_combo = QComboBox()
        self.video_quality_combo.setObjectName("combo")
        self.video_quality_combo.setFixedHeight(40)
        self.video_quality_combo.addItem("Best Available", "best")
        v_layout.addWidget(self.lbl_video_quality)
        v_layout.addWidget(self.video_quality_combo)
        quality_row.addLayout(v_layout, 1) # Ratio 1
        
        # 音频质量
        a_layout = QVBoxLayout()
        a_layout.setSpacing(5)
        self.lbl_audio_bitrate = QLabel("Audio Bitrate")
        self.lbl_audio_bitrate.setObjectName("fieldLabel")
        self.audio_quality_combo = QComboBox()
        self.audio_quality_combo.setObjectName("combo")
        self.audio_quality_combo.setFixedHeight(40)
        self.audio_quality_combo.addItem("Best (VBR 0)", "0")
        self.audio_quality_combo.addItem("320 kbps", "320K")
        self.audio_quality_combo.addItem("256 kbps", "256K")
        self.audio_quality_combo.addItem("192 kbps", "192K")
        self.audio_quality_combo.addItem("128 kbps", "128K")
        a_layout.addWidget(self.lbl_audio_bitrate)
        a_layout.addWidget(self.audio_quality_combo)
        quality_row.addLayout(a_layout, 1) # Ratio 1
        
        c_layout.addLayout(quality_row)

        # ===== 3. 保存位置 =====
        c_layout.addSpacing(25) # Add spacing to move label down
        self.lbl_save_to = self._section_label("SAVE TO")
        c_layout.addWidget(self.lbl_save_to)
        
        dir_row = QHBoxLayout()
        dir_row.setSpacing(10)
        
        self.dir_input = QLineEdit()
        self.dir_input.setObjectName("textInput")
        self.dir_input.setReadOnly(True)
        self.dir_input.setFixedHeight(45)
        self.dir_input.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        if self.config.get("download_dir"):
            self.dir_input.setText(self.config["download_dir"])
        dir_row.addWidget(self.dir_input)

        self.browse_btn = QPushButton("Browse")
        self.browse_btn.setObjectName("btnSecondary")
        self.browse_btn.setFixedHeight(45)
        self.browse_btn.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        self.browse_btn.clicked.connect(self._browse_dir)
        dir_row.addWidget(self.browse_btn)

        self.open_folder_btn = QPushButton("Open")
        self.open_folder_btn.setObjectName("btnSecondary")
        self.open_folder_btn.setFixedHeight(45)
        self.open_folder_btn.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        self.open_folder_btn.clicked.connect(self._open_download_folder)
        dir_row.addWidget(self.open_folder_btn)
        
        c_layout.addLayout(dir_row)

        # ===== 4. 操作按钮 =====
        action_row = QHBoxLayout()
        action_row.setSpacing(20)
        action_row.setContentsMargins(0, 10, 0, 10)

        self.download_btn = QPushButton("Download Video")
        self.download_btn.setObjectName("btnPrimary")
        self.download_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.download_btn.setFixedHeight(50)
        self.download_btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.download_btn.clicked.connect(self._start_download)
        action_row.addWidget(self.download_btn, 3)

        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.setObjectName("btnDanger")
        self.cancel_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.cancel_btn.setFixedHeight(50)
        self.cancel_btn.setEnabled(False)
        self.cancel_btn.clicked.connect(self._cancel_download)
        action_row.addWidget(self.cancel_btn, 1)
        
        c_layout.addLayout(action_row)

        # ===== 5. 进度与状态 =====
        self.progress_bar = QProgressBar()
        self.progress_bar.setObjectName("dlProgress")
        self.progress_bar.setFixedHeight(8)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setVisible(False)
        c_layout.addWidget(self.progress_bar)
        
        status_row = QHBoxLayout()
        self.status_lbl = QLabel("Ready")
        self.status_lbl.setObjectName("statusText")
        status_row.addWidget(self.status_lbl)
        
        self.pct_lbl = QLabel("")
        self.pct_lbl.setObjectName("statusText")
        self.pct_lbl.setAlignment(Qt.AlignmentFlag.AlignRight)
        status_row.addWidget(self.pct_lbl)
        
        c_layout.addLayout(status_row)
        
        # 添加卡片到容器
        card_container_layout.addWidget(card)
        splitter.addWidget(card_container)

        # ========== 日志区域 ==========
        log_frame = QFrame()
        log_frame.setFixedWidth(800)
        
        log_layout = QVBoxLayout(log_frame)
        log_layout.setContentsMargins(0, 0, 0, 0)
        log_layout.setSpacing(12)  # Increased spacing from 5 to 12

        log_tools = QHBoxLayout()
        log_tools.setContentsMargins(0, 0, 0, 5) # Add bottom padding to lift buttons visually away from log area
        self.log_title = QLabel("LOG")
        self.log_title.setObjectName("sectionLabel")
        log_tools.addWidget(self.log_title)
        log_tools.addStretch()
        
        self.copy_log_btn = QPushButton("Copy")
        self.copy_log_btn.setObjectName("btnSecondary")
        self.copy_log_btn.setFixedHeight(30)
        self.copy_log_btn.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        self.copy_log_btn.clicked.connect(self._copy_log)
        log_tools.addWidget(self.copy_log_btn)
        
        self.clear_log_btn = QPushButton("Clear")
        self.clear_log_btn.setObjectName("btnSecondary")
        self.clear_log_btn.setFixedHeight(30)
        self.clear_log_btn.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        self.clear_log_btn.clicked.connect(self._clear_log)
        log_tools.addWidget(self.clear_log_btn)
        
        log_layout.addLayout(log_tools)
        
        self.log_area = QTextEdit()
        self.log_area.setObjectName("logArea")
        self.log_area.setReadOnly(True)
        log_layout.addWidget(self.log_area)
        
        # 日志容器（居中）
        log_container = QWidget()
        log_c_layout = QVBoxLayout(log_container)
        log_c_layout.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter)
        log_c_layout.addWidget(log_frame)
        
        splitter.addWidget(log_container)
        splitter.setStretchFactor(0, 3)
        splitter.setStretchFactor(1, 1)
        
        root.addWidget(splitter)

        # ========== 底栏 ==========
        self.f_label = QLabel("v2.3 · 万能视频下载器")
        self.f_label.setObjectName("footerText")
        self.f_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.f_label.setFixedHeight(30)
        root.addWidget(self.f_label)
        
        # 初始状态
        self._retranslate_ui()
        self._update_quality_ui()
        self._set_status(TRANSLATIONS[self.current_lang]["status_ready"])

    def _section_label(self, text: str) -> QLabel:
        lbl = QLabel(text)
        lbl.setObjectName("sectionLabel")
        lbl.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        lbl.setMinimumHeight(UI_TOKENS["space_4"])
        return lbl
    
    def _toggle_theme(self):
        global UI_TOKENS
        if UI_TOKENS == THEME_LIGHT:
            UI_TOKENS.clear()
            UI_TOKENS.update(THEME_DARK)
            self.theme_btn.setText("☀️")
        else:
            UI_TOKENS.clear()
            UI_TOKENS.update(THEME_LIGHT)
            self.theme_btn.setText("🌙")
        
        # Reload stylesheet
        self.setStyleSheet(self._stylesheet())

    def _retranslate_ui(self):
        texts = TRANSLATIONS[self.current_lang]
        
        self.setWindowTitle(texts["title"])
        self.title_lbl.setText(texts["header_title"])
        self.lang_btn.setText(texts["switch_lang"])
        
        self.lbl_video_url.setText(texts["video_url_label"])
        self.url_input.setPlaceholderText(texts["url_placeholder"])
        self.paste_btn.setText(texts["paste_btn"])
        self.clear_url_btn.setText(texts["clear_url_btn"])
        self.fetch_btn.setText(texts["fetch_btn"])
        
        self.lbl_options.setText(texts["options_label"])
        self.audio_only_cb.setText(texts["audio_only"])
        self.lbl_video_quality.setText(texts["video_quality_label"])
        self.lbl_audio_bitrate.setText(texts["audio_bitrate_label"])
        
        # Update combo box "Best Available" text safely
        self.video_quality_combo.setItemText(0, texts["best_available"])
        self.audio_quality_combo.setItemText(0, texts["audio_best"])
        
        self.lbl_save_to.setText(texts["save_to_label"])
        self.dir_input.setPlaceholderText(texts["dir_placeholder"])
        self.browse_btn.setText(texts["browse_btn"])
        self.open_folder_btn.setText(texts["open_folder_btn"])
        
        if self.audio_only_cb.isChecked():
            self.download_btn.setText(texts["download_audio_btn"])
        else:
            self.download_btn.setText(texts["download_video_btn"])

        self.cancel_btn.setText(texts["cancel_btn"])
        self.clear_log_btn.setText(texts["clear_log_btn"])
        self.copy_log_btn.setText(texts["copy_log_btn"])
        # status label text stays as current state; do not reset here
            
        self.f_label.setText(texts["footer"])
        
        # 刷新 Badges 如果它们显示的是默认文本
        self._refresh_badges()

    def _toggle_language(self):
        if self.current_lang == "zh_CN":
            self.current_lang = "en_US"
        else:
            self.current_lang = "zh_CN"
        self._retranslate_ui()

    def _update_quality_ui(self):
        is_audio = self.audio_only_cb.isChecked()
        self.video_quality_combo.setEnabled(not is_audio)
        self.audio_quality_combo.setEnabled(is_audio)
        
        texts = TRANSLATIONS[self.current_lang]
        if is_audio:
            self.download_btn.setText(texts["download_audio_btn"])
        else:
            self.download_btn.setText(texts["download_video_btn"])

    def _set_status(self, text: str, pct: float | None = None):
        self.status_lbl.setText(text)
        if pct is None:
            self.pct_lbl.setText("")
        else:
            self.pct_lbl.setText(f"{pct:.1f}%")

    def _clear_log(self):
        self.log_area.clear()

    def _copy_log(self):
        QApplication.clipboard().setText(self.log_area.toPlainText())
        # 轻量提示（不弹窗）
        self._log(TRANSLATIONS[self.current_lang]["log_copied"])

    def _open_download_folder(self):
        path = self.dir_input.text().strip() or self.config.get("download_dir", "")
        if not path:
            return
        try:
            if sys.platform == "win32":
                os.startfile(path)  # type: ignore[attr-defined]
            elif sys.platform == "darwin":
                subprocess.Popen(["open", path])
            else:
                subprocess.Popen(["xdg-open", path])
        except Exception as e:
            self._log(f"❌ Failed to open folder: {e}")

    def _cancel_download(self):
        if self.worker and self.worker.isRunning():
            self._log(TRANSLATIONS[self.current_lang]["log_cancel_requested"])
            self.worker.stop()
        self.cancel_btn.setEnabled(False)

    # ── 检测 ──
    def _detect_tools(self):
        QTimer.singleShot(150, self._do_detect)

    def _do_detect(self):
        self.ytdlp_info = detect_tool("yt-dlp")
        self.ffmpeg_info = detect_tool("ffmpeg")
        self._refresh_badges()
        self._post_detect_diagnostics()

    def _refresh_badges(self):
        texts = TRANSLATIONS[self.current_lang]
        
        # yt-dlp
        if self.ytdlp_info.get("found"):
            ver = self.ytdlp_info["version"]
            src = self.ytdlp_info["source"]
            self.ytdlp_badge.setText(f"yt-dlp {ver}")
            self.ytdlp_badge.setToolTip(f"Source: {src}\nPath: {self.ytdlp_info['path']}")
            self.ytdlp_badge.setProperty("status", "ok")
            self.ytdlp_badge.setCursor(Qt.CursorShape.ArrowCursor)
            try:
                self.ytdlp_badge.clicked.disconnect()
            except:
                pass
        else:
            self.ytdlp_badge.setText(texts["yt_dlp_missing"])
            self.ytdlp_badge.setProperty("status", "error")
            self.ytdlp_badge.setToolTip(
                "Click to Auto-Download yt-dlp"
            )
            self.ytdlp_badge.setCursor(Qt.CursorShape.PointingHandCursor)
            # Make label clickable effectively
            self.ytdlp_badge.mousePressEvent = self._on_ytdlp_badge_click
            
        self.ytdlp_badge.style().unpolish(self.ytdlp_badge)
        self.ytdlp_badge.style().polish(self.ytdlp_badge)

        # ffmpeg
        if self.ffmpeg_info.get("found"):
            ver = self.ffmpeg_info["version"]
            src = self.ffmpeg_info["source"]
            self.ffmpeg_badge.setText(f"ffmpeg {ver}")
            self.ffmpeg_badge.setToolTip(f"Source: {src}\nPath: {self.ffmpeg_info['path']}")
            self.ffmpeg_badge.setProperty("status", "ok")
        else:
            self.ffmpeg_badge.setText(texts["ffmpeg_missing"])
            self.ffmpeg_badge.setProperty("status", "warn")
            self.ffmpeg_badge.setToolTip(
                "ffmpeg missing.\nMerge will fail."
            )
        self.ffmpeg_badge.style().unpolish(self.ffmpeg_badge)
        self.ffmpeg_badge.style().polish(self.ffmpeg_badge)

    def _on_ytdlp_badge_click(self, event):
        if not self.ytdlp_info.get("found"):
            self._download_ytdlp()

    def _download_ytdlp(self):
        if self.dl_worker and self.dl_worker.isRunning():
            return
            
        self.dl_worker = YtDlpDownloader(self.current_lang)
        self.dl_worker.log_signal.connect(self._log)
        self.dl_worker.finished_signal.connect(self._on_ytdlp_downloaded)
        self.dl_worker.start()
        
    def _on_ytdlp_downloaded(self, success, path):
        if success:
            self._log(f"yt-dlp saved to: {path}")
            # Refresh detection
            self._do_detect()
        else:
            QMessageBox.warning(self, "Download Failed", f"Failed to download yt-dlp: {path}")

    # ── 事件 ──
    def _paste_url(self):
        texts = TRANSLATIONS[self.current_lang]
        text = QApplication.clipboard().text().strip()
        if text:
            self.url_input.setText(text)
            self._log(texts["log_pasted"])

    def _browse_dir(self):
        texts = TRANSLATIONS[self.current_lang]
        start = self.config.get("download_dir") or str(Path.home())
        d = QFileDialog.getExistingDirectory(self, texts["dir_placeholder"], start)
        if d:
            self.dir_input.setText(d)
            self.config["download_dir"] = d
            save_config(self.config)
            self._log(f"{texts['log_folder']}{d}")

    def _fetch_info(self):
        texts = TRANSLATIONS[self.current_lang]
        url = self.url_input.text().strip()
        if not url:
            self._log(texts["log_no_url"])
            return
        
        if not self.ytdlp_info.get("found"):
            self._log(texts["log_no_ytdlp"])
            return

        self.fetch_btn.setEnabled(False)
        self.fetch_btn.setText(texts["fetching_btn"])
        self.url_input.setEnabled(False)
        self._log(texts["log_fetching"])
        self._set_status(texts["status_fetching"])
        
        try:
            self.info_worker = InfoWorker(url, self.ytdlp_info["path"])
            self.info_worker.finished_signal.connect(self._on_info_fetched)
            self.info_worker.error_signal.connect(self._on_info_error)
            self.info_worker.start()
        except Exception as e:
            self._on_info_error(str(e))
        
    def _is_blocked_platform(self, url: str) -> bool:
        """检测 URL 是否属于被墙平台"""
        blocked_domains = [
            "youtube.com", "youtu.be",
            "vimeo.com",
            "facebook.com", "fb.watch",
            "instagram.com",
            "twitter.com", "x.com",
            "twitch.tv",
            "t.me"
        ]
        return any(domain in url.lower() for domain in blocked_domains)

    def closeEvent(self, event):
        """关闭窗口时清理线程和子进程"""
        if self.worker and self.worker.isRunning():
            self.worker.stop()
            self.worker.wait()
        if self.info_worker and self.info_worker.isRunning():
            self.info_worker.stop()
            self.info_worker.wait()
        if self.dl_worker and self.dl_worker.isRunning():
            self.dl_worker.terminate()
            self.dl_worker.wait()
        event.accept()

    def _on_info_fetched(self, data: dict):
        texts = TRANSLATIONS[self.current_lang]
        self.fetch_btn.setEnabled(True)
        self.fetch_btn.setText(texts["fetch_btn"])
        self.url_input.setEnabled(True)
        self._set_status(texts["status_ready"])
        
        title = data.get("title", "Unknown Title")
        self._log(f"{texts['log_found']}{title}")
        
        # 解析格式
        formats = data.get("formats", [])
        heights = set()
        for f in formats:
            h = f.get("height")
            vcodec = f.get("vcodec")
            if h and vcodec and vcodec != "none":
                heights.add(h)
        
        sorted_heights = sorted(list(heights), reverse=True)
        
        # 更新 Combo
        self.video_quality_combo.clear()
        self.video_quality_combo.addItem(texts["best_available"], "best")
        for h in sorted_heights:
            self.video_quality_combo.addItem(f"{h}p", str(h))
            
        self._log(texts["log_options"].format(len(sorted_heights)))
        
        if not self.audio_only_cb.isChecked():
            self.video_quality_combo.showPopup()

    def _on_info_error(self, err: str):
        texts = TRANSLATIONS[self.current_lang]
        self.fetch_btn.setEnabled(True)
        self.fetch_btn.setText(texts["fetch_btn"])
        self.url_input.setEnabled(True)
        self._log(f"{texts['log_error']}{err}")
        self._set_status(texts["status_failed"])
        
        # Check for blocked platform on error
        url = self.url_input.text().strip()
        if self._is_blocked_platform(url):
             self._log(f"\n{texts['vpn_hint']}")
             QMessageBox.warning(self, texts["status_warn"], texts["vpn_hint"])

    def _start_download(self):
        texts = TRANSLATIONS[self.current_lang]
        if self.worker and self.worker.isRunning():
            self._log(texts["log_dl_progress"])
            return

        url = self.url_input.text().strip()
        if not url:
            self._log(texts["log_no_url"])
            return
        if not self.ytdlp_info.get("found"):
            self._log(texts["log_no_ytdlp"])
            return

        out_dir = self.dir_input.text().strip()
        if not out_dir:
            d = QFileDialog.getExistingDirectory(
                self, texts["dir_placeholder"], str(Path.home())
            )
            if not d:
                self._log(texts["log_no_folder"])
                return
            out_dir = d
            self.dir_input.setText(d)
            self.config["download_dir"] = d
            save_config(self.config)

        os.makedirs(out_dir, exist_ok=True)

        self.progress_bar.setValue(0)
        self.progress_bar.setVisible(True)
        self.download_btn.setEnabled(False)
        self.download_btn.setText(texts["downloading_btn"])
        self.fetch_btn.setEnabled(False)
        self.cancel_btn.setEnabled(True)
        self._set_status(texts["status_downloading"], 0.0)
        self._log("\n" + "─" * 40)

        audio_only = self.audio_only_cb.isChecked()
        format_id = None
        audio_quality = None
        
        if audio_only:
            audio_quality = self.audio_quality_combo.currentData()
        else:
            val = self.video_quality_combo.currentData()
            if val and val != "best":
                format_id = f"bestvideo[height={val}]"
        
        try:
            self.worker = DownloadWorker(
                url=url,
                output_dir=out_dir,
                ytdlp_path=self.ytdlp_info["path"],
                audio_only=audio_only,
                format_id=format_id,
                audio_quality=audio_quality,
                lang_code=self.current_lang,
                ffmpeg_path=self.ffmpeg_info.get("path") if self.ffmpeg_info else None,
            )
            self.worker.log_signal.connect(self._log)
            self.worker.progress_signal.connect(self._on_progress)
            self.worker.finished_signal.connect(self._on_finished)
            self.worker.start()
        except Exception as e:
            self._log(f"{texts['log_exception']}{str(e)}")
            self.download_btn.setEnabled(True)
            self.fetch_btn.setEnabled(True)
            self.progress_bar.setVisible(False)

    def _log(self, text: str):
        self.log_area.append(text)
        self.log_area.verticalScrollBar().setValue(
            self.log_area.verticalScrollBar().maximum()
        )

    def _on_progress(self, pct: float):
        self.progress_bar.setValue(int(pct))
        self._set_status(TRANSLATIONS[self.current_lang]["status_downloading"], pct)

    def _on_finished(self, success: bool, _msg: str):
        self.download_btn.setEnabled(True)
        self.fetch_btn.setEnabled(True)
        self.cancel_btn.setEnabled(False)
        self._update_quality_ui()
        if success:
            self.progress_bar.setValue(100)
            self._set_status(TRANSLATIONS[self.current_lang]["status_done"], 100.0)
            QTimer.singleShot(1400, lambda: self.progress_bar.setVisible(False))
        else:
            self.progress_bar.setVisible(False)
            self._set_status(TRANSLATIONS[self.current_lang]["status_failed"])
            
            # Check for blocked platform on failure
            url = self.url_input.text().strip()
            if self._is_blocked_platform(url):
                 texts = TRANSLATIONS[self.current_lang]
                 self._log(f"\n{texts['vpn_hint']}")
                 QMessageBox.warning(self, texts["status_warn"], texts["vpn_hint"])

    def dragEnterEvent(self, event):
        try:
            md = event.mimeData()
            if md and md.hasText():
                event.acceptProposedAction()
            else:
                event.ignore()
        except Exception:
            event.ignore()

    def dropEvent(self, event):
        try:
            md = event.mimeData()
            if not md:
                return
            text = (md.text() or "").strip()
            if text:
                self.url_input.setText(text)
                self._log(TRANSLATIONS[self.current_lang]["log_url_dropped"])
        except Exception:
            pass
    # ──────────────────────────────────────────
    # 样式表 — Claude Inspired
    # ──────────────────────────────────────────
    def _stylesheet(self) -> str:
        t = UI_TOKENS
        qss = Template("""
        /* ═══════════════════════════════════════
           GLOBAL & BACKGROUND
        ═══════════════════════════════════════ */
        QWidget {
            background-color: $color_bg;
            color: $color_text;
            font-family: 'Microsoft YaHei UI', 'Microsoft YaHei', 'Segoe UI', 'Inter', system-ui, sans-serif;
            font-size: $font_bodypt;
        }

        /* ═══════════════════════════════════════
           HEADER
        ═══════════════════════════════════════ */
        #header {
            background-color: transparent;
            border: none;
        }
        #headerTitle {
            font-family: 'Microsoft YaHei UI', 'Microsoft YaHei', 'Segoe UI', 'Inter', system-ui, sans-serif;
            font-size: $font_h1pt;
            font-weight: 600;
            color: $color_text;
        }

        /* ═══════════════════════════════════════
           STATUS BAR & BADGES
        ═══════════════════════════════════════ */
        #statusBar {
            background-color: transparent;
        }
        #badge {
            font-size: $font_captionpt;
            font-weight: 600;
            padding: $space_1px $space_3px;
            border-radius: $radius_lgpx;
            background-color: $color_badge_bg;
            color: $color_text_muted;
            border: 1px solid $color_badge_border;
        }
        #badge[status="ok"] {
            background-color: $color_success_bg;
            color: $color_success_text;
            border: 1px solid $color_success_text;
        }
        #badge[status="error"] {
            background-color: $color_error_bg;
            color: $color_error_text;
            border: 1px solid $color_error_text;
        }
        #badge[status="warn"] {
            background-color: $color_warn_bg;
            color: $color_warn_text;
            border: 1px solid $color_warn_text;
        }

        /* ═══════════════════════════════════════
           CARD CONTAINER
        ═══════════════════════════════════════ */
        #card {
            background-color: $color_surface;
            border-radius: $radius_xlpx;
            border: 1px solid $color_border;
        }

        /* ═══════════════════════════════════════
           LABELS
        ═══════════════════════════════════════ */
        #sectionLabel {
            font-size: $font_labelpt;
            font-weight: 700;
            color: $color_text_muted;
            padding-bottom: $space_1px;
        }
        #fieldLabel {
            font-size: $font_bodypt;
            font-weight: 600;
            color: $color_text_muted;
            padding-bottom: $space_1px;
        }

        /* ═══════════════════════════════════════
           INPUTS
        ═══════════════════════════════════════ */
        #textInput {
            background-color: $color_input_bg;
            border: 1px solid $color_border;
            border-radius: $radius_mdpx;
            min-height: $control_heightpx;
            padding: $space_1px $space_3px;
            color: $color_text;
            font-size: $font_bodypt;
        }
        #textInput:focus {
            background-color: $color_input_bg;
            border: 1px solid $color_accent;
        }
        #textInput::placeholder {
            color: $color_input_placeholder;
        }
        #textInput[readOnly="true"] {
            background-color: $color_input_readonly_bg;
            color: $color_input_readonly_text;
            border: 1px solid $color_border;
        }

        /* ═══════════════════════════════════════
           BUTTONS
        ═══════════════════════════════════════ */
        #btnPrimary {
            background-color: $color_accent;
            border: none;
            border-radius: $radius_lgpx;
            min-height: $control_height_lgpx;
            padding: 0px $space_4px;
            color: $color_btn_primary_text;
            font-size: $font_h2pt;
            font-weight: 600;
            min-width: 80px;
        }
        #btnPrimary:hover {
            background-color: $color_accent_hover;
        }
        #btnPrimary:pressed {
            background-color: $color_accent_pressed;
        }
        #btnPrimary:disabled {
            background-color: $color_border;
            color: $color_text_muted;
        }

        #btnDanger {
            background-color: $color_surface;
            border: 1px solid $color_danger;
            border-radius: $radius_lgpx;
            min-height: $control_height_lgpx;
            padding: 0px $space_4px;
            color: $color_danger;
            font-size: $font_h2pt;
            font-weight: 700;
            min-width: 80px;
        }
        #btnDanger:hover {
            background-color: $color_error_bg;
            border-color: $color_danger_hover;
        }
        #btnDanger:pressed {
            background-color: $color_error_bg;
        }
        #btnDanger:disabled {
            color: $color_text_muted;
            border-color: $color_border;
        }

        #btnSecondary {
            background-color: $btn_sec_bg;
            border: 1px solid $btn_sec_border;
            border-radius: $radius_mdpx;
            min-height: $control_heightpx;
            padding: 0px $space_4px;
            color: $btn_sec_text;
            font-size: $font_h2pt;
            font-weight: 600;
            min-width: 80px;
        }
        #btnSecondary:hover {
            background-color: $btn_sec_hover;
            border-color: $color_border;
            color: $color_text;
        }
        #btnSecondary:pressed {
            background-color: $color_border;
        }
        #btnSecondary:disabled {
            color: $color_text_muted;
            border-color: $color_border;
        }
        
        #btnText {
            background: transparent;
            border: none;
            color: $color_text_muted;
            font-size: $font_h2pt;
            font-weight: 500;
        }
        #btnText:hover {
            color: $color_accent;
        }

        /* ═══════════════════════════════════════
           CHECKBOX
        ═══════════════════════════════════════ */
        #optionCheck {
            color: $color_text;
            font-size: $font_h2pt;
        }
        #optionCheck::indicator {
            width: 20px;
            height: 20px;
            border-radius: $radius_smpx;
            border: 1px solid $color_border;
            background-color: $color_input_bg;
        }
        #optionCheck::indicator:hover {
            border-color: $color_accent;
        }
        #optionCheck::indicator:checked {
            background-color: $color_accent;
            border-color: $color_accent;
        }

        /* ═══════════════════════════════════════
           COMBOBOX (Modern)
        ═══════════════════════════════════════ */
        #combo {
            border: 1px solid $color_border;
            border-radius: $radius_mdpx;
            min-height: $control_heightpx;
            padding: $space_1px $space_4px;
            background-color: $color_combo_bg;
            color: $color_text;
            min-width: 140px;
            font-size: $font_h2pt;
        }
        #combo:hover {
            border-color: $color_text_muted;
            background-color: $color_combo_bg;
        }
        #combo::drop-down {
            border: none;
            width: 30px;
            border-top-right-radius: $radius_mdpx;
            border-bottom-right-radius: $radius_mdpx;
        }
        
        /* The popup list styling */
        QComboBox QAbstractItemView {
            border: 1px solid $color_border;
            border-radius: $radius_mdpx;
            background-color: $color_popup_bg;
            outline: none;
            margin-top: $space_1px;
            padding: $space_1px;
            color: $color_text;
        }
        QComboBox QAbstractItemView::item {
            height: 34px;
            padding-left: $space_3px;
            border-radius: $radius_smpx;
            color: $color_text;
        }
        QComboBox QAbstractItemView::item:selected {
            background-color: $color_popup_item_hover;
            color: $color_accent;
        }
        QComboBox QAbstractItemView::item:hover {
            background-color: $color_popup_item_hover;
            color: $color_accent;
        }

        /* ═══════════════════════════════════════
           PROGRESS BAR
        ═══════════════════════════════════════ */
        #dlProgress {
            border: none;
            border-radius: 4px;
            background-color: $color_progress_bg;
            height: 8px;
            max-height: 8px;
        }
        #dlProgress::chunk {
            background-color: $color_accent;
            border-radius: 4px;
        }
        QProgressBar {
            border: none;
            border-radius: 4px;
            background-color: $color_progress_bg;
            height: 8px;
            max-height: 8px;
        }
        QProgressBar::chunk {
            background-color: $color_accent;
            border-radius: 4px;
        }

        /* ═══════════════════════════════════════
           LOG AREA
        ═══════════════════════════════════════ */
        #logWrap {
            background-color: transparent;
        }
        #logArea {
            background-color: $color_input_bg;
            border: 1px solid $color_border;
            border-radius: $radius_lgpx;
            padding: $space_4px;
            color: $color_text;
            font-family: 'Consolas', 'SF Mono', 'Courier New', monospace;
            font-size: $font_monopt;
        }

        #statusText {
            color: $color_text_muted;
            font-size: $font_captionpt;
            font-weight: 600;
        }
        #footerText {
            color: $color_text_muted;
            font-size: $font_captionpt;
            font-weight: 500;
        }

        /* ═══════════════════════════════════════
           SCROLL BAR
        ═══════════════════════════════════════ */
        QScrollBar:vertical {
            background: transparent;
            width: 10px;
            margin: 0;
        }
        QScrollBar::handle:vertical {
            background: $color_scrollbar_handle;
            border-radius: 5px;
            min-height: 30px;
            margin: 2px;
        }
        QScrollBar::handle:vertical:hover {
            background: $color_scrollbar_handle_hover;
        }
        QScrollBar::add-line:vertical,
        QScrollBar::sub-line:vertical {
            height: 0;
        }
        """)
        return qss.substitute(
            **t,
            font_bodypt=f"{t['font_body']}pt",
            font_h1pt=f"{t['font_h1']}pt",
            font_h2pt=f"{t['font_h2']}pt",
            font_labelpt=f"{t['font_label']}pt",
            font_captionpt=f"{t['font_caption']}pt",
            font_monopt=f"{t['font_mono']}pt",
            space_1px=f"{t['space_1']}px",
            space_2px=f"{t['space_2']}px",
            space_3px=f"{t['space_3']}px",
            space_4px=f"{t['space_4']}px",
            radius_smpx=f"{t['radius_sm']}px",
            radius_mdpx=f"{t['radius_md']}px",
            radius_lgpx=f"{t['radius_lg']}px",
            radius_xlpx=f"{t['radius_xl']}px",
            control_height_smpx=f"{t['control_height_sm']}px",
            control_heightpx=f"{t['control_height']}px",
            control_height_lgpx=f"{t['control_height_lg']}px",
        )

if __name__ == "__main__":
    # Optional: Enable High DPI scaling (MUST be set before QApplication)
    if hasattr(Qt.ApplicationAttribute, 'AA_EnableHighDpiScaling'):
        QApplication.setAttribute(Qt.ApplicationAttribute.AA_EnableHighDpiScaling, True)
    if hasattr(Qt.ApplicationAttribute, 'AA_UseHighDpiPixmaps'):
        QApplication.setAttribute(Qt.ApplicationAttribute.AA_UseHighDpiPixmaps, True)
    
    # Force High DPI scaling policies
    os.environ["QT_AUTO_SCREEN_SCALE_FACTOR"] = "1"
    os.environ["QT_SCALE_FACTOR"] = "1"

    app = QApplication(sys.argv)
    
    win = MainWindow()
    win.show()
    sys.exit(app.exec())
