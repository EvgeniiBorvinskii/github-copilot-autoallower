#!/usr/bin/env python3
"""
VS Code Allow & Continue Button Detector
Dark Liquid Glass Edition - System Tray Version
Automatically detects and clicks "Allow" and "Continue" buttons in Visual Studio Code.
Runs in system tray without GUI.
"""

import cv2
import numpy as np
import pyautogui
import win32gui
import win32con
import win32ui
import win32api
import time
import logging
import os
import sys
import winreg
from typing import Optional, Tuple, List
from threading import Thread, Event
from ctypes import windll
from PIL import Image, ImageDraw
import pystray
from pystray import MenuItem as item


class VSCodeAllowDetector:
    """Main class for detecting and clicking Allow and Continue buttons in VS Code."""
    
    def __init__(self):
        self.logger = self._setup_logging()
        self.is_running = False
        self.stop_event = Event()
        self.vscode_window = None
        
        # Configuration
        self.detection_interval = 2.0  # seconds
        self.confidence_threshold = 0.8
        self.button_templates = []
        
        # Button texts to search for
        self.target_buttons = ["Allow", "Continue", "allow", "continue", "ALLOW", "CONTINUE"]
        
        # Background click option
        self.use_background_click = True  # Use Windows API for invisible clicks
        
        # Load button templates
        self._load_templates()
        
    def _setup_logging(self) -> logging.Logger:
        """Setup logging configuration."""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('allow_detector.log', encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        return logging.getLogger(__name__)
    
    def _load_templates(self):
        """Load Allow and Continue button templates."""
        templates_dir = "templates"
        if not os.path.exists(templates_dir):
            os.makedirs(templates_dir)
            self.logger.info("Created templates directory: %s", templates_dir)
        
        # Look for template images for both button types
        template_files = [
            "allow_button.png", "allow_button_hover.png",
            "continue_button.png", "continue_button_hover.png"
        ]
        for template_file in template_files:
            template_path = os.path.join(templates_dir, template_file)
            if os.path.exists(template_path):
                template = cv2.imread(template_path, cv2.IMREAD_COLOR)
                if template is not None:
                    self.button_templates.append(template)
                    self.logger.info("Loaded template: %s", template_file)
    
    def find_vscode_window(self) -> Optional[int]:
        """Find VS Code window."""
        def enum_windows_callback(hwnd, windows):
            if win32gui.IsWindowVisible(hwnd):
                window_text = win32gui.GetWindowText(hwnd)
                class_name = win32gui.GetClassName(hwnd)
                
                # Check for VS Code window
                if ("Visual Studio Code" in window_text or 
                    class_name == "Chrome_WidgetWin_1"):
                    windows.append((hwnd, window_text))
            return True
        
        windows = []
        win32gui.EnumWindows(enum_windows_callback, windows)
        
        # Find the main VS Code window
        for hwnd, title in windows:
            if "Visual Studio Code" in title and "Extension" not in title:
                return hwnd
        
        return None
    
    def capture_vscode_window(self) -> Optional[np.ndarray]:
        """Capture screenshot of VS Code window even when it's not in foreground."""
        vscode_hwnd = self.find_vscode_window()
        if not vscode_hwnd:
            return None
        
        try:
            # Get window rectangle
            rect = win32gui.GetWindowRect(vscode_hwnd)
            x, y, x2, y2 = rect
            width = x2 - x
            height = y2 - y
            
            # Check if window is minimized
            if win32gui.IsIconic(vscode_hwnd):
                # Window is minimized, restore temporarily for capture
                win32gui.ShowWindow(vscode_hwnd, win32con.SW_RESTORE)
                time.sleep(0.1)
            
            # Get window device context
            hwndDC = win32gui.GetWindowDC(vscode_hwnd)
            mfcDC = win32ui.CreateDCFromHandle(hwndDC)
            saveDC = mfcDC.CreateCompatibleDC()
            
            # Create bitmap
            saveBitMap = win32ui.CreateBitmap()
            saveBitMap.CreateCompatibleBitmap(mfcDC, width, height)
            saveDC.SelectObject(saveBitMap)
            
            # Copy window content to bitmap
            result = windll.user32.PrintWindow(vscode_hwnd, saveDC.GetSafeHdc(), 3)
            
            # Convert to numpy array
            bmpstr = saveBitMap.GetBitmapBits(True)
            
            img = np.frombuffer(bmpstr, dtype='uint8')
            img.shape = (height, width, 4)  # BGRA format
            
            # Convert BGRA to BGR (remove alpha channel)
            img = img[:, :, [2, 1, 0]]  # BGR format for OpenCV
            
            # Clean up resources
            win32gui.DeleteObject(saveBitMap.GetHandle())
            saveDC.DeleteDC()
            mfcDC.DeleteDC()
            win32gui.ReleaseDC(vscode_hwnd, hwndDC)
            
            if result == 1:  # Success
                return img
            else:
                return self._fallback_screenshot_capture(vscode_hwnd)
                
        except Exception as e:
            self.logger.error("Error capturing VS Code window: %s", str(e))
            return self._fallback_screenshot_capture(vscode_hwnd)
    
    def _fallback_screenshot_capture(self, vscode_hwnd) -> Optional[np.ndarray]:
        """Fallback method using regular screenshot."""
        try:
            rect = win32gui.GetWindowRect(vscode_hwnd)
            x, y, x2, y2 = rect
            width = x2 - x
            height = y2 - y
            
            screenshot = pyautogui.screenshot(region=(x, y, width, height))
            return cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
        except Exception as e:
            self.logger.error("Fallback screenshot also failed: %s", str(e))
            return None
    
    def detect_allow_button(self, image: np.ndarray) -> List[Tuple[int, int, float, str]]:
        """Detect Allow and Continue buttons in the given image."""
        detections = []
        
        if not self.button_templates:
            return self._detect_button_text(image)
        
        # Use template matching
        for template in self.button_templates:
            result = cv2.matchTemplate(image, template, cv2.TM_CCOEFF_NORMED)
            locations = np.where(result >= self.confidence_threshold)
            
            for pt in zip(*locations[::-1]):
                confidence = result[pt[1], pt[0]]
                center_x = pt[0] + template.shape[1] // 2
                center_y = pt[1] + template.shape[0] // 2
                detections.append((center_x, center_y, confidence, "template"))
        
        return detections
    
    def _detect_button_text(self, image: np.ndarray) -> List[Tuple[int, int, float, str]]:
        """Fallback method to detect 'Allow' and 'Continue' text."""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        detections = []
        for contour in contours:
            area = cv2.contourArea(contour)
            if 1000 < area < 15000:
                x, y, w, h = cv2.boundingRect(contour)
                aspect_ratio = w / h
                
                if 1.5 < aspect_ratio < 5.0:
                    roi = gray[y:y+h, x:x+w]
                    if self._contains_target_text(roi):
                        center_x = x + w // 2
                        center_y = y + h // 2
                        detections.append((center_x, center_y, 0.6, "text"))
        
        return detections
    
    def _contains_target_text(self, roi: np.ndarray) -> bool:
        """Check if the ROI contains Allow or Continue text."""
        try:
            _, binary = cv2.threshold(roi, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            height, width = binary.shape
            row_sums = np.sum(binary, axis=1) / 255
            text_rows = np.where((row_sums > width * 0.1) & (row_sums < width * 0.8))[0]
            if len(text_rows) > height * 0.2:
                return True
            return False
        except Exception:
            return False
    
    def click_button(self, x: int, y: int, button_type: str = "unknown"):
        """Кликнуть по указанным координатам используя Windows API без перемещения курсора."""
        vscode_hwnd = self.find_vscode_window()
        if not vscode_hwnd:
            return False
        
        try:
            if self.use_background_click:
                lParam = win32api.MAKELONG(x, y)
                win32gui.PostMessage(vscode_hwnd, win32con.WM_LBUTTONDOWN, win32con.MK_LBUTTON, lParam)
                time.sleep(0.01)
                win32gui.PostMessage(vscode_hwnd, win32con.WM_LBUTTONUP, 0, lParam)
                
                self.logger.info("Фоновый клик по кнопке %s в (%d, %d) - курсор не двигался", 
                               button_type, x, y)
                return True
            else:
                rect = win32gui.GetWindowRect(vscode_hwnd)
                window_x, window_y = rect[0], rect[1]
                abs_x = window_x + x
                abs_y = window_y + y
                
                pyautogui.click(abs_x, abs_y)
                self.logger.info("Клик по кнопке %s в (%d, %d)", button_type, abs_x, abs_y)
                return True
                
        except Exception as e:
            self.logger.error("Ошибка клика по кнопке: %s", str(e))
            return False
    
    def run_detection_loop(self):
        """Основной цикл обнаружения."""
        self.is_running = True
        self.logger.info("Запуск обнаружения кнопок Allow и Continue...")
        
        while self.is_running and not self.stop_event.is_set():
            try:
                image = self.capture_vscode_window()
                if image is not None:
                    detections = self.detect_allow_button(image)
                    
                    if detections:
                        detection = max(detections, key=lambda d: d[2])
                        x, y, confidence, detection_type = detection
                        
                        button_name = "Allow/Continue"
                        self.logger.info("Найдена кнопка %s с уверенностью %.2f (метод: %s)", 
                                       button_name, confidence, detection_type)
                        if self.click_button(x, y, button_name):
                            time.sleep(1.0)
                
                if not self.stop_event.wait(self.detection_interval):
                    continue
                else:
                    break
                    
            except Exception as e:
                self.logger.error("Ошибка в цикле обнаружения: %s", str(e))
                time.sleep(self.detection_interval)
        
        self.is_running = False
        self.logger.info("Цикл обнаружения остановлен")
    
    def start(self):
        """Запустить обнаружение в отдельном потоке."""
        if not self.is_running:
            self.stop_event.clear()
            detection_thread = Thread(target=self.run_detection_loop, daemon=True)
            detection_thread.start()
    
    def stop(self):
        """Остановить обнаружение."""
        self.is_running = False
        self.stop_event.set()


class TrayApp:
    """System tray application for VS Code Allow & Continue Button Detector."""
    
    def __init__(self):
        self.detector = VSCodeAllowDetector()
        self.icon = None
        self.is_active = False  # Deactivated by default
        
    def create_icon_image(self, active=False):
        """Create system tray icon image."""
        size = 64
        image = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        
        # Draw circle background
        if active:
            color = (0, 212, 255, 255)  # Cyan for active
        else:
            color = (100, 100, 100, 255)  # Gray for inactive
        
        draw.ellipse([8, 8, size-8, size-8], fill=color, outline=(255, 255, 255, 100))
        
        # Draw symbol
        if active:
            # Checkmark when active
            draw.line([20, 32, 28, 44], fill=(255, 255, 255), width=4)
            draw.line([28, 44, 44, 20], fill=(255, 255, 255), width=4)
        else:
            # Pause when inactive
            draw.rectangle([24, 20, 28, 44], fill=(255, 255, 255))
            draw.rectangle([36, 20, 40, 44], fill=(255, 255, 255))
        
        return image
    
    def activate(self):
        """Activate the detector."""
        if not self.is_active:
            self.is_active = True
            self.detector.start()
            self.icon.icon = self.create_icon_image(active=True)
            self.icon.title = "VS Code Detector - ACTIVE"
            self.detector.logger.info("Detector ACTIVATED")
    
    def deactivate(self):
        """Deactivate the detector."""
        if self.is_active:
            self.is_active = False
            self.detector.stop()
            self.icon.icon = self.create_icon_image(active=False)
            self.icon.title = "VS Code Detector - INACTIVE"
            self.detector.logger.info("Detector DEACTIVATED")
    
    def toggle_activation(self, icon, item):
        """Toggle activation state."""
        if self.is_active:
            self.deactivate()
        else:
            self.activate()
    
    def show_status(self, icon, item):
        """Show current status."""
        status = "ACTIVE" if self.is_active else "INACTIVE"
        self.detector.logger.info("Current status: %s", status)
    
    def quit_app(self, icon, item):
        """Quit the application."""
        self.detector.logger.info("Shutting down...")
        self.deactivate()
        icon.stop()
    
    def setup_autostart(self):
        """Add application to Windows startup."""
        try:
            if getattr(sys, 'frozen', False):
                app_path = sys.executable
            else:
                python_path = sys.executable
                script_path = os.path.abspath(__file__)
                app_path = f'"{python_path}" "{script_path}"'
            
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Run",
                0,
                winreg.KEY_SET_VALUE
            )
            
            winreg.SetValueEx(key, "VSCodeDetector", 0, winreg.REG_SZ, app_path)
            winreg.CloseKey(key)
            
            self.detector.logger.info("Added to Windows startup")
            return True
            
        except Exception as e:
            self.detector.logger.error("Failed to add to startup: %s", str(e))
            return False
    
    def remove_autostart(self):
        """Remove application from Windows startup."""
        try:
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Run",
                0,
                winreg.KEY_SET_VALUE
            )
            
            try:
                winreg.DeleteValue(key, "VSCodeDetector")
                winreg.CloseKey(key)
                self.detector.logger.info("Removed from Windows startup")
                return True
            except FileNotFoundError:
                self.detector.logger.info("Not in startup")
                return True
                
        except Exception as e:
            self.detector.logger.error("Failed to remove from startup: %s", str(e))
            return False
    
    def run(self):
        """Run the system tray application."""
        # Setup autostart on first run
        self.setup_autostart()
        
        # Create menu
        menu = (
            item('Activate' if not self.is_active else 'Deactivate', 
                 self.toggle_activation, 
                 default=True),
            item('Status', self.show_status),
            item('Add to Startup', lambda icon, item: self.setup_autostart()),
            item('Remove from Startup', lambda icon, item: self.remove_autostart()),
            item('Exit', self.quit_app)
        )
        
        # Create system tray icon
        self.icon = pystray.Icon(
            "vscode_detector",
            self.create_icon_image(active=False),
            "VS Code Detector - INACTIVE",
            menu
        )
        
        self.detector.logger.info("Dark Liquid Glass Edition - System Tray")
        self.detector.logger.info("INACTIVE by default - Right-click icon to activate")
        
        # Run the icon
        self.icon.run()


def main():
    """Main entry point."""
    try:
        app = TrayApp()
        app.run()
        
    except Exception as e:
        print(f"Error starting application: {e}")
        logging.error("Error starting application: %s", str(e))
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
