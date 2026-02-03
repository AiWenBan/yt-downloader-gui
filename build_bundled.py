import os
import subprocess
import sys
import shutil
import urllib.request
import ssl

def download_ytdlp():
    print("Checking for yt-dlp.exe...")
    if os.path.exists("yt-dlp.exe"):
        print("Found yt-dlp.exe, skipping download.")
        return True
        
    print("Downloading yt-dlp.exe...")
    url = "https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp.exe"
    try:
        # Create unverified context
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        
        with urllib.request.urlopen(url, context=ctx) as response, open("yt-dlp.exe", 'wb') as out_file:
            shutil.copyfileobj(response, out_file)
        print("Download complete.")
        return True
    except Exception as e:
        print(f"Failed to download yt-dlp: {e}")
        return False

def check_ffmpeg():
    print("Checking for ffmpeg.exe...")
    if os.path.exists("ffmpeg.exe"):
        print("Found ffmpeg.exe in current directory.")
        return True
        
    # Try to find in PATH
    ffmpeg_path = shutil.which("ffmpeg")
    if ffmpeg_path:
        print(f"Found ffmpeg in PATH: {ffmpeg_path}")
        print("Copying ffmpeg.exe to current directory for bundling...")
        try:
            shutil.copy2(ffmpeg_path, "ffmpeg.exe")
            print("Copy complete.")
            return True
        except Exception as e:
            print(f"Failed to copy ffmpeg: {e}")
            return False
    
    print("!"*60)
    print("WARNING: ffmpeg.exe NOT FOUND!")
    print("Please download ffmpeg.exe and place it in this folder:")
    print(os.getcwd())
    print("Otherwise, the bundled app will not support video merging.")
    print("!"*60)
    return False

def build():
    # 1. Prepare Binaries
    if not download_ytdlp():
        print("Aborting build due to yt-dlp download failure.")
        return

    has_ffmpeg = check_ffmpeg()
    
    # 2. Install PyInstaller
    try:
        import PyInstaller
    except ImportError:
        print("Installing PyInstaller...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])

    # 3. Build Command
    script_name = "yt_downloader.py"
    exe_name = "UniversalDownloader_v2.3"
    
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--noconsole",
        "--onefile",
        "--clean",
        "--name", exe_name,
        "--add-binary", "yt-dlp.exe;." # src;dest (dest is root of _MEIPASS)
    ]
    
    if has_ffmpeg:
        cmd.extend(["--add-binary", "ffmpeg.exe;."])
    
    cmd.append(script_name)
    
    print(f"Executing: {' '.join(cmd)}")
    
    try:
        subprocess.check_call(cmd)
        print("\n" + "="*50)
        print(f"Build Successful! Executable is in the 'dist' folder.")
        print(f"File: dist/{exe_name}.exe")
        print("="*50)
        print("This executable contains yt-dlp (and ffmpeg if found).")
        print("Users do NOT need to install anything.")
        
    except subprocess.CalledProcessError as e:
        print(f"Build Failed: {e}")

if __name__ == "__main__":
    build()
