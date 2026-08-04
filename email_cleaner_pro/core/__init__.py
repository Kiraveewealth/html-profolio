"""
Email Cleaner Pro - Core Package

This package contains the core business logic for email processing,
validation, and cleaning operations.
"""

from .engine import EmailProcessingEngine
from .validator import EmailValidator

__all__ = ['EmailProcessingEngine', 'EmailValidator']
