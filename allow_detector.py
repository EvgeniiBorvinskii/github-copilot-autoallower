#!/usr/bin/env python3
"""
VS Code Allow Button Detector
Automatically detects and clicks "Allow" buttons in Visual Studio Code.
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
from typing import Optional, Tuple, List
from threading import Thread, Event
import tkinter as tk
from tkinter import ttk, messagebox
import sys
from ctypes import windll, Structure, c_long, byref
import ctypes


class VSCodeAllowDetector:
    """Main class for detecting and clicking Allow buttons in VS Code."""
    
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
        
        # Background processing option
        self.use_background_click = True  # Use Windows API for invisible clicks
        
        # Load button templates
        self._load_templates()
        
    def _setup_logging(self) -> logging.Logger:
        """Setup logging configuration."""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('allow_detector.log'),
                logging.StreamHandler()
            ]
        )
        return logging.getLogger(__name__)
    
    def _load_templates(self):
        """Load Allow and Continue button templates for matching."""
        # We'll create template images programmatically or load from files
        templates_dir = "templates"
        if not os.path.exists(templates_dir):
            os.makedirs(templates_dir)
            self.logger.info(f"Created templates directory: {templates_dir}")
        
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
                    self.logger.info(f"Loaded template: {template_file}")
    
    def find_vscode_window(self) -> Optional[int]:
        """Find VS Code window handle."""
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
                # Window is minimized, restore it temporarily for capture
                win32gui.ShowWindow(vscode_hwnd, win32con.SW_RESTORE)
                time.sleep(0.1)  # Wait a bit for window to restore
            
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
            bmpinfo = saveBitMap.GetInfo()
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
                # Fallback to regular screenshot if PrintWindow failed
                return self._fallback_screenshot_capture(vscode_hwnd)
                
        except Exception as e:
            self.logger.error(f"Error capturing VS Code window: {e}")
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
            self.logger.error(f"Fallback screenshot also failed: {e}")
            return None
    
    def detect_allow_button(self, image: np.ndarray) -> List[Tuple[int, int, float, str]]:
        """Detect Allow and Continue buttons in the given image."""
        detections = []
        
        if not self.button_templates:
            # If no templates loaded, use text detection as fallback
            return self._detect_button_text(image)
        
        # Use template matching
        for template in self.button_templates:
            result = cv2.matchTemplate(image, template, cv2.TM_CCOEFF_NORMED)
            locations = np.where(result >= self.confidence_threshold)
            
            for pt in zip(*locations[::-1]):
                confidence = result[pt[1], pt[0]]
                # Get center point of the button
                center_x = pt[0] + template.shape[1] // 2
                center_y = pt[1] + template.shape[0] // 2
                detections.append((center_x, center_y, confidence, "template"))
        
        return detections
    
    def _detect_button_text(self, image: np.ndarray) -> List[Tuple[int, int, float, str]]:
        """Fallback method to detect 'Allow' and 'Continue' text using OCR-like approach."""
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Apply threshold to get binary image
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        # Find contours that might be buttons
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        detections = []
        for contour in contours:
            # Filter by size - buttons are usually rectangular and of reasonable size
            area = cv2.contourArea(contour)
            if 1000 < area < 15000:  # Adjusted for both Allow and Continue buttons
                x, y, w, h = cv2.boundingRect(contour)
                aspect_ratio = w / h
                
                # Buttons typically have certain aspect ratios
                if 1.5 < aspect_ratio < 5.0:
                    # Extract the region for text analysis
                    roi = gray[y:y+h, x:x+w]
                    
                    # Simple text detection using pattern matching
                    if self._contains_target_text(roi):
                        center_x = x + w // 2
                        center_y = y + h // 2
                        detections.append((center_x, center_y, 0.6, "text"))
        
        return detections
    
    def _contains_target_text(self, roi: np.ndarray) -> bool:
        """Check if the ROI contains Allow or Continue text using simple pattern matching."""
        try:
            # Convert to binary
            _, binary = cv2.threshold(roi, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            
            # Look for horizontal lines that might be text
            height, width = binary.shape
            
            # Count white pixels in each row (text areas should have patterns)
            row_sums = np.sum(binary, axis=1) / 255  # Normalize to count of white pixels
            
            # Look for rows with reasonable amount of white pixels (text)
            text_rows = np.where((row_sums > width * 0.1) & (row_sums < width * 0.8))[0]
            
            # If we have several rows with text-like patterns, it might be a button
            if len(text_rows) > height * 0.2:  # At least 20% of rows have text-like patterns
                return True
                
            return False
            
        except Exception as e:
            return False
    
    def click_button(self, x: int, y: int, button_type: str = "unknown"):
        """Click at the specified coordinates using Windows API without moving cursor."""
        vscode_hwnd = self.find_vscode_window()
        if not vscode_hwnd:
            return False
        
        try:
            if self.use_background_click:
                # Use Windows API to send click message directly to window
                # without moving the mouse cursor
                
                # Convert coordinates to window-relative
                # x and y are already relative to the window from detection
                
                # Create lParam for the click position
                lParam = win32api.MAKELONG(x, y)
                
                # Send mouse down message
                win32gui.PostMessage(vscode_hwnd, win32con.WM_LBUTTONDOWN, win32con.MK_LBUTTON, lParam)
                
                # Small delay to simulate real click
                time.sleep(0.01)
                
                # Send mouse up message
                win32gui.PostMessage(vscode_hwnd, win32con.WM_LBUTTONUP, 0, lParam)
                
                self.logger.info(f"Background clicked {button_type} button at ({x}, {y}) - cursor not moved")
                return True
            else:
                # Original method with cursor movement
                rect = win32gui.GetWindowRect(vscode_hwnd)
                window_x, window_y = rect[0], rect[1]
                
                abs_x = window_x + x
                abs_y = window_y + y
                
                pyautogui.click(abs_x, abs_y)
                self.logger.info(f"Clicked {button_type} button at ({abs_x}, {abs_y})")
                return True
                
        except Exception as e:
            self.logger.error(f"Error clicking button: {e}")
            return False
    
    def run_detection_loop(self):
        """Main detection loop."""
        self.is_running = True
        self.logger.info("Starting Allow and Continue button detection...")
        
        while self.is_running and not self.stop_event.is_set():
            try:
                # Capture VS Code window
                image = self.capture_vscode_window()
                if image is not None:
                    # Detect Allow and Continue buttons
                    detections = self.detect_allow_button(image)
                    
                    if detections:
                        # Click the first (most confident) detection
                        detection = max(detections, key=lambda d: d[2])
                        x, y, confidence, detection_type = detection
                        
                        button_name = "Allow/Continue"
                        self.logger.info(f"Found {button_name} button with confidence {confidence:.2f} (method: {detection_type})")
                        if self.click_button(x, y, button_name):
                            # Wait a bit after clicking to avoid rapid repeated clicks
                            time.sleep(1.0)
                
                # Wait before next detection
                if not self.stop_event.wait(self.detection_interval):
                    continue
                else:
                    break
                    
            except Exception as e:
                self.logger.error(f"Error in detection loop: {e}")
                time.sleep(self.detection_interval)
        
        self.is_running = False
        self.logger.info("Detection loop stopped")
    
    def start(self):
        """Start the detection in a separate thread."""
        if not self.is_running:
            self.stop_event.clear()
            detection_thread = Thread(target=self.run_detection_loop, daemon=True)
            detection_thread.start()
    
    def stop(self):
        """Stop the detection."""
        self.is_running = False
        self.stop_event.set()


class DetectorGUI:
    """Dark Liquid Glass Design GUI for the detector."""
    
    def __init__(self):
        self.detector = VSCodeAllowDetector()
        self.root = tk.Tk()
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the modern glass design user interface."""
        self.root.title("VS Code Allow & Continue Detector")
        self.root.geometry("480x600")
        self.root.resizable(False, False)
        
        # Configure dark theme colors
        bg_color = "#0a0a0a"  # Deep black
        glass_bg = "#1a1a1a"  # Dark glass
        accent_color = "#00d4ff"  # Cyan accent
        text_color = "#ffffff"  # White text
        secondary_text = "#b0b0b0"  # Light gray
        button_bg = "#2a2a2a"  # Button background
        button_hover = "#3a3a3a"  # Button hover
        
        # Configure root
        self.root.configure(bg=bg_color)
        
        # Create main container with glass effect
        main_container = tk.Frame(self.root, bg=bg_color)
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Glass panel effect
        glass_panel = tk.Frame(main_container, bg=glass_bg, relief="flat", bd=1)
        glass_panel.pack(fill=tk.BOTH, expand=True)
        
        # Inner content with padding
        content_frame = tk.Frame(glass_panel, bg=glass_bg)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=30)
        
        # Modern title with glow effect
        title_frame = tk.Frame(content_frame, bg=glass_bg)
        title_frame.pack(fill=tk.X, pady=(0, 30))
        
        title_label = tk.Label(title_frame, 
                              text="VS CODE DETECTOR", 
                              font=("Segoe UI", 24, "bold"),
                              fg=accent_color, 
                              bg=glass_bg)
        title_label.pack()
        
        subtitle_label = tk.Label(title_frame,
                                 text="Allow & Continue Button Automation",
                                 font=("Segoe UI", 11),
                                 fg=secondary_text,
                                 bg=glass_bg)
        subtitle_label.pack(pady=(5, 0))
        
        # Status section with modern card design
        status_card = tk.Frame(content_frame, bg="#222222", relief="flat", bd=0)
        status_card.pack(fill=tk.X, pady=(0, 25))
        
        status_inner = tk.Frame(status_card, bg="#222222")
        status_inner.pack(fill=tk.X, padx=20, pady=15)
        
        status_title = tk.Label(status_inner, text="STATUS", 
                               font=("Segoe UI", 10, "bold"), 
                               fg=secondary_text, bg="#222222")
        status_title.pack(anchor=tk.W)
        
        self.status_var = tk.StringVar(value="● OFFLINE")
        self.status_label = tk.Label(status_inner, textvariable=self.status_var,
                                    font=("Segoe UI", 14, "bold"),
                                    fg="#ff4757", bg="#222222")  # Red for offline
        self.status_label.pack(anchor=tk.W, pady=(5, 0))
        
        # Settings section
        settings_card = tk.Frame(content_frame, bg="#222222", relief="flat", bd=0)
        settings_card.pack(fill=tk.X, pady=(0, 25))
        
        settings_inner = tk.Frame(settings_card, bg="#222222")
        settings_inner.pack(fill=tk.X, padx=20, pady=15)
        
        settings_title = tk.Label(settings_inner, text="SETTINGS", 
                                 font=("Segoe UI", 10, "bold"), 
                                 fg=secondary_text, bg="#222222")
        settings_title.pack(anchor=tk.W, pady=(0, 10))
        
        # Background clicks toggle with custom styling
        self.background_click_var = tk.BooleanVar(value=True)
        toggle_frame = tk.Frame(settings_inner, bg="#222222")
        toggle_frame.pack(fill=tk.X, pady=(0, 10))
        
        toggle_label = tk.Label(toggle_frame, text="Background Clicks",
                               font=("Segoe UI", 11),
                               fg=text_color, bg="#222222")
        toggle_label.pack(side=tk.LEFT)
        
        self.toggle_btn = tk.Button(toggle_frame,
                                   text="ON" if self.background_click_var.get() else "OFF",
                                   font=("Segoe UI", 9, "bold"),
                                   fg=text_color,
                                   bg=accent_color if self.background_click_var.get() else "#555555",
                                   relief="flat",
                                   bd=0,
                                   padx=15, pady=5,
                                   command=self.toggle_background_click)
        self.toggle_btn.pack(side=tk.RIGHT)
        
        # Feature list
        features_label = tk.Label(settings_inner, 
                                 text="✓ Works with minimized VS Code\n✓ No cursor movement\n✓ Detects Allow & Continue buttons",
                                 font=("Segoe UI", 9),
                                 fg=secondary_text, bg="#222222",
                                 justify=tk.LEFT)
        features_label.pack(anchor=tk.W, pady=(5, 0))
        
        # Control buttons with modern design
        controls_frame = tk.Frame(content_frame, bg=glass_bg)
        controls_frame.pack(fill=tk.X, pady=(10, 0))
        
        # Start/Stop button with glow effect
        self.main_button = tk.Button(controls_frame,
                                    text="START DETECTION",
                                    font=("Segoe UI", 12, "bold"),
                                    fg=text_color,
                                    bg=accent_color,
                                    relief="flat",
                                    bd=0,
                                    padx=40, pady=15,
                                    command=self.toggle_detection)
        self.main_button.pack(pady=(0, 15))
        
        # Secondary buttons row
        button_row = tk.Frame(controls_frame, bg=glass_bg)
        button_row.pack(fill=tk.X)
        
        settings_btn = tk.Button(button_row,
                                text="SETTINGS",
                                font=("Segoe UI", 10),
                                fg=text_color,
                                bg=button_bg,
                                relief="flat",
                                bd=0,
                                padx=20, pady=10,
                                command=self.show_settings)
        settings_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        info_btn = tk.Button(button_row,
                            text="INFO",
                            font=("Segoe UI", 10),
                            fg=text_color,
                            bg=button_bg,
                            relief="flat",
                            bd=0,
                            padx=20, pady=10,
                            command=self.show_info)
        info_btn.pack(side=tk.LEFT)
        
        # Footer
        footer_label = tk.Label(content_frame,
                               text="Designed with Dark Liquid Glass UI",
                               font=("Segoe UI", 8),
                               fg="#666666", bg=glass_bg)
        footer_label.pack(side=tk.BOTTOM, pady=(20, 0))
        
        # Bind hover effects
        self._bind_hover_effects()
        
        # Handle window close
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def _bind_hover_effects(self):
        """Add hover effects to buttons."""
        def on_enter(event, color):
            event.widget.configure(bg=color)
        
        def on_leave(event, original_color):
            event.widget.configure(bg=original_color)
        
        # Main button hover
        self.main_button.bind("<Enter>", lambda e: on_enter(e, "#00b8d4"))
        self.main_button.bind("<Leave>", lambda e: on_leave(e, "#00d4ff"))
        
        # Settings button hover  
        for child in self.root.winfo_children():
            self._bind_recursive_hover(child)
    
    def _bind_recursive_hover(self, widget):
        """Recursively bind hover effects to all buttons."""
        try:
            if isinstance(widget, tk.Button) and widget != self.main_button:
                widget.bind("<Enter>", lambda e: e.widget.configure(bg="#3a3a3a"))
                widget.bind("<Leave>", lambda e: e.widget.configure(bg="#2a2a2a"))
        except:
            pass
        
        for child in widget.winfo_children():
            self._bind_recursive_hover(child)
    
    def toggle_background_click(self):
        """Toggle background click mode with modern UI update."""
        # Toggle the variable first
        self.background_click_var.set(not self.background_click_var.get())
        self.detector.use_background_click = self.background_click_var.get()
        
        # Update toggle button appearance
        if self.background_click_var.get():
            self.toggle_btn.configure(text="ON", bg="#00d4ff")
        else:
            self.toggle_btn.configure(text="OFF", bg="#555555")
        
        mode = "Background" if self.detector.use_background_click else "Normal"
        print(f"Click mode changed to: {mode}")
    
    def toggle_detection(self):
        """Start or stop detection with modern UI updates."""
        if not self.detector.is_running:
            self.detector.start()
            self.main_button.configure(text="STOP DETECTION", bg="#ff4757")  # Red for stop
            self.status_var.set("● ONLINE")
            self.status_label.configure(fg="#2ed573")  # Green for online
        else:
            self.detector.stop()
            self.main_button.configure(text="START DETECTION", bg="#00d4ff")  # Cyan for start
            self.status_var.set("● OFFLINE")
            self.status_label.configure(fg="#ff4757")  # Red for offline
    
    def show_settings(self):
        """Show modern settings dialog."""
        settings_window = tk.Toplevel(self.root)
        settings_window.title("Settings")
        settings_window.geometry("350x280")
        settings_window.resizable(False, False)
        settings_window.configure(bg="#1a1a1a")
        
        # Make it modal
        settings_window.transient(self.root)
        settings_window.grab_set()
        
        # Center the window
        settings_window.geometry("+{}+{}".format(
            int(settings_window.winfo_reqwidth() / 2),
            int(settings_window.winfo_reqheight() / 2)))
        
        # Content frame
        content = tk.Frame(settings_window, bg="#1a1a1a")
        content.pack(fill=tk.BOTH, expand=True, padx=30, pady=30)
        
        # Title
        title = tk.Label(content, text="SETTINGS", 
                        font=("Segoe UI", 16, "bold"),
                        fg="#00d4ff", bg="#1a1a1a")
        title.pack(pady=(0, 20))
        
        # Detection interval
        interval_frame = tk.Frame(content, bg="#1a1a1a")
        interval_frame.pack(fill=tk.X, pady=(0, 15))
        
        tk.Label(interval_frame, text="Detection Interval (seconds):", 
                font=("Segoe UI", 11), fg="#ffffff", bg="#1a1a1a").pack(anchor=tk.W)
        
        interval_var = tk.DoubleVar(value=self.detector.detection_interval)
        interval_scale = tk.Scale(interval_frame, from_=0.5, to=10.0, resolution=0.5,
                                 orient=tk.HORIZONTAL, variable=interval_var,
                                 bg="#2a2a2a", fg="#ffffff", highlightthickness=0,
                                 troughcolor="#1a1a1a")
        interval_scale.pack(fill=tk.X, pady=(5, 0))
        
        # Confidence threshold
        confidence_frame = tk.Frame(content, bg="#1a1a1a")
        confidence_frame.pack(fill=tk.X, pady=(0, 20))
        
        tk.Label(confidence_frame, text="Confidence Threshold:", 
                font=("Segoe UI", 11), fg="#ffffff", bg="#1a1a1a").pack(anchor=tk.W)
        
        confidence_var = tk.DoubleVar(value=self.detector.confidence_threshold)
        confidence_scale = tk.Scale(confidence_frame, from_=0.1, to=1.0, resolution=0.1,
                                   orient=tk.HORIZONTAL, variable=confidence_var,
                                   bg="#2a2a2a", fg="#ffffff", highlightthickness=0,
                                   troughcolor="#1a1a1a")
        confidence_scale.pack(fill=tk.X, pady=(5, 0))
        
        # Save button
        def save_settings():
            self.detector.detection_interval = interval_var.get()
            self.detector.confidence_threshold = confidence_var.get()
            settings_window.destroy()
            
            # Show success message
            success_window = tk.Toplevel(self.root)
            success_window.title("Success")
            success_window.geometry("250x100")
            success_window.configure(bg="#1a1a1a")
            success_window.transient(self.root)
            success_window.grab_set()
            
            tk.Label(success_window, text="✓ Settings saved successfully!", 
                    font=("Segoe UI", 11), fg="#2ed573", bg="#1a1a1a").pack(expand=True)
            
            success_window.after(1500, success_window.destroy)
        
        save_btn = tk.Button(content, text="SAVE SETTINGS",
                           font=("Segoe UI", 11, "bold"),
                           fg="#ffffff", bg="#00d4ff",
                           relief="flat", bd=0,
                           padx=30, pady=10,
                           command=save_settings)
        save_btn.pack()
    
    def show_info(self):
        """Show modern info dialog."""
        info_window = tk.Toplevel(self.root)
        info_window.title("Information")
        info_window.geometry("400x350")
        info_window.resizable(False, False)
        info_window.configure(bg="#1a1a1a")
        
        # Make it modal
        info_window.transient(self.root)
        info_window.grab_set()
        
        # Content frame
        content = tk.Frame(info_window, bg="#1a1a1a")
        content.pack(fill=tk.BOTH, expand=True, padx=30, pady=30)
        
        # Title
        title = tk.Label(content, text="HOW TO USE", 
                        font=("Segoe UI", 16, "bold"),
                        fg="#00d4ff", bg="#1a1a1a")
        title.pack(pady=(0, 20))
        
        # Info text
        info_text = """1. Make sure Visual Studio Code is running
   (can be minimized or in background)

2. Enable 'Background Clicks' to avoid cursor movement

3. Click 'START DETECTION' to begin monitoring

4. The program will automatically detect and click:
   • Allow buttons
   • Continue buttons

5. Works even when VS Code is minimized!

Features:
✓ No cursor movement
✓ Background operation
✓ Dark liquid glass design
✓ Modern UI experience"""
        
        info_label = tk.Label(content, text=info_text,
                            font=("Segoe UI", 10),
                            fg="#b0b0b0", bg="#1a1a1a",
                            justify=tk.LEFT)
        info_label.pack()
        
        # Close button
        close_btn = tk.Button(content, text="CLOSE",
                            font=("Segoe UI", 11, "bold"),
                            fg="#ffffff", bg="#2a2a2a",
                            relief="flat", bd=0,
                            padx=30, pady=10,
                            command=info_window.destroy)
        close_btn.pack(pady=(20, 0))
    
    def on_closing(self):
        """Handle window closing."""
        if self.detector.is_running:
            self.detector.stop()
        self.root.destroy()
    
    def run(self):
        """Start the GUI."""
        self.root.mainloop()


def main():
    """Main entry point."""
    try:
        # Check if running in GUI mode
        if len(sys.argv) > 1 and sys.argv[1] == "--no-gui":
            # Command line mode
            detector = VSCodeAllowDetector()
            print("Starting VS Code Allow & Continue Button Detector...")
            print("Dark Liquid Glass Edition")
            print("Press Ctrl+C to stop")
            
            try:
                detector.run_detection_loop()
            except KeyboardInterrupt:
                print("\nStopping detector...")
                detector.stop()
        else:
            # GUI mode with Dark Liquid Glass Design
            app = DetectorGUI()
            app.run()
            
    except Exception as e:
        print(f"Error starting application: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())