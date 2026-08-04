"""
Unit Tests for Email Filters

This module contains unit tests for the filters module.
"""

import unittest
from filters.duplicate_filter import DuplicateFilter
from filters.domain_filter import DomainFilter
from filters.disposable_filter import DisposableFilter


class TestDuplicateFilter(unittest.TestCase):
    """Test cases for DuplicateFilter class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.filter = DuplicateFilter()
    
    def test_first_email_not_filtered(self):
        """Test that first occurrence is not filtered."""
        result = self.filter.should_filter("test@example.com")
        self.assertFalse(result)
    
    def test_duplicate_is_filtered(self):
        """Test that duplicate emails are filtered."""
        self.filter.should_filter("test@example.com")
        result = self.filter.should_filter("test@example.com")
        self.assertTrue(result)
    
    def test_case_insensitive(self):
        """Test that duplicates are detected case-insensitively."""
        self.filter.should_filter("Test@Example.com")
        result = self.filter.should_filter("test@example.com")
        self.assertTrue(result)
    
    def test_reset(self):
        """Test that reset clears seen emails."""
        self.filter.should_filter("test@example.com")
        self.filter.reset()
        result = self.filter.should_filter("test@example.com")
        self.assertFalse(result)


class TestDomainFilter(unittest.TestCase):
    """Test cases for DomainFilter class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.filter = DomainFilter(['spam.com', 'junk.org'])
    
    def test_excluded_domain_filtered(self):
        """Test that emails from excluded domains are filtered."""
        result = self.filter.should_filter("user@spam.com")
        self.assertTrue(result)
    
    def test_allowed_domain_not_filtered(self):
        """Test that emails from allowed domains pass through."""
        result = self.filter.should_filter("user@gmail.com")
        self.assertFalse(result)
    
    def test_add_domain(self):
        """Test adding domains to exclusion list."""
        self.filter.add_domain("blocked.com")
        result = self.filter.should_filter("user@blocked.com")
        self.assertTrue(result)


class TestDisposableFilter(unittest.TestCase):
    """Test cases for DisposableFilter class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.filter = DisposableFilter(use_defaults=True)
    
    def test_known_disposable_filtered(self):
        """Test that known disposable emails are filtered."""
        result = self.filter.should_filter("user@mailinator.com")
        self.assertTrue(result)
    
    def test_normal_email_not_filtered(self):
        """Test that normal emails are not filtered."""
        result = self.filter.should_filter("user@gmail.com")
        self.assertFalse(result)
    
    def test_custom_domain(self):
        """Test adding custom disposable domains."""
        self.filter.add_domain("fakedisposable.com")
        result = self.filter.should_filter("user@fakedisposable.com")
        self.assertTrue(result)


if __name__ == '__main__':
    unittest.main()
