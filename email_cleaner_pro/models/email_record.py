"""
Email Record Model Module

This module defines the EmailRecord data class used to represent
individual email addresses throughout the application.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class EmailRecord:
    """
    Represents a single email address with metadata.
    
    This dataclass stores an email address along with validation
    status and optional metadata such as source file and processing date.
    
    Attributes:
        email (str): The email address string.
        is_valid (bool): Whether the email passed validation.
        domain (str): Extracted domain from the email.
        local_part (str): The part before @ symbol.
        added_date (datetime): When this record was created.
        source_file (Optional[str]): Original file path if loaded from file.
        notes (Optional[str]): Additional notes or error messages.
    """
    
    email: str
    is_valid: bool = True
    domain: str = field(init=False)
    local_part: str = field(init=False)
    added_date: datetime = field(default_factory=datetime.now)
    source_file: Optional[str] = None
    notes: Optional[str] = None
    
    def __post_init__(self) -> None:
        """
        Initialize derived fields after main initialization.
        
        Extracts the domain and local part from the email address.
        """
        if '@' in self.email:
            parts = self.email.rsplit('@', 1)
            self.local_part = parts[0]
            self.domain = parts[1]
        else:
            self.local_part = self.email
            self.domain = ''
    
    def __str__(self) -> str:
        """
        Return string representation of the email record.
        
        Returns:
            The email address as a string.
        """
        return self.email
    
    def __hash__(self) -> int:
        """
        Return hash based on email address.
        
        Returns:
            Hash of the lowercase email address.
        """
        return hash(self.email.lower())
    
    def __eq__(self, other: object) -> bool:
        """
        Check equality based on email address.
        
        Args:
            other: Another object to compare.
            
        Returns:
            True if both are EmailRecord with same email, False otherwise.
        """
        if not isinstance(other, EmailRecord):
            return False
        return self.email.lower() == other.email.lower()
    
    def mark_invalid(self, reason: str) -> None:
        """
        Mark this email as invalid with a reason.
        
        Args:
            reason: Description of why the email is invalid.
        """
        self.is_valid = False
        self.notes = reason
    
    def to_dict(self) -> dict:
        """
        Convert the record to a dictionary.
        
        Returns:
            Dictionary representation of all fields.
        """
        return {
            'email': self.email,
            'is_valid': self.is_valid,
            'domain': self.domain,
            'local_part': self.local_part,
            'added_date': self.added_date.isoformat(),
            'source_file': self.source_file,
            'notes': self.notes
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'EmailRecord':
        """
        Create an EmailRecord from a dictionary.
        
        Args:
            data: Dictionary containing email record data.
            
        Returns:
            New EmailRecord instance.
        """
        record = cls(
            email=data.get('email', ''),
            is_valid=data.get('is_valid', True)
        )
        record.source_file = data.get('source_file')
        record.notes = data.get('notes')
        if 'added_date' in data:
            try:
                record.added_date = datetime.fromisoformat(data['added_date'])
            except ValueError:
                pass
        return record
