"""
Disposable Email Filter Module

This module provides a filter for detecting and removing disposable
email addresses from temporary email providers.
"""

from typing import Iterator, Set, List
from .base_filter import BaseFilter
from models.email_record import EmailRecord


class DisposableFilter(BaseFilter):
    """
    Filter for detecting disposable/temporary email addresses.
    
    This filter maintains a list of known disposable email provider
    domains and filters out any emails from those domains.
    
    Attributes:
        disposable_domains (Set[str]): Set of known disposable email domains.
    """
    
    # Common disposable email domains
    DEFAULT_DISPOSABLE_DOMAINS: Set[str] = {
        'tempmail.com',
        'throwaway.com',
        'guerrillamail.com',
        'mailinator.com',
        '10minutemail.com',
        'temp-mail.org',
        'fakeinbox.com',
        'trashmail.com',
        'yopmail.com',
        'getnada.com',
        'maildrop.cc',
        'sharklasers.com',
        'grr.la',
        'guerrillamail.info',
        'guerrillamail.biz',
        'guerrillamail.de',
        'spam4.me',
        'mintemail.com',
        'emailondeck.com',
        'mytemp.email',
        'mohmal.com',
        'disposablemail.com',
        'discard.email',
        'temp-mail.io',
    }
    
    def __init__(self, use_defaults: bool = True):
        """
        Initialize the disposable email filter.
        
        Args:
            use_defaults: If True, include the default list of disposable domains.
        """
        super().__init__(
            name="Disposable Email Filter",
            description="Removes emails from temporary/disposable email providers"
        )
        self.disposable_domains: Set[str] = set()
        
        if use_defaults:
            self.disposable_domains = self.DEFAULT_DISPOSABLE_DOMAINS.copy()
    
    def add_domain(self, domain: str) -> None:
        """
        Add a domain to the disposable domains list.
        
        Args:
            domain: Domain name to mark as disposable.
        """
        normalized = domain.strip().lower()
        if normalized:
            self.disposable_domains.add(normalized)
    
    def remove_domain(self, domain: str) -> None:
        """
        Remove a domain from the disposable domains list.
        
        Args:
            domain: Domain name to remove.
        """
        normalized = domain.strip().lower()
        self.disposable_domains.discard(normalized)
    
    def clear_domains(self) -> None:
        """Remove all domains from the disposable list."""
        self.disposable_domains.clear()
    
    def get_disposable_domains(self) -> Set[str]:
        """
        Get the current set of disposable domains.
        
        Returns:
            Copy of the disposable domains set.
        """
        return self.disposable_domains.copy()
    
    def load_from_file(self, filepath: str) -> int:
        """
        Load additional disposable domains from a file.
        
        Args:
            filepath: Path to file containing one domain per line.
            
        Returns:
            Number of domains loaded.
        """
        count = 0
        try:
            with open(filepath, 'r') as f:
                for line in f:
                    domain = line.strip().lower()
                    if domain and not domain.startswith('#'):
                        self.disposable_domains.add(domain)
                        count += 1
        except FileNotFoundError:
            pass
        return count
    
    def apply(self, emails: Iterator[EmailRecord]) -> Iterator[EmailRecord]:
        """
        Apply the disposable filter to an iterator of email records.
        
        Args:
            emails: An iterator of EmailRecord objects.
            
        Yields:
            EmailRecord: Emails that are not from disposable providers.
        """
        if not self.enabled:
            yield from emails
            return
        
        if not self.disposable_domains:
            yield from emails
            return
        
        for record in emails:
            # Extract domain from email
            if '@' in record.email:
                domain = record.email.split('@')[-1].lower()
                
                if domain in self.disposable_domains:
                    self.removed_count += 1
                else:
                    yield record
            else:
                # Invalid email format, pass through (validator handles this)
                yield record
    
    def get_info(self) -> dict:
        """
        Get filter information including domain count.
        
        Returns:
            Dictionary containing filter metadata.
        """
        info = super().get_info()
        info['disposable_domain_count'] = len(self.disposable_domains)
        return info
