"""
Unit Tests for Email Validator

This module contains unit tests for the core.validator module.
"""

import unittest
from core.validator import EmailValidator


class TestEmailValidator(unittest.TestCase):
    """Test cases for EmailValidator class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.validator = EmailValidator(test_mode=True)
    
    def test_valid_email(self):
        """Test validation of valid email addresses."""
        valid_emails = [
            "test@example.com",
            "user.name@domain.org",
            "user+tag@gmail.com",
        ]
        for email in valid_emails:
            is_valid, error = self.validator.validate(email)
            self.assertTrue(is_valid, f"{email} should be valid")
    
    def test_invalid_email(self):
        """Test validation of invalid email addresses."""
        invalid_emails = [
            "",
            "notanemail",
            "@nodomain.com",
            "noat.com",
        ]
        for email in invalid_emails:
            is_valid, error = self.validator.validate(email)
            self.assertFalse(is_valid, f"{email} should be invalid")
    
    def test_whitespace_handling(self):
        """Test that whitespace is properly handled."""
        is_valid, error = self.validator.validate("  test@example.com  ")
        self.assertTrue(is_valid)


if __name__ == '__main__':
    unittest.main()
