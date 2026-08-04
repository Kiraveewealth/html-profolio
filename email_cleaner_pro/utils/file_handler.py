"""
File Handler Module

This module provides file I/O operations for loading and saving
email lists in various formats with automatic encoding detection.
"""

import os
import csv
import chardet
from typing import List, Optional, Generator, Tuple
from pathlib import Path


class FileHandler:
    """
    Handles file operations for email lists.
    
    This class provides methods to load emails from files and
    save processed results. Supports TXT and CSV formats with
    automatic encoding detection for large files.
    
    Attributes:
        supported_extensions (List[str]): List of supported file extensions.
    """
    
    # Common encodings to try, in order of preference
    COMMON_ENCODINGS = ['utf-8', 'utf-8-sig', 'latin-1', 'cp1252', 'iso-8859-1', 'ascii']
    
    def __init__(self):
        """Initialize the file handler."""
        self.supported_extensions = ['.txt', '.csv']
        self.last_error: Optional[str] = None
        self.current_file_path: Optional[str] = None
    
    def detect_encoding(self, filepath: str, sample_size: int = 1024 * 1024) -> str:
        """
        Detect the encoding of a file using chardet library.
        
        Args:
            filepath: Path to the file.
            sample_size: Number of bytes to read for detection (default 1MB).
            
        Returns:
            Detected encoding name, or 'utf-8' as fallback.
        """
        try:
            with open(filepath, 'rb') as f:
                sample = f.read(sample_size)
            
            result = chardet.detect(sample)
            if result['encoding'] and result['confidence'] > 0.7:
                return result['encoding']
            
            # Fallback: try common encodings
            for encoding in self.COMMON_ENCODINGS:
                try:
                    with open(filepath, 'r', encoding=encoding) as f:
                        f.read(1024)
                    return encoding
                except (UnicodeDecodeError, LookupError):
                    continue
            
            return 'utf-8'  # Ultimate fallback
        except Exception as e:
            self.last_error = f"Encoding detection failed: {str(e)}"
            return 'utf-8'
    
    def load_emails(self, filepath: str) -> List[str]:
        """
        Load email addresses from a file.
        
        Args:
            filepath: Path to the file containing emails.
            
        Returns:
            List of email strings.
            
        Raises:
            FileNotFoundError: If the file does not exist.
            ValueError: If the file format is not supported.
        """
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"File not found: {filepath}")
        
        self.current_file_path = filepath
        ext = Path(filepath).suffix.lower()
        
        if ext == '.txt':
            return self._load_txt(filepath)
        elif ext == '.csv':
            return self._load_csv(filepath)
        else:
            # Try to load as text file
            return self._load_txt(filepath)
    
    def load_emails_generator(self, filepath: str) -> Generator[str, None, None]:
        """
        Load emails from a file using a generator for memory efficiency.
        
        This method is ideal for processing very large files (>500K emails)
        as it yields emails one at a time instead of loading all into memory.
        
        Args:
            filepath: Path to the file containing emails.
            
        Yields:
            Email strings one at a time.
            
        Raises:
            FileNotFoundError: If the file does not exist.
        """
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"File not found: {filepath}")
        
        self.current_file_path = filepath
        ext = Path(filepath).suffix.lower()
        
        if ext == '.csv':
            yield from self._load_csv_generator(filepath)
        else:
            yield from self._load_txt_generator(filepath)
    
    def _load_txt(self, filepath: str) -> List[str]:
        """
        Load emails from a text file (one per line).
        
        Args:
            filepath: Path to the text file.
            
        Returns:
            List of email strings.
        """
        emails = []
        encoding = self.detect_encoding(filepath)
        
        try:
            with open(filepath, 'r', encoding=encoding) as f:
                for line in f:
                    email = line.strip()
                    if email:
                        emails.append(email)
        except UnicodeDecodeError:
            # Try with latin-1 encoding as fallback
            with open(filepath, 'r', encoding='latin-1') as f:
                for line in f:
                    email = line.strip()
                    if email:
                        emails.append(email)
        
        return emails
    
    def _load_txt_generator(self, filepath: str) -> Generator[str, None, None]:
        """
        Load emails from a text file using a generator.
        
        Args:
            filepath: Path to the text file.
            
        Yields:
            Email strings one at a time.
        """
        encoding = self.detect_encoding(filepath)
        
        try:
            with open(filepath, 'r', encoding=encoding) as f:
                for line in f:
                    email = line.strip()
                    if email:
                        yield email
        except UnicodeDecodeError:
            with open(filepath, 'r', encoding='latin-1') as f:
                for line in f:
                    email = line.strip()
                    if email:
                        yield email
    
    def _load_csv(self, filepath: str) -> List[str]:
        """
        Load emails from a CSV file.
        
        Args:
            filepath: Path to the CSV file.
            
        Returns:
            List of email strings.
        """
        emails = []
        encoding = self.detect_encoding(filepath)
        
        try:
            with open(filepath, 'r', encoding=encoding) as f:
                reader = csv.reader(f)
                for row in reader:
                    if row:
                        # Take first column as email
                        email = row[0].strip()
                        if email:
                            emails.append(email)
        except Exception as e:
            self.last_error = str(e)
            # Fallback to text loading
            return self._load_txt(filepath)
        
        return emails
    
    def _load_csv_generator(self, filepath: str) -> Generator[str, None, None]:
        """
        Load emails from a CSV file using a generator.
        
        Args:
            filepath: Path to the CSV file.
            
        Yields:
            Email strings one at a time.
        """
        encoding = self.detect_encoding(filepath)
        
        try:
            with open(filepath, 'r', encoding=encoding) as f:
                reader = csv.reader(f)
                for row in reader:
                    if row:
                        email = row[0].strip()
                        if email:
                            yield email
        except Exception as e:
            self.last_error = str(e)
            # Fallback: yield from text generator
            yield from self._load_txt_generator(filepath)
    
    def count_lines(self, filepath: str) -> int:
        """
        Count the number of non-empty lines in a file efficiently.
        
        Args:
            filepath: Path to the file.
            
        Returns:
            Number of non-empty lines.
        """
        count = 0
        encoding = self.detect_encoding(filepath)
        
        try:
            with open(filepath, 'r', encoding=encoding) as f:
                for line in f:
                    if line.strip():
                        count += 1
        except UnicodeDecodeError:
            with open(filepath, 'r', encoding='latin-1') as f:
                for line in f:
                    if line.strip():
                        count += 1
        
        return count
    
    def save_emails(self, filepath: str, emails: List[str], 
                    format: str = 'txt') -> bool:
        """
        Save email addresses to a file.
        
        Args:
            filepath: Path to the output file.
            emails: List of email strings to save.
            format: Output format ('txt' or 'csv').
            
        Returns:
            True if successful, False otherwise.
        """
        try:
            ext = Path(filepath).suffix.lower()
            
            if ext == '.csv' or format == 'csv':
                return self._save_csv(filepath, emails)
            else:
                return self._save_txt(filepath, emails)
                
        except Exception as e:
            self.last_error = str(e)
            return False
    
    def _save_txt(self, filepath: str, emails: List[str]) -> bool:
        """
        Save emails to a text file.
        
        Args:
            filepath: Path to the output file.
            emails: List of email strings.
            
        Returns:
            True if successful.
        """
        with open(filepath, 'w', encoding='utf-8') as f:
            for email in emails:
                f.write(email + '\n')
        return True
    
    def _save_csv(self, filepath: str, emails: List[str]) -> bool:
        """
        Save emails to a CSV file.
        
        Args:
            filepath: Path to the output file.
            emails: List of email strings.
            
        Returns:
            True if successful.
        """
        with open(filepath, 'w', encoding='utf-8', newline='') as f:
            writer = csv.writer(f)
            for email in emails:
                writer.writerow([email])
        return True
    
    def create_backup(self, filepath: str) -> Optional[str]:
        """
        Create a backup copy of a file.
        
        Args:
            filepath: Path to the file to backup.
            
        Returns:
            Path to the backup file, or None if failed.
        """
        if not os.path.exists(filepath):
            return None
        
        path = Path(filepath)
        backup_path = path.parent / f"{path.stem}_backup{path.suffix}"
        
        # If backup exists, add timestamp
        counter = 1
        while backup_path.exists():
            backup_path = path.parent / f"{path.stem}_backup_{counter}{path.suffix}"
            counter += 1
        
        try:
            with open(filepath, 'rb') as src:
                with open(backup_path, 'wb') as dst:
                    dst.write(src.read())
            return str(backup_path)
        except Exception as e:
            self.last_error = str(e)
            return None
    
    def get_file_stats(self, filepath: str) -> dict:
        """
        Get statistics about a file.
        
        Args:
            filepath: Path to the file.
            
        Returns:
            Dictionary with file statistics.
        """
        if not os.path.exists(filepath):
            return {'error': 'File not found'}
        
        stats = {
            'path': filepath,
            'size_bytes': os.path.getsize(filepath),
            'modified': os.path.getmtime(filepath),
            'extension': Path(filepath).suffix.lower(),
        }
        
        # Count lines/emails
        try:
            stats['line_count'] = self.count_lines(filepath)
        except Exception:
            stats['line_count'] = -1
        
        return stats
    
    def validate_file(self, filepath: str) -> Tuple[bool, str]:
        """
        Validate that a file exists and is readable.
        
        Args:
            filepath: Path to validate.
            
        Returns:
            Tuple of (is_valid, error_message).
        """
        if not os.path.exists(filepath):
            return False, "File does not exist"
        
        if not os.path.isfile(filepath):
            return False, "Path is not a file"
        
        try:
            with open(filepath, 'r') as f:
                f.read(1)
            return True, ""
        except PermissionError:
            return False, "Permission denied"
        except Exception as e:
            return False, str(e)
