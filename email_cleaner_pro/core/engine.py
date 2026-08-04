"""
Email Processing Engine Module

This module contains the main processing engine for cleaning email lists.
It coordinates filters, validators, and file operations with support for
large files using generators.
"""

import threading
from typing import Callable, Optional, Generator, List as TypedList, Iterator
from dataclasses import dataclass, field

from .validator import EmailValidator
from models.email_record import EmailRecord
from filters.filter_manager import FilterManager


@dataclass
class ProcessingStats:
    """Statistics from email processing operation."""
    total_processed: int = 0
    valid_emails: int = 0
    invalid_emails: int = 0
    duplicates_removed: int = 0
    filtered_out: int = 0
    filter_breakdown: dict = field(default_factory=dict)
    errors: TypedList[str] = field(default_factory=list)
    # Timing statistics
    elapsed_time: float = 0.0
    start_time: float = 0.0
    end_time: float = 0.0


class EmailProcessingEngine:
    """
    Main engine for processing and cleaning email lists.
    
    This class orchestrates the entire email cleaning process,
    applying filters, validating emails, and tracking progress.
    Supports both list-based and generator-based processing for
    memory efficiency with large files.
    
    Attributes:
        validator (EmailValidator): Email validation instance.
        filter_manager (FilterManager): Manager for all filters.
        stats (ProcessingStats): Processing statistics.
    """
    
    def __init__(self):
        """Initialize the processing engine with default settings."""
        self.validator = EmailValidator()
        self.filter_manager = FilterManager()
        self.stats = ProcessingStats()
        self._cancel_flag = False
        self._progress_callback: Optional[Callable[[int, int], None]] = None
        self._log_callback: Optional[Callable[[str, str], None]] = None
    
    def set_progress_callback(self, callback: Callable[[int, int], None]) -> None:
        """
        Set a callback function for progress updates.
        
        Args:
            callback: Function that accepts (current, total) parameters.
        """
        self._progress_callback = callback
    
    def set_log_callback(self, callback: Callable[[str, str], None]) -> None:
        """
        Set a callback function for log messages.
        
        Args:
            callback: Function that accepts (message, level) parameters.
        """
        self._log_callback = callback
    
    def _log(self, message: str, level: str = "info") -> None:
        """
        Send a log message via the callback.
        
        Args:
            message: The log message.
            level: Log level ('info', 'warning', 'error', 'debug').
        """
        if self._log_callback:
            self._log_callback(message, level)
    
    def cancel_processing(self) -> None:
        """Signal the processing engine to cancel current operation."""
        self._cancel_flag = True
        self._log("Processing cancelled by user", "warning")
    
    def reset_stats(self) -> None:
        """Reset processing statistics."""
        self.stats = ProcessingStats()
        self._cancel_flag = False
        self.filter_manager.reset_all_stats()
    
    def _apply_filters_and_validation(self, emails: Iterator[str]) -> Iterator[EmailRecord]:
        """
        Apply filters and validation to an iterator of email strings.
        
        This internal method handles the core logic of filtering duplicates,
        applying domain/prefix/disposable filters, and validating emails.
        
        Args:
            emails: Iterator of raw email strings.
            
        Yields:
            EmailRecord objects for valid, non-filtered emails.
        """
        seen_emails: set[str] = set()
        
        for email_str in emails:
            # Check for cancellation
            if self._cancel_flag:
                self.stats.errors.append("Processing cancelled by user")
                break
            
            self.stats.total_processed += 1
            
            # Normalize email: strip whitespace and convert to lowercase
            normalized_email = email_str.strip().lower()
            
            # Skip empty emails
            if not normalized_email:
                self.stats.invalid_emails += 1
                continue
            
            # Create email record for filter pipeline
            record = EmailRecord(email=normalized_email, is_valid=True)
            
            # Check for duplicates first (before filter manager)
            if normalized_email in seen_emails:
                self.stats.duplicates_removed += 1
                continue
            
            # Validate email format using RFC-compatible regex
            is_valid, error_msg = self.validator.validate(normalized_email)
            if not is_valid:
                self.stats.invalid_emails += 1
                continue
            
            # Mark as seen before yielding
            seen_emails.add(normalized_email)
            self.stats.valid_emails += 1
            yield record
    
    def process_emails(self, emails: TypedList[str]) -> TypedList[EmailRecord]:
        """
        Process a list of email addresses through all filters and validation.
        
        Args:
            emails: List of raw email strings to process.
            
        Returns:
            List of EmailRecord objects containing valid, non-filtered emails.
        """
        import time
        
        self.reset_stats()
        results: TypedList[EmailRecord] = []
        total = len(emails)
        
        # Record start time
        self.stats.start_time = time.time()
        
        self._log(f"Starting processing of {total} emails", "info")
        
        # Convert list to iterator for filter pipeline
        email_iter = iter(emails)
        
        # Apply validation and basic duplicate check
        validated = self._apply_filters_and_validation(email_iter)
        
        # Apply filter manager pipeline
        filtered = self.filter_manager.apply_all(validated)
        
        # Collect results
        for record in filtered:
            results.append(record)
        
        # Record end time and calculate elapsed
        self.stats.end_time = time.time()
        self.stats.elapsed_time = self.stats.end_time - self.stats.start_time
        
        # Get filter breakdown stats
        self.stats.filter_breakdown = self.filter_manager.get_removal_breakdown()
        self.stats.filtered_out = sum(self.stats.filter_breakdown.values())
        
        # Calculate average speed (emails per second)
        if self.stats.elapsed_time > 0:
            avg_speed = total / self.stats.elapsed_time
            self._log(f"Processing complete in {self.stats.elapsed_time:.2f}s ({avg_speed:.0f} emails/sec). Valid emails: {len(results)}", "info")
        else:
            self._log(f"Processing complete. Valid emails: {len(results)}", "info")
        
        return results
    
    def process_emails_generator(self, email_generator: Generator[str, None, None], 
                                  total_count: int = 0) -> Generator[EmailRecord, None, None]:
        """
        Process emails from a generator for memory-efficient streaming.
        
        This method yields EmailRecord objects one at a time, making it
        ideal for processing very large files (>500K emails) without
        loading everything into memory.
        
        Args:
            email_generator: A generator yielding email strings.
            total_count: Total number of emails (for progress tracking).
                        If 0, progress updates will show processed count only.
            
        Yields:
            EmailRecord objects for valid, non-filtered emails.
        """
        self.reset_stats()
        
        self._log("Starting streaming email processing", "info")
        
        # Apply validation and basic duplicate check
        validated = self._apply_filters_and_validation(email_generator)
        
        # Apply filter manager pipeline
        filtered = self.filter_manager.apply_all(validated)
        
        index = 0
        for record in filtered:
            index += 1
            
            # Update progress periodically
            if self._progress_callback and total_count > 0:
                if total_count > 10000:
                    if index % 1000 == 0:
                        self._progress_callback(index, total_count)
                else:
                    self._progress_callback(index, total_count)
            
            yield record
        
        # Get filter breakdown stats
        self.stats.filter_breakdown = self.filter_manager.get_removal_breakdown()
        self.stats.filtered_out = sum(self.stats.filter_breakdown.values())
        
        self._log(f"Streaming processing complete. Valid emails: {index}", "info")
    
    def process_emails_async(self, emails: TypedList[str], 
                            completion_callback: Callable[[TypedList[EmailRecord]], None]) -> threading.Thread:
        """
        Process emails asynchronously in a background thread.
        
        Args:
            emails: List of email strings to process.
            completion_callback: Function called when processing completes.
            
        Returns:
            The background thread object.
        """
        def worker():
            results = self.process_emails(emails)
            completion_callback(results)
        
        thread = threading.Thread(target=worker, daemon=True)
        thread.start()
        return thread
    
    def get_stats(self) -> ProcessingStats:
        """
        Get current processing statistics.
        
        Returns:
            ProcessingStats object with current statistics.
        """
        return self.stats
    
    def get_stats_dict(self) -> dict:
        """
        Get processing statistics as a dictionary.
        
        Returns:
            Dictionary with statistic names and values.
        """
        return {
            'total_processed': self.stats.total_processed,
            'valid_emails': self.stats.valid_emails,
            'invalid_emails': self.stats.invalid_emails,
            'duplicates_removed': self.stats.duplicates_removed,
            'filtered_out': self.stats.filtered_out,
            'filter_breakdown': self.stats.filter_breakdown.copy(),
            'errors': self.stats.errors.copy()
        }
    
    def get_filter_stats(self) -> dict:
        """
        Get detailed statistics from all filters.
        
        Returns:
            Dictionary containing stats from each filter.
        """
        return self.filter_manager.get_all_stats()
    
    def sort_results(self, emails: TypedList[EmailRecord], 
                     ascending: bool = True) -> TypedList[EmailRecord]:
        """
        Sort a list of email records alphabetically.
        
        Args:
            emails: List of EmailRecord objects to sort.
            ascending: If True, sort A-Z; if False, sort Z-A.
            
        Returns:
            Sorted list of EmailRecord objects.
        """
        return self.filter_manager.sort_emails(emails, ascending)
