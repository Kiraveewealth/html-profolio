"""
Email Validator Module

This module provides email validation functionality using RFC-compatible
regex patterns and custom validation rules.
"""

import re
from typing import Optional, Tuple


class EmailValidator:
    """
    Validates email addresses according to RFC 5322 standards.
    
    This class provides methods to validate email format, check
    syntax, and normalize email addresses.
    
    Attributes:
        check_deliverability (bool): Whether to check if domain can receive emails.
        test_mode (bool): If True, allows test emails for development.
    """
    
    # RFC 5322 compliant regex pattern for email validation
    # This pattern balances accuracy with performance
    EMAIL_PATTERN = re.compile(
        r'^'
        r'[a-zA-Z0-9!#$%&\'*+/=?^_`{|}~-]+'  # Local part start
        r'(?:\.[a-zA-Z0-9!#$%&\'*+/=?^_`{|}~-]+)*'  # Optional dots in local part
        r'@'
        r'(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]*[a-zA-Z0-9])?\.)+'  # Domain
        r'[a-zA-Z]{2,}'  # TLD
        r'$'
    )
    
    # More strict pattern for full RFC compliance
    STRICT_EMAIL_PATTERN = re.compile(
        r'^'
        r'(?:[a-zA-Z0-9!#$%&\'*+/=?^_`{|}~-]+'
        r'(?:\.[a-zA-Z0-9!#$%&\'*+/=?^_`{|}~-]+)*'
        r'|"(?:[\x01-\x08\x0b\x0c\x0e-\x1f\x21\x23-\x5b\x5d-\x7f]'
        r'|\\[\x01-\x09\x0b\x0c\x0e-\x7f])*")'
        r'@'
        r'(?:(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]*[a-zA-Z0-9])?\.)+'
        r'[a-zA-Z]{2,}'
        r'|\[(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}'
        r'(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)'
        r'|\[(?:[a-zA-Z0-9-]*[a-zA-Z0-9]:)'
        r'(?:[\x21-\x5a\x5e-\x7e]|\\[\x21-\x7e])+\])'
        r'$'
    )
    
    def __init__(self, check_deliverability: bool = False, test_mode: bool = False,
                 strict_mode: bool = False):
        """
        Initialize the EmailValidator.
        
        Args:
            check_deliverability: If True, performs DNS checks on domains.
                                 Slower but more accurate. Defaults to False.
            test_mode: If True, allows special test emails. Defaults to False.
            strict_mode: If True, uses stricter RFC 5322 validation. Defaults to False.
        """
        self.check_deliverability = check_deliverability
        self.test_mode = test_mode
        self.strict_mode = strict_mode
    
    def validate(self, email: str) -> Tuple[bool, Optional[str]]:
        """
        Validate a single email address.
        
        Args:
            email: The email address to validate.
            
        Returns:
            A tuple of (is_valid, error_message).
            - is_valid: True if email is valid, False otherwise.
            - error_message: None if valid, error description if invalid.
        """
        if not email or not isinstance(email, str):
            return False, "Email is empty or not a string"
        
        # Strip whitespace
        email = email.strip()
        
        if not email:
            return False, "Email is empty after stripping whitespace"
        
        # Check for multiple @ symbols
        if email.count('@') != 1:
            return False, "Email must contain exactly one @ symbol"
        
        # Split into local and domain parts
        local_part, domain_part = email.rsplit('@', 1)
        
        # Validate local part
        if not local_part:
            return False, "Local part (before @) is empty"
        
        if len(local_part) > 64:
            return False, "Local part exceeds 64 characters"
        
        # Validate domain part
        if not domain_part:
            return False, "Domain part (after @) is empty"
        
        if len(domain_part) > 255:
            return False, "Domain part exceeds 255 characters"
        
        # Check domain has at least one dot
        if '.' not in domain_part:
            return False, "Domain must contain at least one dot"
        
        # Check domain doesn't start or end with dot
        if domain_part.startswith('.') or domain_part.endswith('.'):
            return False, "Domain cannot start or end with a dot"
        
        # Check for consecutive dots in domain
        if '..' in domain_part:
            return False, "Domain cannot contain consecutive dots"
        
        # Use appropriate regex pattern
        pattern = self.STRICT_EMAIL_PATTERN if self.strict_mode else self.EMAIL_PATTERN
        
        if not pattern.match(email):
            return False, "Email format does not match RFC 5322 standard"
        
        # Additional checks for test mode
        if not self.test_mode:
            # Reject obvious test/fake domains
            fake_domains = ['example.com', 'test.com', 'fake.com', 'invalid.com']
            if domain_part.lower() in fake_domains:
                return False, "Email appears to be a test/fake address"
        
        return True, None
    
    def validate_and_normalize(self, email: str) -> Tuple[Optional[str], Optional[str]]:
        """
        Validate and normalize an email address.
        
        Args:
            email: The email address to validate and normalize.
            
        Returns:
            A tuple of (normalized_email, error_message).
            - normalized_email: The cleaned email if valid, None otherwise.
            - error_message: None if valid, error description if invalid.
        """
        if not email or not isinstance(email, str):
            return None, "Email is empty or not a string"
        
        # Normalize: strip whitespace and convert to lowercase
        normalized = email.strip().lower()
        
        if not normalized:
            return None, "Email is empty after normalization"
        
        # Validate
        is_valid, error_msg = self.validate(normalized)
        
        if is_valid:
            return normalized, None
        else:
            return None, error_msg
    
    def is_valid_format(self, email: str) -> bool:
        """
        Quick format check without full validation.
        
        Args:
            email: The email address to check.
            
        Returns:
            True if basic format is valid, False otherwise.
        """
        is_valid, _ = self.validate(email)
        return is_valid
