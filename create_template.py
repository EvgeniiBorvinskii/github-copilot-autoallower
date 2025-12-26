#!/usr/bin/env python3
"""
Template Creator for VS Code Allow Button Detector
Helps users create template images for better button detection.
"""

import cv2
import numpy as np
import pyautogui
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import os
from PIL import Image, ImageTk


class TemplateCreator:
    """GUI tool for creating button templates."""
    
    def __init__(self):
        self.root = tk.Tk()
        self.setup_ui()
        self.screenshot = None
        self.selection_start = None
        self.selection_end = None
        
    def setup_ui(self):
        """Setup the user interface."""
        self.root.title("Template Creator - VS Code Allow Button Detector")
        self.root.geometry("600x500")
        
        # Instructions
        instructions = """Instructions:
1. Take a screenshot when VS Code shows an 'Allow' button
2. Select the area containing the button
3. Save as template for automatic detection

This will help improve the accuracy of button detection."""
        
        ttk.Label(self.root, text=instructions, wraplength=580).pack(pady=10, padx=10)
        
        # Buttons frame
        buttons_frame = ttk.Frame(self.root)
        buttons_frame.pack(pady=10)
        
        ttk.Button(buttons_frame, text="Take Screenshot", 
                  command=self.take_screenshot).pack(side=tk.LEFT, padx=5)
        ttk.Button(buttons_frame, text="Select Area", 
                  command=self.select_area).pack(side=tk.LEFT, padx=5)
        ttk.Button(buttons_frame, text="Save Template", 
                  command=self.save_template).pack(side=tk.LEFT, padx=5)
        
        # Canvas for image display
        self.canvas = tk.Canvas(self.root, bg='white', height=350)
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Status
        self.status_var = tk.StringVar(value="Ready to take screenshot")
        ttk.Label(self.root, textvariable=self.status_var).pack(pady=5)
        
    def take_screenshot(self):
        """Take a screenshot of the current screen."""
        try:
            # Minimize this window temporarily
            self.root.withdraw()
            
            # Wait a moment for the window to hide
            self.root.after(500, self._do_screenshot)
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to take screenshot: {e}")
    
    def _do_screenshot(self):
        """Actually take the screenshot."""
        try:
            self.screenshot = pyautogui.screenshot()
            
            # Show the window again
            self.root.deiconify()
            
            # Display the screenshot on canvas
            self.display_screenshot()
            self.status_var.set("Screenshot taken. Now select the button area.")
            
        except Exception as e:
            self.root.deiconify()
            messagebox.showerror("Error", f"Failed to take screenshot: {e}")
    
    def display_screenshot(self):
        """Display the screenshot on the canvas."""
        if self.screenshot is None:
            return
        
        # Resize screenshot to fit canvas
        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()
        
        if canvas_width <= 1 or canvas_height <= 1:
            # Canvas not ready yet, try again later
            self.root.after(100, self.display_screenshot)
            return
        
        # Calculate scaling
        img_width, img_height = self.screenshot.size
        scale_x = canvas_width / img_width
        scale_y = canvas_height / img_height
        scale = min(scale_x, scale_y, 1.0)  # Don't scale up
        
        new_width = int(img_width * scale)
        new_height = int(img_height * scale)
        
        # Resize image
        resized_img = self.screenshot.resize((new_width, new_height), Image.Resampling.LANCZOS)
        self.canvas_image = ImageTk.PhotoImage(resized_img)
        
        # Clear canvas and display image
        self.canvas.delete("all")
        self.canvas.create_image(canvas_width//2, canvas_height//2, 
                               image=self.canvas_image, anchor=tk.CENTER)
        
        # Store scaling for coordinate conversion
        self.scale_factor = scale
        self.image_offset_x = (canvas_width - new_width) // 2
        self.image_offset_y = (canvas_height - new_height) // 2
    
    def select_area(self):
        """Enable area selection on the canvas."""
        if self.screenshot is None:
            messagebox.showwarning("Warning", "Please take a screenshot first.")
            return
        
        self.status_var.set("Click and drag to select the button area")
        
        # Bind mouse events
        self.canvas.bind("<Button-1>", self.on_selection_start)
        self.canvas.bind("<B1-Motion>", self.on_selection_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_selection_end)
    
    def on_selection_start(self, event):
        """Handle start of area selection."""
        self.selection_start = (event.x, event.y)
        # Clear any existing selection rectangle
        self.canvas.delete("selection")
    
    def on_selection_drag(self, event):
        """Handle dragging during area selection."""
        if self.selection_start is not None:
            # Clear previous rectangle
            self.canvas.delete("selection")
            # Draw new rectangle
            self.canvas.create_rectangle(self.selection_start[0], self.selection_start[1],
                                       event.x, event.y, outline="red", width=2, 
                                       tags="selection")
    
    def on_selection_end(self, event):
        """Handle end of area selection."""
        if self.selection_start is not None:
            self.selection_end = (event.x, event.y)
            self.status_var.set("Area selected. Click 'Save Template' to save.")
    
    def save_template(self):
        """Save the selected area as a template."""
        if self.screenshot is None:
            messagebox.showwarning("Warning", "Please take a screenshot first.")
            return
        
        if self.selection_start is None or self.selection_end is None:
            messagebox.showwarning("Warning", "Please select an area first.")
            return
        
        try:
            # Convert canvas coordinates to image coordinates
            x1 = int((self.selection_start[0] - self.image_offset_x) / self.scale_factor)
            y1 = int((self.selection_start[1] - self.image_offset_y) / self.scale_factor)
            x2 = int((self.selection_end[0] - self.image_offset_x) / self.scale_factor)
            y2 = int((self.selection_end[1] - self.image_offset_y) / self.scale_factor)
            
            # Ensure coordinates are in correct order
            left = min(x1, x2)
            top = min(y1, y2)
            right = max(x1, x2)
            bottom = max(y1, y2)
            
            # Crop the image
            cropped = self.screenshot.crop((left, top, right, bottom))
            
            # Create templates directory if it doesn't exist
            templates_dir = "templates"
            if not os.path.exists(templates_dir):
                os.makedirs(templates_dir)
            
            # Ask for filename
            filename = filedialog.asksaveasfilename(
                initialdir=templates_dir,
                defaultextension=".png",
                filetypes=[("PNG files", "*.png"), ("All files", "*.*")],
                title="Save template as..."
            )
            
            if filename:
                cropped.save(filename)
                messagebox.showinfo("Success", f"Template saved as: {filename}")
                self.status_var.set(f"Template saved: {os.path.basename(filename)}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save template: {e}")
    
    def run(self):
        """Start the template creator."""
        # Wait for canvas to be ready
        self.root.after(100, lambda: None)
        self.root.mainloop()


def main():
    """Main entry point for template creator."""
    app = TemplateCreator()
    app.run()


if __name__ == "__main__":
    main()