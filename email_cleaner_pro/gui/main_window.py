"""
Main Window Module

This module defines the main application window for Email Cleaner Pro.
It contains all primary UI components and coordinates user interactions.

Features:
- Resizable window with dark theme
- Menu bar with File, Edit, Tools, Help menus
- Toolbar with action buttons
- Status bar with progress information
- Drag-and-drop file area
- Filter panel with configuration options
- Progress panel with statistics
- Log window for processing messages
- Results listbox for displaying cleaned emails
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from typing import Optional, Callable
import os
import sys

from core.engine import EmailProcessingEngine, ProcessingStats
from models.email_record import EmailRecord
from utils.file_handler import FileHandler
from utils.config import Config
from .widgets import ProgressPanel, EmailListbox, FilterPanel, LogWindow, StatisticsPanel, DragDropArea
from .dialogs import AboutDialog, SettingsDialog


class MainWindow:
    """
    Main application window for Email Cleaner Pro.
    
    This class creates and manages the primary user interface,
    including menu bars, toolbars, file operations panel,
    filter controls, progress display, log window, and results listbox.
    
    Attributes:
        root (tk.Tk): The root Tkinter window.
        engine (EmailProcessingEngine): Processing engine instance.
        file_handler (FileHandler): File I/O handler.
    """
    
    # Dark theme colors
    COLORS = {
        'bg_dark': '#1e1e1e',
        'bg_medium': '#2d2d2d',
        'bg_light': '#3c3c3c',
        'fg_primary': '#ffffff',
        'fg_secondary': '#b0b0b0',
        'accent': '#0078d4',
        'accent_hover': '#1084d8',
        'success': '#4CAF50',
        'warning': '#FF9800',
        'error': '#F44336',
        'border': '#404040',
    }
    
    def __init__(self, root: tk.Tk):
        """
        Initialize the main window.
        
        Args:
            root: The Tkinter root window.
        """
        self.root = root
        self.config = Config()  # Load configuration
        self.engine = EmailProcessingEngine()
        self.file_handler = FileHandler()
        self.current_file_path: Optional[str] = None
        self.processed_emails: list[EmailRecord] = []
        self.is_processing: bool = False
        
        # Configure the root window
        self._configure_window()
        self._apply_dark_theme()
        
        # Create UI components
        self._create_menu_bar()
        self._create_toolbar()
        self._create_main_content()
        self._create_status_bar()
        
        # Set up progress callback
        self.engine.set_progress_callback(self._update_progress)
    
    def _configure_window(self) -> None:
        """Configure window properties and bindings."""
        self.root.geometry("1400x900")
        self.root.title("Email Cleaner Pro")
        self.root.minsize(1000, 700)
        
        # Configure grid weights for resizing
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        
        # Bind window close event
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        
        # Bind keyboard shortcuts
        self._bind_shortcuts()
    
    def _apply_dark_theme(self) -> None:
        """Apply dark theme styling to the application."""
        # Configure ttk styles
        style = ttk.Style()
        
        # Try to use clam theme as base for better customization
        available_themes = style.theme_names()
        if 'clam' in available_themes:
            style.theme_use('clam')
        
        # Configure colors
        bg_dark = self.COLORS['bg_dark']
        bg_medium = self.COLORS['bg_medium']
        bg_light = self.COLORS['bg_light']
        fg_primary = self.COLORS['fg_primary']
        fg_secondary = self.COLORS['fg_secondary']
        accent = self.COLORS['accent']
        border = self.COLORS['border']
        
        # Root window background
        self.root.configure(bg=bg_dark)
        
        # Configure common styles
        style.configure('.', 
                       background=bg_dark,
                       foreground=fg_primary,
                       font=('Segoe UI', 9))
        
        style.configure('TFrame', background=bg_dark)
        style.configure('TLabel', background=bg_dark, foreground=fg_primary)
        style.configure('TButton', background=bg_light, foreground=fg_primary)
        style.map('TButton',
                 background=[('active', accent), ('pressed', accent)],
                 foreground=[('active', fg_primary)])
        
        style.configure('TLabelframe', background=bg_medium, foreground=fg_primary)
        style.configure('TLabelframe.Label', background=bg_medium, foreground=fg_secondary)
        
        style.configure('TPanedwindow', background=border)
        style.configure('TPanedwindow.Sash', background=border)
        
        style.configure('TProgressbar', background=accent, troughcolor=bg_light)
        
        style.configure('Treeview', background=bg_light, foreground=fg_primary, fieldbackground=bg_light)
        style.configure('Treeview.Heading', background=bg_medium, foreground=fg_primary)
        
        style.configure('TMenubutton', background=bg_medium, foreground=fg_primary)
        
        # Configure scrollbars
        style.configure('Vertical.TScrollbar', background=bg_light, troughcolor=bg_dark)
        style.configure('Horizontal.TScrollbar', background=bg_light, troughcolor=bg_dark)
    
    def _create_menu_bar(self) -> None:
        """Create the application menu bar."""
        menubar = tk.Menu(self.root, tearoff=0)
        self.root.config(menu=menubar)
        
        # Configure menu colors for dark theme
        menubar.configure(bg=self.COLORS['bg_medium'], fg=self.COLORS['fg_primary'])
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0, bg=self.COLORS['bg_medium'], 
                           fg=self.COLORS['fg_primary'], activebackground=self.COLORS['accent'],
                           activeforeground=self.COLORS['fg_primary'])
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Open TXT...", command=self._open_txt_file, accelerator="Ctrl+O")
        file_menu.add_command(label="Open CSV...", command=self._open_csv_file, accelerator="Ctrl+C")
        file_menu.add_separator()
        file_menu.add_command(label="Export TXT...", command=self._export_txt, accelerator="Ctrl+E")
        file_menu.add_command(label="Export CSV...", command=self._export_csv, accelerator="Ctrl+Shift+E")
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self._on_close, accelerator="Alt+F4")
        
        # Edit menu
        edit_menu = tk.Menu(menubar, tearoff=0, bg=self.COLORS['bg_medium'],
                           fg=self.COLORS['fg_primary'], activebackground=self.COLORS['accent'],
                           activeforeground=self.COLORS['fg_primary'])
        menubar.add_cascade(label="Edit", menu=edit_menu)
        edit_menu.add_command(label="Clear All", command=self._clear_all, accelerator="Ctrl+Delete")
        edit_menu.add_separator()
        edit_menu.add_command(label="Copy Results", command=self._copy_results, accelerator="Ctrl+C")
        edit_menu.add_command(label="Select All", command=self._select_all, accelerator="Ctrl+A")
        
        # Tools menu
        tools_menu = tk.Menu(menubar, tearoff=0, bg=self.COLORS['bg_medium'],
                            fg=self.COLORS['fg_primary'], activebackground=self.COLORS['accent'],
                            activeforeground=self.COLORS['fg_primary'])
        menubar.add_cascade(label="Tools", menu=tools_menu)
        tools_menu.add_command(label="Settings...", command=self._show_settings)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0, bg=self.COLORS['bg_medium'],
                           fg=self.COLORS['fg_primary'], activebackground=self.COLORS['accent'],
                           activeforeground=self.COLORS['fg_primary'])
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About...", command=self._show_about)
    
    def _bind_shortcuts(self) -> None:
        """Bind keyboard shortcuts."""
        self.root.bind('<Control-o>', lambda e: self._open_txt_file())
        self.root.bind('<Control-c>', lambda e: self._open_csv_file())
        self.root.bind('<Control-e>', lambda e: self._export_txt())
        self.root.bind('<Control-Shift-E>', lambda e: self._export_csv())
        self.root.bind('<Control-Delete>', lambda e: self._clear_all())
        self.root.bind('<Control-a>', lambda e: self._select_all())
    
    def _create_toolbar(self) -> None:
        """Create the toolbar with action buttons."""
        toolbar_frame = ttk.Frame(self.root)
        toolbar_frame.pack(side=tk.TOP, fill=tk.X, padx=5, pady=5)
        
        # Button style configuration
        button_config = {'padding': (10, 5)}
        
        # Open TXT button
        open_txt_btn = ttk.Button(toolbar_frame, text="📂 Open TXT", command=self._open_txt_file, **button_config)
        open_txt_btn.pack(side=tk.LEFT, padx=2)
        
        # Open CSV button
        open_csv_btn = ttk.Button(toolbar_frame, text="📊 Open CSV", command=self._open_csv_file, **button_config)
        open_csv_btn.pack(side=tk.LEFT, padx=2)
        
        # Separator
        ttk.Separator(toolbar_frame, orient=tk.VERTICAL).pack(side=tk.LEFT, padx=10, fill=tk.Y)
        
        # Start Cleaning button
        self.start_btn = ttk.Button(toolbar_frame, text="▶ Start Cleaning", command=self._start_cleaning, **button_config)
        self.start_btn.pack(side=tk.LEFT, padx=2)
        
        # Stop button
        self.stop_btn = ttk.Button(toolbar_frame, text="⏹ Stop", command=self._stop_cleaning, state=tk.DISABLED, **button_config)
        self.stop_btn.pack(side=tk.LEFT, padx=2)
        
        # Separator
        ttk.Separator(toolbar_frame, orient=tk.VERTICAL).pack(side=tk.LEFT, padx=10, fill=tk.Y)
        
        # Export TXT button
        export_txt_btn = ttk.Button(toolbar_frame, text="💾 Export TXT", command=self._export_txt, **button_config)
        export_txt_btn.pack(side=tk.LEFT, padx=2)
        
        # Export CSV button
        export_csv_btn = ttk.Button(toolbar_frame, text="📄 Export CSV", command=self._export_csv, **button_config)
        export_csv_btn.pack(side=tk.LEFT, padx=2)
        
        # Spacer
        ttk.Label(toolbar_frame, text="").pack(side=tk.LEFT, expand=True)
        
        # Settings button
        settings_btn = ttk.Button(toolbar_frame, text="⚙ Settings", command=self._show_settings, **button_config)
        settings_btn.pack(side=tk.RIGHT, padx=2)
        
        # About button
        about_btn = ttk.Button(toolbar_frame, text="ℹ About", command=self._show_about, **button_config)
        about_btn.pack(side=tk.RIGHT, padx=2)
    
    def _create_main_content(self) -> None:
        """Create the main content area."""
        # Main paned window (horizontal split)
        main_paned = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        main_paned.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Left panel - Controls
        left_frame = ttk.Frame(main_paned)
        main_paned.add(left_frame, weight=1)
        
        # Create left panel sections
        self._create_drag_drop_section(left_frame)
        self._create_file_info_section(left_frame)
        self._create_filter_section(left_frame)
        self._create_progress_section(left_frame)
        
        # Right panel - Results and Log
        right_frame = ttk.Frame(main_paned)
        main_paned.add(right_frame, weight=3)
        
        # Create right panel sections
        self._create_results_section(right_frame)
        self._create_log_section(right_frame)
        self._create_statistics_section(right_frame)
    
    def _create_drag_drop_section(self, parent: ttk.Frame) -> None:
        """Create drag and drop section."""
        drag_frame = ttk.LabelFrame(parent, text="File Import")
        drag_frame.pack(fill=tk.X, padx=5, pady=5)
        
        self.drag_drop_area = DragDropArea(drag_frame, on_drop=self._on_file_dropped, height=120)
        self.drag_drop_area.pack(fill=tk.X, padx=10, pady=10)
    
    def _create_file_info_section(self, parent: ttk.Frame) -> None:
        """Create file information section."""
        info_frame = ttk.LabelFrame(parent, text="File Information")
        info_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # File path label
        ttk.Label(info_frame, text="File:").grid(row=0, column=0, sticky=tk.W, padx=10, pady=5)
        self.file_path_label = ttk.Label(info_frame, text="No file loaded", wraplength=300)
        self.file_path_label.grid(row=0, column=1, sticky=tk.W, pady=5)
        
        # Email count label
        ttk.Label(info_frame, text="Emails:").grid(row=1, column=0, sticky=tk.W, padx=10, pady=5)
        self.email_count_label = ttk.Label(info_frame, text="0")
        self.email_count_label.grid(row=1, column=1, sticky=tk.W, pady=5)
    
    def _create_filter_section(self, parent: ttk.Frame) -> None:
        """Create filter configuration section."""
        self.filter_panel = FilterPanel(parent)
        self.filter_panel.pack(fill=tk.X, padx=5, pady=5)
    
    def _create_progress_section(self, parent: ttk.Frame) -> None:
        """Create progress display section."""
        self.progress_panel = ProgressPanel(parent)
        self.progress_panel.pack(fill=tk.X, padx=5, pady=5)
    
    def _create_results_section(self, parent: ttk.Frame) -> None:
        """Create results display section."""
        results_frame = ttk.LabelFrame(parent, text="Cleaned Emails")
        results_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Results listbox
        self.email_listbox = EmailListbox(results_frame)
        self.email_listbox.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Results summary
        summary_frame = ttk.Frame(results_frame)
        summary_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Label(summary_frame, text="Valid emails:").pack(side=tk.LEFT)
        self.valid_count_label = ttk.Label(summary_frame, text="0", font=('Segoe UI', 10, 'bold'))
        self.valid_count_label.pack(side=tk.LEFT, padx=5)
    
    def _create_log_section(self, parent: ttk.Frame) -> None:
        """Create log window section."""
        log_frame = ttk.LabelFrame(parent, text="Processing Log")
        log_frame.pack(fill=tk.X, padx=5, pady=5)
        
        self.log_window = LogWindow(log_frame, height=6)
        self.log_window.pack(fill=tk.X, padx=5, pady=5)
    
    def _create_statistics_section(self, parent: ttk.Frame) -> None:
        """Create statistics panel section."""
        self.stats_panel = StatisticsPanel(parent)
        self.stats_panel.pack(fill=tk.X, padx=5, pady=5)
    
    def _create_status_bar(self) -> None:
        """Create the status bar at the bottom."""
        status_frame = ttk.Frame(self.root)
        status_frame.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Status message
        self.status_label = ttk.Label(status_frame, text="Ready", relief=tk.FLAT, anchor=tk.W)
        self.status_label.pack(side=tk.LEFT, padx=10, pady=5)
        
        # Progress indicator in status bar
        self.status_progress = ttk.Progressbar(status_frame, mode='indeterminate', length=100)
        self.status_progress.pack(side=tk.RIGHT, padx=10, pady=5)
    
    # ==================== File Operations ====================
    
    def _open_txt_file(self) -> None:
        """Open a TXT file dialog to load email list."""
        filepath = filedialog.askopenfilename(
            title="Open TXT File",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if filepath:
            self._load_file(filepath)
    
    def _open_csv_file(self) -> None:
        """Open a CSV file dialog to load email list."""
        filepath = filedialog.askopenfilename(
            title="Open CSV File",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        if filepath:
            self._load_file(filepath)
    
    def _on_file_dropped(self, filepath: str) -> None:
        """Handle dropped file."""
        self._load_file(filepath)
    
    def _load_file(self, filepath: str) -> None:
        """Load email file."""
        try:
            emails = self.file_handler.load_emails(filepath)
            self.current_file_path = filepath
            self.file_path_label.config(text=os.path.basename(filepath))
            self.email_count_label.config(text=f"{len(emails):,}")
            self.status_label.config(text=f"Loaded {len(emails):,} emails from {os.path.basename(filepath)}")
            self.log_window.log(f"Loaded {len(emails):,} emails from {filepath}", 'info')
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load file: {str(e)}")
            self.log_window.log(f"Error loading file: {str(e)}", 'error')
    
    # ==================== Processing Operations ====================
    
    def _start_cleaning(self) -> None:
        """Start the email cleaning process."""
        if not self.current_file_path:
            messagebox.showwarning("Warning", "Please open a file first.")
            return
        
        try:
            emails = self.file_handler.load_emails(self.current_file_path)
            
            if not emails:
                messagebox.showwarning("Warning", "No emails found in file.")
                return
            
            # Update UI for processing state
            self.is_processing = True
            self.start_btn.config(state=tk.DISABLED)
            self.stop_btn.config(state=tk.NORMAL)
            self.status_progress.start()
            self.status_label.config(text="Processing...")
            self.log_window.log("Starting email cleaning process...", 'info')
            
            # Reset panels
            self.progress_panel.reset()
            self.stats_panel.reset()
            
            # Start async processing
            def on_complete(results: list[EmailRecord]):
                self._on_processing_complete(results)
            
            self.engine.process_emails_async(emails, on_complete)
            
        except Exception as e:
            messagebox.showerror("Error", f"Processing failed: {str(e)}")
            self._reset_processing_state()
            self.log_window.log(f"Processing error: {str(e)}", 'error')
    
    def _stop_cleaning(self) -> None:
        """Stop the email cleaning process."""
        self.engine.cancel_processing()
        self.status_label.config(text="Stopping...")
        self.log_window.log("User requested to stop processing", 'warning')
    
    def _on_processing_complete(self, results: list[EmailRecord]) -> None:
        """Handle processing completion."""
        self.processed_emails = results
        self.email_listbox.update_emails(results)
        self.valid_count_label.config(text=f"{len(results):,}")
        
        # Update stats with comprehensive dashboard data
        stats = self.engine.stats
        
        # Get filter breakdown for specific counts
        filter_breakdown = stats.filter_breakdown
        
        self.stats_panel.update_stats({
            'original': stats.total_processed,
            'extracted': stats.valid_emails,
            'invalid': stats.invalid_emails,
            'duplicates': stats.duplicates_removed,
            'gmail': filter_breakdown.get('gmail', 0),
            'gov': filter_breakdown.get('government', 0),
            'edu': filter_breakdown.get('education', 0),
            'support': filter_breakdown.get('prefix', 0),  # Support/service prefixes
            'hr': filter_breakdown.get('hr_recruiting', 0),
            'marketing': filter_breakdown.get('marketing_pr', 0),
            'placeholder': filter_breakdown.get('placeholder', 0),
            'disposable': filter_breakdown.get('disposable', 0),
            'final': len(results),
            'elapsed': stats.elapsed_time,
            'speed': stats.total_processed / stats.elapsed_time if stats.elapsed_time > 0 else 0
        })
        
        self._reset_processing_state()
        self.status_label.config(text=f"Completed: {len(results):,} valid emails found in {stats.elapsed_time:.2f}s")
        self.log_window.log(f"Processing complete. Found {len(results):,} valid emails in {stats.elapsed_time:.2f} seconds ({stats.total_processed / stats.elapsed_time:.0f} emails/sec).", 'success')
    
    def _reset_processing_state(self) -> None:
        """Reset UI to non-processing state."""
        self.is_processing = False
        self.start_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
        self.status_progress.stop()
    
    # ==================== Export Operations ====================
    
    def _export_txt(self) -> None:
        """Export results to TXT file."""
        if not self.processed_emails:
            messagebox.showwarning("Warning", "No results to export.")
            return
        
        filepath = filedialog.asksaveasfilename(
            title="Export TXT",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            defaultextension=".txt"
        )
        
        if filepath:
            self._save_results(filepath)
    
    def _export_csv(self) -> None:
        """Export results to CSV file."""
        if not self.processed_emails:
            messagebox.showwarning("Warning", "No results to export.")
            return
        
        filepath = filedialog.asksaveasfilename(
            title="Export CSV",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            defaultextension=".csv"
        )
        
        if filepath:
            self._save_results(filepath)
    
    def _save_results(self, filepath: str) -> None:
        """Save results to file."""
        try:
            email_strings = [record.email for record in self.processed_emails]
            self.file_handler.save_emails(filepath, email_strings)
            self.status_label.config(text=f"Saved {len(email_strings):,} emails to {os.path.basename(filepath)}")
            self.log_window.log(f"Exported {len(email_strings):,} emails to {filepath}", 'success')
            messagebox.showinfo("Success", f"Saved {len(email_strings):,} emails.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save: {str(e)}")
            self.log_window.log(f"Export error: {str(e)}", 'error')
    
    # ==================== Edit Operations ====================
    
    def _clear_all(self) -> None:
        """Clear all data and reset the UI."""
        if self.is_processing:
            if not messagebox.askyesno("Confirm", "Processing is in progress. Clear anyway?"):
                return
            self.engine.cancel_processing()
        
        self.current_file_path = None
        self.processed_emails = []
        self.file_path_label.config(text="No file loaded")
        self.email_count_label.config(text="0")
        self.email_listbox.clear()
        self.valid_count_label.config(text="0")
        self.progress_panel.reset()
        self.stats_panel.reset()
        self.log_window.clear()
        self._reset_processing_state()
        self.status_label.config(text="Cleared")
        self.drag_drop_area.clear_status()
    
    def _copy_results(self) -> None:
        """Copy results to clipboard."""
        if not self.processed_emails:
            return
        
        email_text = "\n".join([record.email for record in self.processed_emails])
        self.root.clipboard_clear()
        self.root.clipboard_append(email_text)
        self.status_label.config(text="Results copied to clipboard")
        self.log_window.log("Results copied to clipboard", 'info')
    
    def _select_all(self) -> None:
        """Select all emails in the listbox."""
        self.email_listbox.listbox.select_set(0, tk.END)
    
    # ==================== Dialog Operations ====================
    
    def _show_settings(self) -> None:
        """Show the settings dialog."""
        dialog = SettingsDialog(self.root, self.config)
        if dialog.result:
            self.log_window.log("Settings updated and saved", 'info')
    
    def _show_about(self) -> None:
        """Show the about dialog."""
        dialog = AboutDialog(self.root)
    
    # ==================== Progress Updates ====================
    
    def _update_progress(self, current: int, total: int) -> None:
        """Update progress display."""
        self.progress_panel.update_progress(current, total)
    
    # ==================== Window Management ====================
    
    def _on_close(self) -> None:
        """Handle window close event."""
        if self.is_processing:
            if not messagebox.askokcancel("Quit", "Processing is in progress. Quit anyway?"):
                return
            self.engine.cancel_processing()
        
        if messagebox.askokcancel("Quit", "Are you sure you want to quit?"):
            self.root.destroy()
