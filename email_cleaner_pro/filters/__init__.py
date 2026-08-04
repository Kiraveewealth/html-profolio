"""
Email Cleaner Pro - Filters Package

This package contains email filtering classes for removing
unwanted emails based on various criteria.
"""

from .base_filter import BaseFilter
from .duplicate_filter import DuplicateFilter
from .domain_filter import DomainFilter
from .disposable_filter import DisposableFilter
from .prefix_filter import PrefixFilter
from .filter_manager import FilterManager

__all__ = [
    'BaseFilter',
    'DuplicateFilter',
    'DomainFilter', 
    'DisposableFilter',
    'PrefixFilter',
    'FilterManager'
]
