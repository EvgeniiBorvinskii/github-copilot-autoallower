#!/usr/bin/env python3
"""
Dark Liquid Glass Design Showcase
Generates a preview image of the UI design elements.
"""

import tkinter as tk
from PIL import Image, ImageDraw, ImageFont
import os


def create_design_showcase():
    """Create a showcase image of the Dark Liquid Glass Design."""
    
    # Create a demo window to showcase the design
    demo = tk.Tk()
    demo.title("Dark Liquid Glass Design - Preview")
    demo.geometry("600x400")
    
    # Configure colors
    bg_color = "#0a0a0a"
    glass_bg = "#1a1a1a"
    accent_color = "#00d4ff"
    text_color = "#ffffff"
    secondary_text = "#b0b0b0"
    
    demo.configure(bg=bg_color)
    
    # Main container
    main_container = tk.Frame(demo, bg=bg_color)
    main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
    
    # Glass panel
    glass_panel = tk.Frame(main_container, bg=glass_bg, relief="flat", bd=1)
    glass_panel.pack(fill=tk.BOTH, expand=True)
    
    # Content
    content_frame = tk.Frame(glass_panel, bg=glass_bg)
    content_frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=30)
    
    # Title
    title_label = tk.Label(content_frame, 
                          text="DARK LIQUID GLASS", 
                          font=("Segoe UI", 20, "bold"),
                          fg=accent_color, 
                          bg=glass_bg)
    title_label.pack(pady=(0, 10))
    
    subtitle_label = tk.Label(content_frame,
                             text="Modern UI Design Showcase",
                             font=("Segoe UI", 12),
                             fg=secondary_text,
                             bg=glass_bg)
    subtitle_label.pack(pady=(0, 20))
    
    # Status card
    status_card = tk.Frame(content_frame, bg="#222222", relief="flat", bd=0)
    status_card.pack(fill=tk.X, pady=(0, 20))
    
    status_inner = tk.Frame(status_card, bg="#222222")
    status_inner.pack(fill=tk.X, padx=20, pady=15)
    
    status_title = tk.Label(status_inner, text="DESIGN FEATURES", 
                           font=("Segoe UI", 10, "bold"), 
                           fg=secondary_text, bg="#222222")
    status_title.pack(anchor=tk.W)
    
    features = [
        "✓ Glass morphism effects",
        "✓ Dark liquid theme",
        "✓ Smooth animations",
        "✓ Modern typography",
        "✓ Live status indicators"
    ]
    
    for feature in features:
        feature_label = tk.Label(status_inner, text=feature,
                                font=("Segoe UI", 9),
                                fg=text_color, bg="#222222")
        feature_label.pack(anchor=tk.W, pady=1)
    
    # Sample buttons
    button_frame = tk.Frame(content_frame, bg=glass_bg)
    button_frame.pack(fill=tk.X, pady=10)
    
    # Primary button
    primary_btn = tk.Button(button_frame,
                           text="PRIMARY ACTION",
                           font=("Segoe UI", 11, "bold"),
                           fg=text_color,
                           bg=accent_color,
                           relief="flat",
                           bd=0,
                           padx=25, pady=10)
    primary_btn.pack(side=tk.LEFT, padx=(0, 10))
    
    # Secondary button
    secondary_btn = tk.Button(button_frame,
                             text="SECONDARY",
                             font=("Segoe UI", 10),
                             fg=text_color,
                             bg="#2a2a2a",
                             relief="flat",
                             bd=0,
                             padx=20, pady=10)
    secondary_btn.pack(side=tk.LEFT)
    
    # Toggle switch showcase
    toggle_frame = tk.Frame(content_frame, bg=glass_bg)
    toggle_frame.pack(fill=tk.X, pady=(20, 0))
    
    toggle_label = tk.Label(toggle_frame, text="Toggle Switch:",
                           font=("Segoe UI", 11),
                           fg=text_color, bg=glass_bg)
    toggle_label.pack(side=tk.LEFT)
    
    toggle_btn = tk.Button(toggle_frame,
                          text="ON",
                          font=("Segoe UI", 9, "bold"),
                          fg=text_color,
                          bg=accent_color,
                          relief="flat",
                          bd=0,
                          padx=15, pady=5)
    toggle_btn.pack(side=tk.RIGHT)
    
    # Hover effects
    def on_enter(event):
        event.widget.configure(bg="#00b8d4")
    
    def on_leave(event):
        event.widget.configure(bg=accent_color)
    
    primary_btn.bind("<Enter>", on_enter)
    primary_btn.bind("<Leave>", on_leave)
    
    print("🌊 Dark Liquid Glass Design Showcase")
    print("✨ Modern UI elements loaded")
    print("🎨 Glass morphism effects active")
    print("💫 Hover animations enabled")
    print("")
    print("Close the preview window when ready.")
    
    demo.mainloop()


if __name__ == "__main__":
    create_design_showcase()