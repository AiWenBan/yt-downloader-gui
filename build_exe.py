import os
import subprocess
import sys
import shutil

def build():
    # 检查 PyInstaller 是否安装
    try:
        import PyInstaller
    except ImportError:
        print("Installing PyInstaller...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])

    # 定义打包参数
    script_name = "yt_downloader.py"
    exe_name = "UniversalDownloader"
    
    # 构建命令
    # --noconsole: 不显示控制台窗口
    # --onefile: 打包成单个 exe 文件
    # --name: 指定 exe 名称
    # --clean: 清理缓存
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--noconsole",
        "--onefile",
        "--clean",
        "--name", exe_name,
        script_name
    ]
    
    print(f"Executing: {' '.join(cmd)}")
    
    try:
        subprocess.check_call(cmd)
        print("\n" + "="*50)
        print(f"Build Successful! Executable is in the 'dist' folder.")
        print(f"File: dist/{exe_name}.exe")
        print("="*50)
        
        # 提示用户关于外部依赖的信息
        print("\n[IMPORTANT DISTRIBUTION INSTRUCTIONS]")
        print("To distribute this to end users:")
        print(f"1. Create a new folder (e.g., '{exe_name}_v2.3')")
        print(f"2. Copy 'dist/{exe_name}.exe' into it.")
        print("3. (Optional but Recommended) Download 'ffmpeg.exe' and put it next to the exe.")
        print("   - Users can download yt-dlp automatically via the GUI, so you don't strictly need to bundle it.")
        print("   - But bundling ffmpeg is highly recommended for merging video/audio.")
        print("4. Zip the folder and share it!")
        
    except subprocess.CalledProcessError as e:
        print(f"Build Failed: {e}")

if __name__ == "__main__":
    build()
