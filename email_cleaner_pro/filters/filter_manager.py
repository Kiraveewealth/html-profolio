"""
Filter Manager Module

This module provides a centralized manager for coordinating multiple
email filters and tracking their statistics.
"""

from typing import Iterator, List, Dict, Any, Optional
from models.email_record import EmailRecord
from .base_filter import BaseFilter
from .duplicate_filter import DuplicateFilter
from .domain_filter import DomainFilter
from .disposable_filter import DisposableFilter
from .prefix_filter import PrefixFilter


class FilterManager:
    """
    Centralized manager for coordinating multiple email filters.
    
    This class manages the lifecycle of all filters, applies them
    in sequence, and aggregates statistics from each filter.
    
    Attributes:
        filters (List[BaseFilter]): List of active filters.
    """
    
    def __init__(self):
        """Initialize the filter manager with default filters."""
        self.filters: List[BaseFilter] = []
        self._setup_default_filters()
    
    def _setup_default_filters(self):
        """Set up the default filter configuration."""
        # Create default filters with specified defaults
        self.duplicate_filter = DuplicateFilter()
        self.domain_filter = DomainFilter()
        self.disposable_filter = DisposableFilter(use_defaults=True)
        self.prefix_filter = PrefixFilter(use_defaults=True)
        
        # Add to filter list (order matters for processing)
        # Duplicates first, then domain, then disposable, then prefix
        self.filters = [
            self.duplicate_filter,
            self.domain_filter,
            self.disposable_filter,
            self.prefix_filter,
        ]
    
    def add_filter(self, filter_instance: BaseFilter) -> None:
        """
        Add a custom filter to the filter chain.
        
        Args:
            filter_instance: The filter to add.
        """
        self.filters.append(filter_instance)
    
    def remove_filter(self, filter_name: str) -> bool:
        """
        Remove a filter by name.
        
        Args:
            filter_name: Name of the filter to remove.
            
        Returns:
            True if filter was found and removed, False otherwise.
        """
        for i, f in enumerate(self.filters):
            if f.name == filter_name:
                self.filters.pop(i)
                return True
        return False
    
    def get_filter(self, filter_name: str) -> Optional[BaseFilter]:
        """
        Get a filter by name.
        
        Args:
            filter_name: Name of the filter to find.
            
        Returns:
            The filter instance or None if not found.
        """
        for f in self.filters:
            if f.name == filter_name:
                return f
        return None
    
    def enable_filter(self, filter_name: str) -> bool:
        """
        Enable a filter by name.
        
        Args:
            filter_name: Name of the filter to enable.
            
        Returns:
            True if filter was found and enabled, False otherwise.
        """
        f = self.get_filter(filter_name)
        if f:
            f.enabled = True
            return True
        return False
    
    def disable_filter(self, filter_name: str) -> bool:
        """
        Disable a filter by name.
        
        Args:
            filter_name: Name of the filter to disable.
            
        Returns:
            True if filter was found and disabled, False otherwise.
        """
        f = self.get_filter(filter_name)
        if f:
            f.enabled = False
            return True
        return False
    
    def reset_all_stats(self) -> None:
        """Reset statistics for all filters."""
        for f in self.filters:
            f.reset_stats()
    
    def apply_all(self, emails: Iterator[EmailRecord]) -> Iterator[EmailRecord]:
        """
        Apply all enabled filters in sequence to an iterator of emails.
        
        Filters are applied in the order they appear in the filters list.
        Each filter receives the output of the previous filter.
        
        Args:
            emails: An iterator of EmailRecord objects.
            
        Yields:
            EmailRecord: Emails that pass all enabled filters.
        """
        result = emails
        
        for f in self.filters:
            if f.enabled:
                result = f.apply(result)
        
        yield from result
    
    def get_all_stats(self) -> Dict[str, Any]:
        """
        Get aggregated statistics from all filters.
        
        Returns:
            Dictionary containing stats from each filter and totals.
        """
        stats = {
            'filters': {},
            'total_removed': 0,
            'filter_count': len(self.filters),
            'enabled_count': sum(1 for f in self.filters if f.enabled)
        }
        
        for f in self.filters:
            filter_stats = f.get_stats()
            stats['filters'][f.name] = filter_stats
            stats['total_removed'] += filter_stats.get('removed_count', 0)
        
        return stats
    
    def get_removal_breakdown(self) -> Dict[str, int]:
        """
        Get a breakdown of removals by filter.
        
        Returns:
            Dictionary mapping filter names to removal counts.
        """
        breakdown = {}
        for f in self.filters:
            if f.enabled:
                breakdown[f.name] = f.removed_count
        return breakdown
    
    def sort_emails(self, emails: List[EmailRecord], 
                    ascending: bool = True) -> List[EmailRecord]:
        """
        Sort a list of emails alphabetically.
        
        Args:
            emails: List of EmailRecord objects to sort.
            ascending: If True, sort A-Z; if False, sort Z-A.
            
        Returns:
            Sorted list of EmailRecord objects.
        """
        return sorted(emails, key=lambda r: r.email.lower(), reverse=not ascending)
    
    @property
    def available_filters(self) -> List[Dict[str, Any]]:
        """
        Get information about all available filters.
        
        Returns:
            List of dictionaries containing filter info.
        """
        return [f.get_stats() for f in self.filters]
