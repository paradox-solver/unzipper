# Unzipper

## Key Features

1. **ZIP File Support**:
   - Standard encryption: uses built-in `zipfile` module
   - AES-256 encryption: automatically detects and uses `pyzipper` library
   - No fallback to 7z format

2. **7Z File Support**:
   - Uses `py7zr` library exclusively
   - No fallback to ZIP format

3. **Clean Architecture**:
   - Separate functions for each archive type
   - Clear error messages
   - Proper exception handling

## Installation Requirements

```bash
# No additional libraries needed for standard ZIP files

# For AES-encrypted ZIP files:
pip install pyzipper

# For 7Z files:
pip install py7zr
```

## Usage Example

```
==================================================
Archive Extraction Tool
==================================================
Enter archive file path: C:\Downloads\protected.zip
Enter password (press Enter for no password): mypassword123
Enter extraction directory (press Enter for current directory): C:\Extracted

Extracting...
✅ Successfully extracted: C:\Downloads\protected.zip
📁 Extracted to: C:\Extracted

✨ Done!
```

The script maintains all core functionality while providing clear English output and comments for easy understanding and maintenance.