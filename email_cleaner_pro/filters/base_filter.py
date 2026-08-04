"""
Base Filter Module

This module defines the abstract base class for all email filters.
All custom filters should inherit from this class.
"""

from abc import ABC, abstractmethod
from typing import Iterator
from models.email_record import EmailRecord


class BaseFilter(ABC):
    """
    Abstract base class for email filters.
    
    All filter implementations must inherit from this class
    and implement the required methods.
    
    Attributes:
        name (str): Human-readable name of the filter.
        description (str): Description of what the filter does.
        enabled (bool): Whether the filter is currently active.
        removed_count (int): Count of emails removed by this filter.
    """
    
    def __init__(self, name: str = "Base Filter", description: str = ""):
        """
        Initialize the base filter.
        
        Args:
            name: Human-readable name for the filter.
            description: Description of filter functionality.
        """
        self.name = name
        self.description = description
        self.enabled = True
        self.removed_count = 0
    
    def reset_stats(self) -> None:
        """Reset the removal counter."""
        self.removed_count = 0
    
    @abstractmethod
    def apply(self, emails: Iterator[EmailRecord]) -> Iterator[EmailRecord]:
        """
        Apply the filter to an iterator of email records.
        
        This method should yield only the emails that pass the filter.
        Implementations must update self.removed_count for rejected emails.
        
        Args:
            emails: An iterator of EmailRecord objects.
            
        Yields:
            EmailRecord: Emails that pass the filter criteria.
        """
        pass
    
    def get_stats(self) -> dict:
        """
        Get statistics about the filter's operation.
        
        Returns:
            Dictionary containing filter metadata and stats.
        """
        return {
            'name': self.name,
            'description': self.description,
            'enabled': self.enabled,
            'removed_count': self.removed_count,
            'class_name': self.__class__.__name__
        }
