"""
Custom Widgets Module

This module provides custom Tkinter widgets used throughout
the Email Cleaner Pro application.

Includes:
- ProgressPanel: Progress bar and statistics display
- EmailListbox: Scrollable email list display
- FilterPanel: Filter configuration controls
- LogWindow: Scrollable log display
- StatisticsPanel: Processing statistics panel
- DragDropArea: Drag-and-drop file area
"""

import tkinter as tk
from tkinter import ttk
from typing import Optional, Callable
import os

from models.email_record import EmailRecord
from core.engine import ProcessingStats


class ProgressPanel(ttk.LabelFrame):
    """
    A panel displaying processing progress and statistics.
    
    This widget shows a progress bar, current progress text,
    and processing statistics including valid/invalid counts.
    """
    
    def __init__(self, parent, **kwargs):
        """
        Initialize the progress panel.
        
        Args:
            parent: Parent widget.
            **kwargs: Additional keyword arguments for LabelFrame.
        """
        super().__init__(parent, text="Progress", **kwargs)
        
        # Progress bar
        self.progress_bar = ttk.Progressbar(
            self, 
            mode='determinate',
            maximum=100
        )
        self.progress_bar.pack(fill=tk.X, padx=10, pady=5)
        
        # Progress label
        self.progress_label = ttk.Label(self, text="0 / 0 (0%)")
        self.progress_label.pack(anchor=tk.W, padx=10)
    
    def update_progress(self, current: int, total: int) -> None:
        """
        Update the progress bar and label.
        
        Args:
            current: Current progress value.
            total: Total value for completion.
        """
        if total > 0:
            percentage = (current / total) * 100
            self.progress_bar['value'] = percentage
            self.progress_label.config(text=f"{current:,} / {total:,} ({percentage:.1f}%)")
        else:
            self.progress_bar['value'] = 0
            self.progress_label.config(text="0 / 0 (0%)")
    
    def reset(self) -> None:
        """Reset the progress panel to initial state."""
        self.progress_bar['value'] = 0
        self.progress_label.config(text="0 / 0 (0%)")


class EmailListbox(ttk.Frame):
    """
    A scrollable listbox for displaying email addresses.
    
    This widget combines a Listbox with a Scrollbar and provides
    methods for updating and managing email display.
    """
    
    def __init__(self, parent, **kwargs):
        """
        Initialize the email listbox.
        
        Args:
            parent: Parent widget.
            **kwargs: Additional keyword arguments.
        """
        super().__init__(parent, **kwargs)
        
        # Create scrollbar
        self.scrollbar = ttk.Scrollbar(self)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Create listbox
        self.listbox = tk.Listbox(
            self,
            yscrollcommand=self.scrollbar.set,
            xscrollcommand=self.scrollbar.set,
            selectmode=tk.EXTENDED,
            font=('Consolas', 10)
        )
        self.listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Configure scrollbar
        self.scrollbar.config(command=self.listbox.yview)
    
    def update_emails(self, emails: list[EmailRecord]) -> None:
        """
        Update the listbox with new email records.
        
        Args:
            emails: List of EmailRecord objects to display.
        """
        self.clear()
        for record in emails:
            self.listbox.insert(tk.END, record.email)
    
    def add_email(self, email: str) -> None:
        """
        Add a single email to the listbox.
        
        Args:
            email: Email address to add.
        """
        self.listbox.insert(tk.END, email)
    
    def clear(self) -> None:
        """Remove all items from the listbox."""
        self.listbox.delete(0, tk.END)
    
    def get_selected_emails(self) -> list[str]:
        """
        Get currently selected email addresses.
        
        Returns:
            List of selected email strings.
        """
        indices = self.listbox.curselection()
        return [self.listbox.get(i) for i in indices]
    
    def get_all_emails(self) -> list[str]:
        """
        Get all email addresses in the listbox.
        
        Returns:
            List of all email strings.
        """
        return list(self.listbox.get(0, tk.END))
    
    def set_count_label(self, count: int) -> None:
        """
        Update the count label.
        
        Args:
            count: Number of emails to display.
        """
        if hasattr(self, 'count_label'):
            self.count_label.config(text=f"Total: {count:,}")


class FilterPanel(ttk.LabelFrame):
    """
    A panel for configuring email filters.
    
    This widget provides checkboxes and controls for enabling
    or disabling various email filtering options.
    """
    
    def __init__(self, parent, engine=None, **kwargs):
        """
        Initialize the filter panel.
        
        Args:
            parent: Parent widget.
            engine: Optional EmailProcessingEngine instance.
            **kwargs: Additional keyword arguments for LabelFrame.
        """
        super().__init__(parent, text="Filters", **kwargs)
        
        self.engine = engine
        
        # Create filter variables
        self.remove_duplicates_var = tk.BooleanVar(value=True)
        self.validate_format_var = tk.BooleanVar(value=True)
        self.remove_disposable_var = tk.BooleanVar(value=False)
        self.lowercase_var = tk.BooleanVar(value=True)
        
        # Remove duplicates checkbox
        self.duplicates_check = ttk.Checkbutton(
            self,
            text="Remove Duplicates",
            variable=self.remove_duplicates_var,
            command=self._on_filter_change
        )
        self.duplicates_check.grid(row=0, column=0, sticky=tk.W, padx=5, pady=2)
        
        # Validate format checkbox
        self.validate_check = ttk.Checkbutton(
            self,
            text="Validate Format",
            variable=self.validate_format_var,
            command=self._on_filter_change
        )
        self.validate_check.grid(row=0, column=1, sticky=tk.W, padx=5, pady=2)
        
        # Remove disposable checkbox
        self.disposable_check = ttk.Checkbutton(
            self,
            text="Remove Disposable Emails",
            variable=self.remove_disposable_var,
            command=self._on_filter_change
        )
        self.disposable_check.grid(row=1, column=0, sticky=tk.W, padx=5, pady=2)
        
        # Lowercase checkbox
        self.lowercase_check = ttk.Checkbutton(
            self,
            text="Convert to Lowercase",
            variable=self.lowercase_var,
            command=self._on_filter_change
        )
        self.lowercase_check.grid(row=1, column=1, sticky=tk.W, padx=5, pady=2)
        
        # Domain filter entry
        ttk.Label(self, text="Exclude Domains:").grid(row=2, column=0, sticky=tk.W, padx=5, pady=5)
        self.domain_entry = ttk.Entry(self, width=25)
        self.domain_entry.grid(row=2, column=1, padx=5, pady=2)
        self.domain_entry.bind('<Return>', self._on_domain_add)
        
        # Domain list display
        self.domain_list_label = ttk.Label(self, text="Excluded: none")
        self.domain_list_label.grid(row=3, column=0, columnspan=2, sticky=tk.W, padx=5)
        
        self.excluded_domains: set[str] = set()
        
        # Apply filter changes
        self._on_filter_change()
    
    def _on_filter_change(self) -> None:
        """Handle filter option changes."""
        # Note: In future stages, this will update engine filters dynamically
        pass
    
    def _on_domain_add(self, event=None) -> None:
        """
        Add domain to exclusion list.
        
        Args:
            event: Optional event object from binding.
        """
        domain = self.domain_entry.get().strip().lower()
        if domain:
            self.excluded_domains.add(domain)
            self.domain_entry.delete(0, tk.END)
            self.domain_list_label.config(text=f"Excluded: {', '.join(sorted(self.excluded_domains))}")
    
    def get_active_filters(self) -> dict[str, bool]:
        """
        Get dictionary of active filter states.
        
        Returns:
            Dictionary mapping filter names to their enabled state.
        """
        return {
            'remove_duplicates': self.remove_duplicates_var.get(),
            'validate_format': self.validate_format_var.get(),
            'remove_disposable': self.remove_disposable_var.get(),
            'lowercase': self.lowercase_var.get(),
        }


class LogWindow(ttk.LabelFrame):
    """
    A scrollable text widget for displaying processing logs.
    
    This widget provides a read-only text area with automatic
    scrolling for displaying processing messages and errors.
    """
    
    def __init__(self, parent, **kwargs):
        """
        Initialize the log window.
        
        Args:
            parent: Parent widget.
            **kwargs: Additional keyword arguments for LabelFrame.
        """
        super().__init__(parent, text="Log", **kwargs)
        
        # Create text widget with scrollbars
        self.text_widget = tk.Text(
            self,
            wrap=tk.WORD,
            font=('Consolas', 9),
            state=tk.DISABLED,
            height=8
        )
        self.text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Vertical scrollbar
        v_scrollbar = ttk.Scrollbar(self, orient=tk.VERTICAL, command=self.text_widget.yview)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Horizontal scrollbar
        h_scrollbar = ttk.Scrollbar(self, orient=tk.HORIZONTAL, command=self.text_widget.xview)
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Configure text widget scrolling
        self.text_widget.config(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        # Configure text tags for different log levels
        self.text_widget.tag_configure('info', foreground='#4CAF50')
        self.text_widget.tag_configure('warning', foreground='#FF9800')
        self.text_widget.tag_configure('error', foreground='#F44336')
        self.text_widget.tag_configure('debug', foreground='#2196F3')
    
    def log(self, message: str, level: str = 'info') -> None:
        """
        Add a log message.
        
        Args:
            message: Message to log.
            level: Log level ('info', 'warning', 'error', 'debug').
        """
        self.text_widget.config(state=tk.NORMAL)
        timestamp = self._get_timestamp()
        self.text_widget.insert(tk.END, f"[{timestamp}] ", 'debug')
        self.text_widget.insert(tk.END, f"{message}\n", level)
        self.text_widget.config(state=tk.DISABLED)
        self.text_widget.see(tk.END)
    
    def clear(self) -> None:
        """Clear all log messages."""
        self.text_widget.config(state=tk.NORMAL)
        self.text_widget.delete(1.0, tk.END)
        self.text_widget.config(state=tk.DISABLED)
    
    def _get_timestamp(self) -> str:
        """Get current timestamp string."""
        from datetime import datetime
        return datetime.now().strftime("%H:%M:%S")


class StatisticsPanel(ttk.LabelFrame):
    """
    A panel displaying comprehensive processing statistics.
    
    This widget shows counts for total, valid, invalid,
    duplicate, filtered emails broken down by filter type,
    plus timing and speed information.
    """
    
    def __init__(self, parent, **kwargs):
        """
        Initialize the statistics panel.
        
        Args:
            parent: Parent widget.
            **kwargs: Additional keyword arguments for LabelFrame.
        """
        super().__init__(parent, text="Statistics Dashboard", **kwargs)
        
        # Create statistics grid with all metrics
        self.stats_labels: dict[str, ttk.Label] = {}
        
        # Define all statistics to display
        stats_config = [
            # Original counts
            ('original', 'Original Emails:', 0, 0),
            ('extracted', 'Extracted Valid:', 0, 1),
            
            # Removal breakdown
            ('invalid', 'Invalid Removed:', 1, 0),
            ('duplicates', 'Duplicates Removed:', 1, 1),
            
            # Domain-specific removals
            ('gmail', 'Gmail Removed:', 2, 0),
            ('gov', 'Government Removed:', 2, 1),
            ('edu', 'Education Removed:', 3, 0),
            ('support', 'Support/Service Removed:', 3, 1),
            ('hr', 'HR/Recruiting Removed:', 4, 0),
            ('marketing', 'Marketing/PR Removed:', 4, 1),
            ('placeholder', 'Placeholder Removed:', 5, 0),
            ('disposable', 'Disposable Removed:', 5, 1),
            
            # Final results
            ('final', 'Final Emails:', 6, 0),
            ('elapsed', 'Elapsed Time:', 6, 1),
            ('speed', 'Avg Speed (emails/sec):', 7, 0),
        ]
        
        for key, label_text, row, col in stats_config:
            ttk.Label(self, text=label_text).grid(row=row, column=col*2, sticky=tk.W, padx=10, pady=3)
            self.stats_labels[key] = ttk.Label(self, text="0", anchor=tk.E, font=('Segoe UI', 9, 'bold'))
            self.stats_labels[key].grid(row=row, column=col*2+1, sticky=tk.E, padx=10, pady=3)
    
    def update_stats(self, stats: dict) -> None:
        """
        Update statistics display with comprehensive data.
        
        Args:
            stats: Dictionary with statistic keys and values.
                 Expected keys: original, extracted, invalid, duplicates,
                              gmail, gov, edu, support, hr, marketing,
                              placeholder, disposable, final, elapsed_time, speed
        """
        for key, value in stats.items():
            if key in self.stats_labels:
                # Format elapsed time specially
                if key == 'elapsed':
                    if isinstance(value, float):
                        self.stats_labels[key].config(text=f"{value:.2f}s")
                    else:
                        self.stats_labels[key].config(text=f"{value}")
                # Format speed specially
                elif key == 'speed':
                    if isinstance(value, float):
                        self.stats_labels[key].config(text=f"{value:,.0f}")
                    else:
                        self.stats_labels[key].config(text=f"{value}")
                else:
                    self.stats_labels[key].config(text=f"{value:,}")
    
    def reset(self) -> None:
        """Reset all statistics to zero."""
        for label in self.stats_labels.values():
            label.config(text="0")


class DragDropArea(ttk.LabelFrame):
    """
    A drag-and-drop area for loading files.
    
    This widget provides a visual area where users can drag
    and drop files for processing. Uses tkinterdnd2 for native
    drag-and-drop support, with graceful fallback if unavailable.
    
    Attributes:
        dnd_enabled: True if tkinterdnd2 is available and DnD is enabled.
        on_drop_callback: Callback function for file drops.
    """
    
    # Class-level flag to track if tkinterdnd2 is available
    _dnd_available: bool = False
    _TkinterDnD = None
    _DND_FILES = None
    
    @classmethod
    def _check_dnd_support(cls) -> bool:
        """
        Check if tkinterdnd2 is available.
        
        Returns:
            True if tkinterdnd2 is installed and importable, False otherwise.
        """
        if cls._dnd_available:
            return True
        
        try:
            from tkinterdnd2 import TkinterDnD, DND_FILES
            cls._TkinterDnD = TkinterDnD
            cls._DND_FILES = DND_FILES
            cls._dnd_available = True
            return True
        except ImportError:
            cls._dnd_available = False
            return False
    
    def __init__(self, parent, on_drop: Optional[Callable[[str], None]] = None, **kwargs):
        """
        Initialize the drag-drop area.
        
        Args:
            parent: Parent widget.
            on_drop: Callback function when files are dropped.
            **kwargs: Additional keyword arguments for LabelFrame.
        """
        super().__init__(parent, text="Drag & Drop Files Here", **kwargs)
        
        self.on_drop_callback = on_drop
        self.dragged_files: list[str] = []
        self.dnd_enabled: bool = False
        
        # Create content frame
        content_frame = ttk.Frame(self)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Icon label (using text as placeholder)
        self.icon_label = ttk.Label(
            content_frame,
            text="📁",
            font=('Segoe UI Emoji', 48)
        )
        self.icon_label.pack(pady=(10, 5))
        
        # Instruction label - will be updated based on DnD availability
        self.instruction_label = ttk.Label(
            content_frame,
            text="",
            justify=tk.CENTER
        )
        self.instruction_label.pack(pady=(5, 10))
        
        # Status label
        self.status_label = ttk.Label(
            content_frame,
            text="No files loaded",
            foreground='gray'
        )
        self.status_label.pack()
        
        # Set up drag and drop with fallback
        self._setup_drag_drop()
    
    def _setup_drag_drop(self) -> None:
        """
        Set up drag and drop bindings.
        
        Attempts to use tkinterdnd2 for native drag-and-drop.
        If unavailable, displays a message and disables DnD functionality
        while keeping the visual component for user information.
        """
        # Check for tkinterdnd2 support
        if DragDropArea._check_dnd_support():
            try:
                from tkinterdnd2 import DND_FILES
                
                # Register this widget as a drop target
                self.drop_target_register(DND_FILES)
                
                # Bind drop event
                self.dnd('<<Drop>>', self._on_drop_tkinterdnd2)
                self.dnd('<<DragEnter>>', self._on_drag_enter_tkinterdnd2)
                self.dnd('<<DragLeave>>', self._on_drag_leave_tkinterdnd2)
                
                self.dnd_enabled = True
                self.instruction_label.config(
                    text="Drop TXT or CSV files here\nor use the Open buttons below"
                )
                return
            except Exception:
                # If registration fails, fall back to disabled mode
                pass
        
        # Fallback: tkinterdnd2 not available
        self.dnd_enabled = False
        self.instruction_label.config(
            text="Drag & Drop unavailable\n(Please install tkinterdnd2)\n\nUse the Open buttons below"
        )
        self.status_label.config(text="Drag & Drop disabled - feature unavailable")
    
    def _on_drag_enter_tkinterdnd2(self, event) -> str:
        """
        Handle drag enter event from tkinterdnd2.
        
        Args:
            event: Drag enter event.
            
        Returns:
            Event handling status for tkinterdnd2.
        """
        self.configure(style='DragDropArea.Highlight.TLabelframe')
        self.instruction_label.config(text="Release to load files!")
        return event.action
    
    def _on_drag_leave_tkinterdnd2(self, event) -> str:
        """
        Handle drag leave event from tkinterdnd2.
        
        Args:
            event: Drag leave event.
            
        Returns:
            Event handling status for tkinterdnd2.
        """
        self.configure(style='DragDropArea.TLabelframe')
        self.instruction_label.config(
            text="Drop TXT or CSV files here\nor use the Open buttons below"
        )
        return event.action
    
    def _on_drop_tkinterdnd2(self, event) -> str:
        """
        Handle drop event from tkinterdnd2.
        
        Args:
            event: Drop event containing file paths.
            
        Returns:
            Event handling status for tkinterdnd2.
        """
        # Reset style
        self.configure(style='DragDropArea.TLabelframe')
        
        # Parse dropped files from tkinterdnd2 format
        # tkinterdnd2 returns files separated by spaces, with special formatting
        files_data = event.data
        
        # Handle different formats
        if files_data.startswith('{') and files_data.endswith('}'):
            # Single file with braces
            filepath = files_data[1:-1]
        else:
            # Multiple files or unbraced
            filepath = files_data.split()[0] if files_data else ""
        
        valid_files = []
        if filepath and os.path.isfile(filepath):
            if filepath.lower().endswith(('.txt', '.csv')):
                valid_files.append(filepath)
        
        if valid_files and self.on_drop_callback:
            self.on_drop_callback(valid_files[0])
            self.status_label.config(text=f"Loaded: {os.path.basename(valid_files[0])}")
            self.instruction_label.config(
                text="Drop TXT or CSV files here\nor use the Open buttons below"
            )
        elif filepath:
            # Invalid file type
            ext = os.path.splitext(filepath)[1].lower()
            self.status_label.config(text=f"Unsupported file type: {ext}")
            self.instruction_label.config(
                text="Only TXT and CSV files accepted\nUse the Open buttons below"
            )
        
        return event.action
    
    def set_status(self, status: str) -> None:
        """
        Update the status label.
        
        Args:
            status: Status message to display.
        """
        self.status_label.config(text=status)
    
    def clear_status(self) -> None:
        """Clear the status label."""
        self.status_label.config(text="No files loaded")
