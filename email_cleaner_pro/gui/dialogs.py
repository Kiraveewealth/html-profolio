"""
Dialog Windows Module

This module provides dialog windows for the Email Cleaner Pro application,
including About and Settings dialogs.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional


class AboutDialog:
    """
    About dialog displaying application information.
    
    This dialog shows version information, description,
    and copyright details for Email Cleaner Pro.
    """
    
    def __init__(self, parent: tk.Tk):
        """
        Initialize and display the about dialog.
        
        Args:
            parent: Parent window.
        """
        self.result = False
        
        # Create top-level dialog
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("About Email Cleaner Pro")
        self.dialog.resizable(False, False)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Center dialog on parent
        self._center_dialog(parent)
        
        # Create dialog content
        self._create_content()
        
        # Wait for dialog to close
        parent.wait_window(self.dialog)
    
    def _center_dialog(self, parent: tk.Tk) -> None:
        """Center the dialog on the parent window."""
        self.dialog.update_idletasks()
        width = self.dialog.winfo_width()
        height = self.dialog.winfo_height()
        x = (parent.winfo_x() + parent.winfo_width() // 2) - (width // 2)
        y = (parent.winfo_y() + parent.winfo_height() // 2) - (height // 2)
        self.dialog.geometry(f"+{x}+{y}")
    
    def _create_content(self) -> None:
        """Create the dialog content."""
        main_frame = ttk.Frame(self.dialog, padding=20)
        main_frame.pack()
        
        # Application name
        title_label = ttk.Label(
            main_frame,
            text="Email Cleaner Pro",
            font=('Helvetica', 16, 'bold')
        )
        title_label.pack(pady=(0, 5))
        
        # Version
        version_label = ttk.Label(
            main_frame,
            text="Version 1.0.0",
            font=('Helvetica', 10)
        )
        version_label.pack(pady=(0, 15))
        
        # Description
        description = (
            "A professional desktop application for cleaning\n"
            "large email lists efficiently.\n\n"
            "Features:\n"
            "• Remove duplicates\n"
            "• Validate email format\n"
            "• Filter by domain\n"
            "• Export in multiple formats"
        )
        desc_label = ttk.Label(main_frame, text=description, justify=tk.CENTER)
        desc_label.pack(pady=(0, 15))
        
        # Copyright
        copyright_label = ttk.Label(
            main_frame,
            text="© 2024 Email Cleaner Pro Development Team",
            font=('Helvetica', 9)
        )
        copyright_label.pack(pady=(0, 15))
        
        # OK button
        ok_button = ttk.Button(
            main_frame,
            text="OK",
            command=self._on_ok,
            width=10
        )
        ok_button.pack()
    
    def _on_ok(self) -> None:
        """Handle OK button click."""
        self.result = True
        self.dialog.destroy()


class SettingsDialog:
    """
    Settings dialog for configuring application preferences.
    
    This dialog allows users to configure various application
    settings such as validation options, file handling, and UI preferences.
    """
    
    def __init__(self, parent: tk.Tk, config=None):
        """
        Initialize and display the settings dialog.
        
        Args:
            parent: Parent window.
            config: Optional Config instance to load/save settings.
        """
        self.result = False
        self.settings_changed = False
        self.config = config
        
        # Load current settings
        self._load_settings()
        
        # Create top-level dialog
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Settings")
        self.dialog.resizable(False, False)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Center dialog on parent
        self._center_dialog(parent)
        
        # Create dialog content
        self._create_content()
        
        # Wait for dialog to close
        parent.wait_window(self.dialog)
    
    def _load_settings(self) -> None:
        """Load settings from config or use defaults."""
        if self.config:
            self.dark_mode = self.config.get('dark_mode', True)
            self.output_folder = self.config.get('output_folder', '')
            self.auto_sort = self.config.get('auto_sort', True)
            self.auto_duplicate_removal = self.config.get('automatic_duplicate_removal', True)
            self.validate_format = self.config.get('validate_format', True)
            self.auto_backup = self.config.get('auto_backup', True)
        else:
            self.dark_mode = True
            self.output_folder = ''
            self.auto_sort = True
            self.auto_duplicate_removal = True
            self.validate_format = True
            self.auto_backup = True
    
    def _center_dialog(self, parent: tk.Tk) -> None:
        """Center the dialog on the parent window."""
        self.dialog.update_idletasks()
        width = self.dialog.winfo_width()
        height = self.dialog.winfo_height()
        x = (parent.winfo_x() + parent.winfo_width() // 2) - (width // 2)
        y = (parent.winfo_y() + parent.winfo_height() // 2) - (height // 2)
        self.dialog.geometry(f"+{x}+{y}")
    
    def _create_content(self) -> None:
        """Create the dialog content."""
        main_frame = ttk.Frame(self.dialog, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create notebook for tabbed interface
        notebook = ttk.Notebook(main_frame)
        notebook.pack(fill=tk.BOTH, expand=True)
        
        # Appearance tab
        appearance_frame = ttk.Frame(notebook, padding=10)
        notebook.add(appearance_frame, text="Appearance")
        self._create_appearance_tab(appearance_frame)
        
        # Processing tab
        processing_frame = ttk.Frame(notebook, padding=10)
        notebook.add(processing_frame, text="Processing")
        self._create_processing_tab(processing_frame)
        
        # File Handling tab
        file_frame = ttk.Frame(notebook, padding=10)
        notebook.add(file_frame, text="File Handling")
        self._create_file_tab(file_frame)
        
        # Validation tab
        validation_frame = ttk.Frame(notebook, padding=10)
        notebook.add(validation_frame, text="Validation")
        self._create_validation_tab(validation_frame)
        
        # Buttons frame
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(10, 0))
        
        # Save button
        save_button = ttk.Button(
            button_frame,
            text="Save",
            command=self._on_save,
            width=10
        )
        save_button.pack(side=tk.RIGHT, padx=5)
        
        # Cancel button
        cancel_button = ttk.Button(
            button_frame,
            text="Cancel",
            command=self._on_cancel,
            width=10
        )
        cancel_button.pack(side=tk.RIGHT, padx=5)
        
        # Apply button
        apply_button = ttk.Button(
            button_frame,
            text="Apply",
            command=self._on_apply,
            width=10
        )
        apply_button.pack(side=tk.RIGHT, padx=5)
    
    def _create_appearance_tab(self, parent: ttk.Frame) -> None:
        """Create the appearance settings tab."""
        # Dark mode option
        self.dark_mode_var = tk.BooleanVar(value=self.dark_mode)
        dark_mode_check = ttk.Checkbutton(
            parent,
            text="Enable Dark Mode",
            variable=self.dark_mode_var
        )
        dark_mode_check.grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        
        ttk.Label(parent, text="(Requires restart to take effect)").grid(
            row=0, column=1, sticky=tk.W, padx=5, pady=5
        )
    
    def _create_processing_tab(self, parent: ttk.Frame) -> None:
        """Create the processing settings tab."""
        # Auto-sort option
        self.auto_sort_var = tk.BooleanVar(value=self.auto_sort)
        sort_check = ttk.Checkbutton(
            parent,
            text="Automatically sort results alphabetically",
            variable=self.auto_sort_var
        )
        sort_check.grid(row=0, column=0, sticky=tk.W, padx=5, pady=5, columnspan=2)
        
        # Auto duplicate removal option
        self.auto_dup_var = tk.BooleanVar(value=self.auto_duplicate_removal)
        dup_check = ttk.Checkbutton(
            parent,
            text="Automatically remove duplicates (default enabled)",
            variable=self.auto_dup_var
        )
        dup_check.grid(row=1, column=0, sticky=tk.W, padx=5, pady=5, columnspan=2)
    
    def _create_file_tab(self, parent: ttk.Frame) -> None:
        """Create the file handling settings tab."""
        # Output folder option
        ttk.Label(parent, text="Output Folder:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        
        self.output_folder_var = tk.StringVar(value=self.output_folder)
        output_entry = ttk.Entry(parent, textvariable=self.output_folder_var, width=40)
        output_entry.grid(row=0, column=1, sticky=tk.W, padx=5, pady=5)
        
        browse_btn = ttk.Button(
            parent,
            text="Browse...",
            command=self._browse_output_folder
        )
        browse_btn.grid(row=0, column=2, padx=5, pady=5)
        
        ttk.Label(
            parent, 
            text="(Leave empty to save in same folder as source)",
            font=('Segoe UI', 8),
            foreground='gray'
        ).grid(row=1, column=0, columnspan=3, sticky=tk.W, padx=5)
        
        # Auto backup option
        self.auto_backup_var = tk.BooleanVar(value=self.auto_backup)
        backup_check = ttk.Checkbutton(
            parent,
            text="Create backup before processing",
            variable=self.auto_backup_var
        )
        backup_check.grid(row=2, column=0, sticky=tk.W, padx=5, pady=5, columnspan=2)
    
    def _create_validation_tab(self, parent: ttk.Frame) -> None:
        """Create the validation settings tab."""
        # Validate format option
        self.validate_format_var = tk.BooleanVar(value=self.validate_format)
        validate_check = ttk.Checkbutton(
            parent,
            text="Validate email format (RFC 5322 compatible)",
            variable=self.validate_format_var
        )
        validate_check.grid(row=0, column=0, sticky=tk.W, padx=5, pady=5, columnspan=2)
    
    def _browse_output_folder(self) -> None:
        """Open folder browser dialog."""
        folder = filedialog.askdirectory(title="Select Output Folder")
        if folder:
            self.output_folder_var.set(folder)
    
    def _on_save(self) -> None:
        """Handle Save button click."""
        self.result = True
        self.settings_changed = True
        self._save_settings()
        self.dialog.destroy()
    
    def _on_cancel(self) -> None:
        """Handle Cancel button click."""
        self.result = False
        self.dialog.destroy()
    
    def _on_apply(self) -> None:
        """Handle Apply button click."""
        self.result = True
        self.settings_changed = True
        self._save_settings()
    
    def _save_settings(self) -> None:
        """Save settings to config."""
        if self.config:
            self.config.set('dark_mode', self.dark_mode_var.get())
            self.config.set('output_folder', self.output_folder_var.get())
            self.config.set('auto_sort', self.auto_sort_var.get())
            self.config.set('automatic_duplicate_removal', self.auto_dup_var.get())
            self.config.set('validate_format', self.validate_format_var.get())
            self.config.set('auto_backup', self.auto_backup_var.get())
            self.config.save()
