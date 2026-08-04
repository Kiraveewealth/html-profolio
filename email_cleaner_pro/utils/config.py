"""
Configuration Module

This module provides configuration management for the application,
including loading, saving, and accessing settings.
"""

import json
import os
from pathlib import Path
from typing import Any, Optional
from dataclasses import dataclass, field, asdict


@dataclass
class AppConfig:
    """
    Application configuration data class.
    
    Stores all configurable settings for the application.
    """
    # Validation settings
    check_deliverability: bool = False
    validate_format: bool = True
    
    # Processing settings
    use_multithreading: bool = True
    chunk_size: int = 10000
    
    # Filter defaults
    remove_duplicates: bool = True
    remove_disposable: bool = False
    convert_lowercase: bool = True
    
    # File handling
    auto_backup: bool = True
    default_save_format: str = 'txt'  # 'txt' or 'csv'
    output_folder: str = ''  # Empty means use same folder as source
    
    # UI settings
    dark_mode: bool = True
    window_width: int = 1400
    window_height: int = 900
    show_toolbar: bool = True
    show_status_bar: bool = True
    
    # Processing options
    auto_sort: bool = True
    automatic_duplicate_removal: bool = True
    
    # Recent files
    recent_files: list = field(default_factory=list)
    
    def to_dict(self) -> dict:
        """Convert config to dictionary."""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: dict) -> 'AppConfig':
        """Create config from dictionary."""
        # Filter out any keys not in the dataclass
        valid_keys = {f.name for f in cls.__dataclass_fields__.values()}
        filtered_data = {k: v for k, v in data.items() if k in valid_keys}
        return cls(**filtered_data)


class Config:
    """
    Configuration manager for Email Cleaner Pro.
    
    This class handles loading, saving, and accessing application
    settings. Settings are persisted to a JSON file.
    
    Attributes:
        config (AppConfig): Current configuration instance.
        config_path (Path): Path to the configuration file.
    """
    
    DEFAULT_CONFIG_FILE = "email_cleaner_pro_config.json"
    
    def __init__(self, config_file: Optional[str] = None):
        """
        Initialize the configuration manager.
        
        Args:
            config_file: Optional path to custom config file.
        """
        if config_file:
            self.config_path = Path(config_file)
        else:
            # Store in user's app data directory
            app_data = Path(os.getenv('APPDATA', Path.home() / '.config'))
            app_data = app_data / 'EmailCleanerPro'
            app_data.mkdir(parents=True, exist_ok=True)
            self.config_path = app_data / self.DEFAULT_CONFIG_FILE
        
        # Load existing config or create default
        self.config = self._load_config()
    
    def _load_config(self) -> AppConfig:
        """
        Load configuration from file.
        
        Returns:
            AppConfig instance with loaded or default values.
        """
        if self.config_path.exists():
            try:
                with open(self.config_path, 'r') as f:
                    data = json.load(f)
                return AppConfig.from_dict(data)
            except (json.JSONDecodeError, IOError) as e:
                print(f"Warning: Could not load config file: {e}")
        
        return AppConfig()
    
    def save(self) -> bool:
        """
        Save current configuration to file.
        
        Returns:
            True if successful, False otherwise.
        """
        try:
            self.config_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.config_path, 'w') as f:
                json.dump(self.config.to_dict(), f, indent=2)
            return True
        except IOError as e:
            print(f"Error saving config: {e}")
            return False
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get a configuration value.
        
        Args:
            key: Configuration key name.
            default: Default value if key doesn't exist.
            
        Returns:
            Configuration value or default.
        """
        value = getattr(self.config, key, default)
        # Return default if the attribute exists but is None and default was provided
        if value is None and default is not None:
            return default
        return value
    
    def set(self, key: str, value: Any) -> bool:
        """
        Set a configuration value.
        
        Args:
            key: Configuration key name.
            value: Value to set.
            
        Returns:
            True if successful, False if key doesn't exist.
        """
        if hasattr(self.config, key):
            setattr(self.config, key, value)
            return True
        return False
    
    def reset_to_defaults(self) -> None:
        """Reset all configuration values to defaults."""
        self.config = AppConfig()
    
    def add_recent_file(self, filepath: str) -> None:
        """
        Add a file to the recent files list.
        
        Args:
            filepath: Path to the file.
        """
        if filepath in self.config.recent_files:
            self.config.recent_files.remove(filepath)
        
        self.config.recent_files.insert(0, filepath)
        
        # Keep only last 10 files
        self.config.recent_files = self.config.recent_files[:10]
    
    def get_recent_files(self) -> list:
        """
        Get list of recently opened files.
        
        Returns:
            List of file paths.
        """
        return self.config.recent_files.copy()
    
    def clear_recent_files(self) -> None:
        """Clear the recent files list."""
        self.config.recent_files.clear()
    
    def __getitem__(self, key: str) -> Any:
        """Allow dictionary-style access to config values."""
        return getattr(self.config, key)
    
    def __setitem__(self, key: str, value: Any) -> None:
        """Allow dictionary-style setting of config values."""
        setattr(self.config, key, value)
