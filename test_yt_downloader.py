import unittest
from unittest.mock import MagicMock, patch
import sys
import os
from PyQt6.QtWidgets import QApplication

# Ensure we can import the module
sys.path.append(os.getcwd())
from yt_downloader import MainWindow, InfoWorker, DownloadWorker

# Create QApplication instance for tests (needed for QObjects)
app = QApplication(sys.argv)

class TestYtDownloader(unittest.TestCase):
    
    def setUp(self):
        self.window = MainWindow()

    def test_blocked_platform_detection(self):
        """Test detection of blocked platforms"""
        blocked_urls = [
            "https://www.youtube.com/watch?v=123",
            "https://youtu.be/123",
            "https://vimeo.com/123",
            "https://twitter.com/i/status/123"
        ]
        allowed_urls = [
            "https://www.bilibili.com/video/BV123",
            "https://www.tiktok.com/@user/video/123",
            "http://example.com/video.mp4"
        ]
        
        for url in blocked_urls:
            self.assertTrue(self.window._is_blocked_platform(url), f"Should detect blocked: {url}")
            
        for url in allowed_urls:
            self.assertFalse(self.window._is_blocked_platform(url), f"Should allow: {url}")

    @patch('subprocess.Popen')
    def test_info_worker_command_security(self, mock_popen):
        """Test that InfoWorker passes arguments safely (preventing flag injection)"""
        url = "-v" # Malicious URL trying to be a flag
        worker = InfoWorker(url, "yt-dlp.exe")
        
        # Mock process
        process_mock = MagicMock()
        process_mock.communicate.return_value = ('{}', '')
        process_mock.returncode = 0
        mock_popen.return_value = process_mock
        
        worker.run()
        
        # Check arguments
        args, kwargs = mock_popen.call_args
        cmd = args[0]
        
        # We expect the URL to be passed. 
        # Ideally, it should be preceded by "--" to treat it as a positional arg, 
        # or at least passed correctly in the list.
        self.assertIn(url, cmd)
        
        # Verify that "--" precedes the URL to prevent flag injection
        try:
            dash_index = cmd.index("--")
            url_index = cmd.index(url)
            self.assertLess(dash_index, url_index, "'--' should come before the URL")
        except ValueError:
            self.fail("'--' not found in command arguments")
        
        # In the current implementation (before fix), it might not have "--"
        # This test documents current behavior or verifies the fix.
        # Let's verify if "--" is present before the URL if we decide to enforce it.
        # For now, just ensure it's in the list (no shell=True).
        self.assertIsInstance(cmd, list)
        
    def tearDown(self):
        self.window.close()

if __name__ == '__main__':
    unittest.main()
