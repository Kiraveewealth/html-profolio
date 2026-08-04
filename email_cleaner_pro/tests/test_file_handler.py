"""
Unit Tests for File Handler

This module contains unit tests for the utils.file_handler module.
"""

import unittest
import os
import tempfile
from utils.file_handler import FileHandler


class TestFileHandler(unittest.TestCase):
    """Test cases for FileHandler class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.handler = FileHandler()
        self.temp_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        """Clean up temporary files."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_load_txt_file(self):
        """Test loading emails from a text file."""
        filepath = os.path.join(self.temp_dir, "test.txt")
        with open(filepath, 'w') as f:
            f.write("test1@example.com\n")
            f.write("test2@example.com\n")
            f.write("test3@example.com\n")
        
        emails = self.handler.load_emails(filepath)
        self.assertEqual(len(emails), 3)
        self.assertIn("test1@example.com", emails)
    
    def test_save_txt_file(self):
        """Test saving emails to a text file."""
        filepath = os.path.join(self.temp_dir, "output.txt")
        emails = ["test1@example.com", "test2@example.com"]
        
        result = self.handler.save_emails(filepath, emails)
        self.assertTrue(result)
        self.assertTrue(os.path.exists(filepath))
    
    def test_empty_lines_skipped(self):
        """Test that empty lines are skipped when loading."""
        filepath = os.path.join(self.temp_dir, "test.txt")
        with open(filepath, 'w') as f:
            f.write("test@example.com\n")
            f.write("\n")
            f.write("   \n")
            f.write("another@example.com\n")
        
        emails = self.handler.load_emails(filepath)
        self.assertEqual(len(emails), 2)
    
    def test_validate_existing_file(self):
        """Test validation of existing file."""
        filepath = os.path.join(self.temp_dir, "test.txt")
        with open(filepath, 'w') as f:
            f.write("test\n")
        
        is_valid, error = self.handler.validate_file(filepath)
        self.assertTrue(is_valid)
    
    def test_validate_nonexistent_file(self):
        """Test validation of non-existent file."""
        is_valid, error = self.handler.validate_file("/nonexistent/path.txt")
        self.assertFalse(is_valid)


if __name__ == '__main__':
    unittest.main()
