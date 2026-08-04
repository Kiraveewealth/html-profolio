"""
Prefix Filter Module

This module provides a filter for removing emails with specific prefixes
in the local part (before @), such as support, noreply, admin, etc.
"""

from typing import Iterator, Set, List
from .base_filter import BaseFilter
from models.email_record import EmailRecord


class PrefixFilter(BaseFilter):
    """
    Filter for removing emails with specific prefixes in the local part.
    
    This filter identifies and removes emails where the local part
    (the portion before @) starts with common generic prefixes like:
    - Support/Service prefixes: support, service, customerservice, etc.
    - HR prefixes: hr, humanresources, recruiting, etc.
    - No-reply prefixes: noreply, no-reply, donotreply, robot, etc.
    - Business prefixes kept: sales, export, purchase, info, etc.
    
    Attributes:
        prefixes (Set[str]): Set of prefixes to filter out.
        keep_prefixes (Set[str]): Set of prefixes to explicitly keep.
    """
    
    # Prefixes to remove (generic/non-personal emails)
    REMOVE_PREFIXES = {
        # Support/Service
        'support', 'service', 'customerservice', 'customer.service',
        'custserv', 'help', 'helpdesk', 'care', 'customercare',
        'contactcenter',
        
        # HR/Recruitment
        'hr', 'humanresources', 'recruiting', 'recruitment',
        'jobs', 'job', 'career', 'careers', 'hiring',
        'talent', 'talentacquisition',
        
        # Legal/Compliance
        'privacy', 'dpo', 'datenschutz', 'security',
        'legal', 'compliance',
        
        # Marketing/PR
        'marketing', 'press', 'media', 'pr', 'communications',
        
        # Finance/Investor
        'investor', 'ir', 'training', 'academy',
        'billing', 'finance', 'accounting', 'accounts',
        
        # Returns/Warranty
        'returns', 'return', 'refund', 'warranty',
        'parts', 'spares',
        
        # Technical/Admin
        'postmaster', 'abuse', 'webmaster',
        
        # No-reply/automated
        'noreply', 'no-reply', 'donotreply', 'robot',
        'system', 'mailer', 'notifications', 'alerts',
        'feedback', 'complaint', 'unsubscribe',
    }
    
    # Prefixes to explicitly KEEP (business-critical)
    KEEP_PREFIXES = {
        'sales', 'export', 'purchase', 'purchasing', 'procurement',
        'order', 'orders', 'quote', 'quotes', 'rfq',
        'inquiry', 'enquiry', 'contact', 'info', 'office',
        'admin', 'hello', 'business', 'commercial', 'partner',
        'vendor', 'distribution', 'international', 'global'
    }
    
    def __init__(self, prefixes: List[str] = None, use_defaults: bool = True):
        """
        Initialize the prefix filter.
        
        Args:
            prefixes: Optional list of additional prefixes to remove.
            use_defaults: If True, include the default list of prefixes.
        """
        super().__init__(
            name="Prefix Filter",
            description="Removes emails with generic prefixes (support, noreply, etc.)"
        )
        self.prefixes: Set[str] = set()
        self.keep_prefixes: Set[str] = self.KEEP_PREFIXES.copy()
        
        if use_defaults:
            self.prefixes = self.REMOVE_PREFIXES.copy()
        
        if prefixes:
            for prefix in prefixes:
                self.add_prefix(prefix)
    
    def add_prefix(self, prefix: str) -> None:
        """
        Add a prefix to the removal list.
        
        Args:
            prefix: Prefix to add (case-insensitive).
        """
        normalized = prefix.strip().lower()
        if normalized:
            self.prefixes.add(normalized)
    
    def remove_prefix(self, prefix: str) -> None:
        """
        Remove a prefix from the removal list.
        
        Args:
            prefix: Prefix to remove.
        """
        normalized = prefix.strip().lower()
        self.prefixes.discard(normalized)
    
    def add_keep_prefix(self, prefix: str) -> None:
        """
        Add a prefix to the keep list (won't be filtered even if in remove list).
        
        Args:
            prefix: Prefix to keep.
        """
        normalized = prefix.strip().lower()
        if normalized:
            self.keep_prefixes.add(normalized)
    
    def clear_prefixes(self) -> None:
        """Remove all prefixes from the removal list."""
        self.prefixes.clear()
    
    def get_prefixes(self) -> Set[str]:
        """
        Get the current set of removal prefixes.
        
        Returns:
            Copy of the prefixes set.
        """
        return self.prefixes.copy()
    
    def _get_local_part(self, email: str) -> str:
        """
        Extract the local part (before @) from an email.
        
        Args:
            email: The email address.
            
        Returns:
            The local part or the full email if no @ found.
        """
        if '@' in email:
            return email.split('@')[0].lower()
        return email.lower()
    
    def _matches_prefix(self, local_part: str, prefix: str) -> bool:
        """
        Check if a local part matches a prefix.
        
        Matches if:
        - Local part equals the prefix exactly
        - Local part starts with prefix followed by a dot, hyphen, or underscore
        
        Args:
            local_part: The local part of the email.
            prefix: The prefix to check.
            
        Returns:
            True if there's a match.
        """
        if local_part == prefix:
            return True
        # Check for prefix followed by separator
        for sep in ['.', '-', '_']:
            if local_part.startswith(prefix + sep):
                return True
        return False
    
    def apply(self, emails: Iterator[EmailRecord]) -> Iterator[EmailRecord]:
        """
        Apply the prefix filter to an iterator of email records.
        
        Args:
            emails: An iterator of EmailRecord objects.
            
        Yields:
            EmailRecord: Emails that pass the prefix filter.
        """
        if not self.enabled:
            yield from emails
            return
        
        if not self.prefixes:
            yield from emails
            return
        
        for record in emails:
            local_part = self._get_local_part(record.email)
            
            # Check if this prefix should be kept (override)
            should_keep = False
            for keep_prefix in self.keep_prefixes:
                if self._matches_prefix(local_part, keep_prefix):
                    should_keep = True
                    break
            
            if should_keep:
                yield record
                continue
            
            # Check if this prefix should be removed
            should_remove = False
            for prefix in self.prefixes:
                if self._matches_prefix(local_part, prefix):
                    should_remove = True
                    break
            
            if should_remove:
                self.removed_count += 1
            else:
                yield record
    
    def get_info(self) -> dict:
        """
        Get filter information including prefix counts.
        
        Returns:
            Dictionary containing filter metadata.
        """
        info = super().get_info()
        info['prefix_count'] = len(self.prefixes)
        info['keep_prefix_count'] = len(self.keep_prefixes)
        info['remove_prefixes'] = sorted(list(self.prefixes))
        info['keep_prefixes'] = sorted(list(self.keep_prefixes))
        return info
