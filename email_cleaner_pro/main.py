"""
Email Cleaner Pro - Main Application Entry Point

This module serves as the entry point for the Email Cleaner Pro application.
It initializes the GUI and starts the main event loop.

Usage:
    python main.py
"""

import sys
import tkinter as tk
from tkinter import ttk

from gui.main_window import MainWindow


def main():
    """
    Initialize and run the Email Cleaner Pro application.
    
    This function creates the main Tkinter window, initializes
    the MainWindow with all its components, and starts the
    main event loop.
    """
    # Create the root window
    root = tk.Tk()
    
    # Set window title
    root.title("Email Cleaner Pro")
    
    # Set minimum window size
    root.minsize(1024, 768)
    
    # Configure style for modern look
    style = ttk.Style(root)
    style.theme_use('clam')  # Modern theme available on Windows
    
    # Create and display the main window
    app = MainWindow(root)
    
    # Center window on screen
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry(f'+{x}+{y}')
    
    # Start the main event loop
    root.mainloop()


if __name__ == "__main__":
    main()
