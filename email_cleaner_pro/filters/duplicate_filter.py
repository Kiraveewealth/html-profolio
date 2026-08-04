"""
Duplicate Filter Module

This module provides a filter for removing duplicate email addresses.
"""

from typing import Iterator, Set
from .base_filter import BaseFilter
from models.email_record import EmailRecord


class DuplicateFilter(BaseFilter):
    """
    Filter for detecting and removing duplicate email addresses.
    
    This filter tracks seen emails and filters out any duplicates.
    Email comparison is case-insensitive.
    
    Attributes:
        seen_emails (Set[str]): Set of normalized emails already encountered.
    """
    
    def __init__(self):
        """Initialize the duplicate filter with an empty seen set."""
        super().__init__(
            name="Remove Duplicates",
            description="Removes duplicate email addresses"
        )
        self.seen_emails: Set[str] = set()
    
    def reset(self) -> None:
        """Clear the set of seen emails and reset stats."""
        self.seen_emails.clear()
        self.reset_stats()
    
    def apply(self, emails: Iterator[EmailRecord]) -> Iterator[EmailRecord]:
        """
        Apply the duplicate filter to an iterator of email records.
        
        Args:
            emails: An iterator of EmailRecord objects.
            
        Yields:
            EmailRecord: Only unique emails (first occurrence kept).
        """
        if not self.enabled:
            yield from emails
            return
        
        for record in emails:
            # Normalize email for comparison
            normalized = record.email.strip().lower()
            
            if normalized in self.seen_emails:
                self.removed_count += 1
            else:
                self.seen_emails.add(normalized)
                yield record
    
    def get_duplicate_count(self) -> int:
        """
        Get the number of unique emails tracked.
        
        Returns:
            Number of unique emails seen.
        """
        return len(self.seen_emails)
