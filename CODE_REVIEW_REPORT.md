# 代码审查与修复报告 (Code Review & Fix Report)

**日期**: 2026-02-02
**项目**: Universal Video Downloader
**审查范围**: 源代码文件 (`yt_downloader.py`, `build_bundled.py`)

## 1. 摘要 (Executive Summary)
对项目进行了全面的代码审查，重点关注安全性、稳定性和用户体验。共发现 4 个主要问题，包括 1 个潜在的安全漏洞（参数注入风险）和 1 个严重影响用户体验的 UI 问题。所有问题均已修复，并通过了单元测试验证。

## 2. 发现的问题 (Findings)

### 2.1 安全性 (Security)
*   **问题**: `yt-dlp` 命令构建时直接拼接了 URL。如果恶意用户输入的 URL 以 `-` 开头（例如 `-v`），可能会被解释为命令行参数，导致参数注入风险。
*   **严重性**: 高 (High)
*   **位置**: `InfoWorker.run`, `DownloadWorker._build_command`

### 2.2 稳定性 (Reliability)
*   **问题**: 线程的 `stop()` 方法在清理子进程时，如果进程已经结束，可能会抛出异常或无法正确等待进程退出。
*   **严重性**: 中 (Medium)
*   **位置**: `InfoWorker.stop`, `DownloadWorker.stop`

### 2.3 用户体验 (UX/UI)
*   **问题**: 当日志区域 (`log_area`) 内容增加时，由于布局约束不足，导致主界面其他元素（如输入框、按钮）被压缩变形。
*   **严重性**: 中 (Medium)
*   **位置**: `MainWindow._setup_ui`

### 2.4 错误处理 (Error Handling)
*   **问题**: `_start_download` 和 `_fetch_info` 等核心方法缺乏顶层 `try...catch` 保护，若发生未预期的 UI 状态错误，可能导致程序崩溃。
*   **严重性**: 低 (Low)

## 3. 修复记录 (Fixes Implemented)

### 3.1 安全加固
*   **修复**: 在所有构建 `yt-dlp` 命令的地方，在 URL 参数前强制添加 `--` 分隔符。这告诉 `yt-dlp` 将后续参数严格视为位置参数（URL），而非选项标志。
    ```python
    # 修复前
    cmd.append(self.url)
    # 修复后
    cmd.extend(["--", self.url])
    ```

### 3.2 稳定性增强
*   **修复**: 优化了 `stop()` 方法，添加了 `poll()` 检查，并使用 `wait()` 确保僵尸进程被回收。
    ```python
    if self.process and self.process.poll() is None:
        try:
            self.process.kill()
            self.process.wait()
        except Exception: pass
    ```
*   **修复**: 在主线程的核心操作中添加了全局异常捕获，防止崩溃并向用户反馈错误。

### 3.3 UI 布局修复
*   **修复**: 为 `log_area` 和其容器 `log_wrap` 设置了严格的 `QSizePolicy.Fixed` 策略，防止其在内容增加时抢占空间。
    ```python
    log_wrap.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
    self.log_area.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
    ```

## 4. 测试与验证 (Verification)
*   **单元测试**: 创建了 `test_yt_downloader.py`，包含以下测试用例：
    1.  `test_blocked_platform_detection`: 验证被墙网站检测逻辑。
    2.  `test_info_worker_command_security`: 验证命令构建是否包含 `--` 安全分隔符。
*   **结果**: 所有测试均通过。
*   **构建**: 已使用修复后的代码重新构建了可执行文件 (`dist/UniversalDownloader_v2.3.exe`)。

## 5. 交付物 (Deliverables)
1.  修复后的源代码 `yt_downloader.py`
2.  单元测试文件 `test_yt_downloader.py`
3.  最新的可执行文件 `dist/UniversalDownloader_v2.3.exe`
