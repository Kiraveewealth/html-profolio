"""
Domain Filter Module

This module provides a filter for excluding emails from specific domains.
Includes predefined lists for Gmail, Yahoo China, government, education, 
placeholder domains, and optional .org filtering.
"""

from typing import Iterator, Set, List, Optional
from .base_filter import BaseFilter
from models.email_record import EmailRecord


class DomainFilter(BaseFilter):
    """
    Filter for excluding emails from specified domains.
    
    This filter allows users to define a list of domains to exclude.
    Any email from an excluded domain will be filtered out.
    
    Predefined domain lists:
    - Gmail domains (gmail.com, googlemail.com)
    - Yahoo China (yahoo.com.cn)
    - Government domains (.gov, .gov.uk, .gov.au)
    - Education domains (.edu, .ac.uk)
    - Placeholder domains (example.com, test.com, etc.)
    - Optional .org domains
    
    Attributes:
        excluded_domains (Set[str]): Set of domains to exclude.
        remove_gmail (bool): Whether to remove Gmail addresses.
        remove_yahoo_china (bool): Whether to remove Yahoo China addresses.
        remove_gov (bool): Whether to remove government domains.
        remove_edu (bool): Whether to remove education domains.
        remove_org (bool): Whether to remove .org domains (default OFF).
        remove_placeholders (bool): Whether to remove placeholder domains.
    """
    
    # Predefined domain sets
    GMAIL_DOMAINS = {'gmail.com', 'googlemail.com'}
    YAHOO_CHINA_DOMAINS = {'yahoo.com.cn'}
    GOV_DOMAINS = {'.gov', '.gov.uk', '.gov.au'}
    EDU_DOMAINS = {'.edu', '.ac.uk'}
    ORG_DOMAINS = {'.org'}
    PLACEHOLDER_DOMAINS = {
        'example.com', 'test.com', 'localhost', 'invalid',
        'dummy.com', 'fake.com', 'domain.com', 'email.com'
    }
    
    def __init__(self, domains: List[str] = None):
        """
        Initialize the domain filter.
        
        Args:
            domains: Optional list of custom domains to exclude initially.
        """
        super().__init__(
            name="Domain Filter",
            description="Excludes emails from specified domains"
        )
        self.excluded_domains: Set[str] = set()
        
        # Filter options with defaults
        self.remove_gmail = True
        self.remove_yahoo_china = True
        self.remove_gov = True
        self.remove_edu = True
        self.remove_org = False  # Default OFF as specified
        self.remove_placeholders = True
        
        if domains:
            for domain in domains:
                self.add_domain(domain)
    
    def add_domain(self, domain: str) -> None:
        """
        Add a domain to the exclusion list.
        
        Args:
            domain: Domain name to exclude (e.g., 'spam.com').
        """
        normalized = domain.strip().lower()
        if normalized:
            self.excluded_domains.add(normalized)
    
    def remove_domain(self, domain: str) -> None:
        """
        Remove a domain from the exclusion list.
        
        Args:
            domain: Domain name to remove.
        """
        normalized = domain.strip().lower()
        self.excluded_domains.discard(normalized)
    
    def clear_domains(self) -> None:
        """Remove all custom domains from the exclusion list."""
        self.excluded_domains.clear()
    
    def get_domains(self) -> Set[str]:
        """
        Get the current set of excluded domains.
        
        Returns:
            Copy of the excluded domains set.
        """
        return self.excluded_domains.copy()
    
    def _get_all_excluded_domains(self) -> Set[str]:
        """
        Build the complete set of excluded domains based on current settings.
        
        Returns:
            Set of all domains that should be excluded.
        """
        all_domains = set(self.excluded_domains)
        
        if self.remove_gmail:
            all_domains.update(self.GMAIL_DOMAINS)
        
        if self.remove_yahoo_china:
            all_domains.update(self.YAHOO_CHINA_DOMAINS)
        
        if self.remove_placeholders:
            all_domains.update(self.PLACEHOLDER_DOMAINS)
        
        # Note: .gov, .edu, .org are handled by suffix matching in _is_domain_excluded
        return all_domains
    
    def _is_domain_excluded(self, domain: str) -> bool:
        """
        Check if a domain should be excluded based on exact match or suffix.
        
        Args:
            domain: The domain to check (already lowercased).
            
        Returns:
            True if the domain should be excluded.
        """
        all_exact = self._get_all_excluded_domains()
        
        # Check exact match
        if domain in all_exact:
            return True
        
        # Check suffix matches for gov, edu, org
        if self.remove_gov:
            for suffix in self.GOV_DOMAINS:
                if domain.endswith(suffix):
                    return True
                # Also check if domain is exactly the suffix without the dot
                if suffix.startswith('.') and domain == suffix[1:]:
                    return True
        
        if self.remove_edu:
            for suffix in self.EDU_DOMAINS:
                if domain.endswith(suffix):
                    return True
                if suffix.startswith('.') and domain == suffix[1:]:
                    return True
        
        if self.remove_org:
            for suffix in self.ORG_DOMAINS:
                if domain.endswith(suffix):
                    return True
                if suffix.startswith('.') and domain == suffix[1:]:
                    return True
        
        return False
    
    def apply(self, emails: Iterator[EmailRecord]) -> Iterator[EmailRecord]:
        """
        Apply the domain filter to an iterator of email records.
        
        Args:
            emails: An iterator of EmailRecord objects.
            
        Yields:
            EmailRecord: Emails that pass the domain filter.
        """
        if not self.enabled:
            yield from emails
            return
        
        for record in emails:
            # Extract domain from email
            if '@' in record.email:
                domain = record.email.split('@')[-1].lower()
                
                if self._is_domain_excluded(domain):
                    self.removed_count += 1
                else:
                    yield record
            else:
                # Invalid email format, pass through (validator handles this)
                yield record
    
    def get_info(self) -> dict:
        """
        Get filter information including excluded domains and settings.
        
        Returns:
            Dictionary containing filter metadata, domains, and settings.
        """
        info = super().get_info()
        info['excluded_domains'] = list(self.excluded_domains)
        info['custom_domain_count'] = len(self.excluded_domains)
        info['remove_gmail'] = self.remove_gmail
        info['remove_yahoo_china'] = self.remove_yahoo_china
        info['remove_gov'] = self.remove_gov
        info['remove_edu'] = self.remove_edu
        info['remove_org'] = self.remove_org
        info['remove_placeholders'] = self.remove_placeholders
        return info
