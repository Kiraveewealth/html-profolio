# Email Cleaner Pro

A professional Windows desktop application for cleaning large email lists efficiently.

## Features

- Process hundreds of thousands of email addresses quickly
- Remove duplicates
- Validate email format
- Filter by domain, disposable emails, and custom rules
- Export cleaned lists in multiple formats (CSV, TXT)
- Progress tracking for large operations
- Modern Tkinter-based GUI

## Requirements

- Python 3.13
- Windows 10/11 (recommended for optimal performance)

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd email_cleaner_pro
```

2. Create a virtual environment:
```bash
python -m venv venv
venv\Scripts\activate  # On Windows
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

Run the application:
```bash
python main.py
```

## Building Executable

To create a standalone Windows executable:
```bash
pyinstaller --onefile --windowed --name "Email Cleaner Pro" --icon=assets/icons/app.ico main.py
```

## Project Structure

```
email_cleaner_pro/
├── main.py              # Application entry point
├── requirements.txt     # Python dependencies
├── README.md           # This file
├── LICENSE             # MIT License
├── assets/             # Application assets
│   └── icons/          # Icon files
├── core/               # Core business logic
│   ├── __init__.py
│   ├── engine.py       # Main processing engine
│   └── validator.py    # Email validation logic
├── gui/                # Graphical user interface
│   ├── __init__.py
│   ├── main_window.py  # Main application window
│   ├── widgets.py      # Custom widgets
│   └── dialogs.py      # Dialog windows
├── models/             # Data models
│   ├── __init__.py
│   └── email_record.py # Email data model
├── filters/            # Email filtering rules
│   ├── __init__.py
│   ├── base_filter.py  # Base filter class
│   ├── duplicate_filter.py
│   ├── domain_filter.py
│   └── disposable_filter.py
└── utils/              # Utility functions
    ├── __init__.py
    ├── file_handler.py # File I/O operations
    └── config.py       # Configuration management
```

## License

MIT License - See LICENSE file for details.

## Author

Email Cleaner Pro Development Team
