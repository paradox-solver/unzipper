import os
import zipfile
from pathlib import Path

def extract_zip(zip_path, output_dir, password):
    """
    Extract ZIP files, supporting standard encryption and AES-256 encryption
    
    Args:
        zip_path: Path to the ZIP file
        output_dir: Directory to extract to
        password: Password for extraction (None if no password)
    
    Returns:
        bool: True if extraction successful, False otherwise
    """
    
    # Check if the ZIP file uses AES encryption
    with zipfile.ZipFile(zip_path, 'r') as zf:
        has_aes = any(info.compress_type == 99 for info in zf.infolist())
    
    if has_aes:
        # AES-256 encrypted ZIP, use pyzipper
        try:
            import pyzipper
            with pyzipper.AESZipFile(zip_path, 'r') as zf:
                zf.extractall(output_dir, pwd=password.encode('utf-8') if password else None)
            return True
        except ImportError:
            print("❌ pyzipper library required for AES-encrypted ZIP files")
            print("   Please install: pip install pyzipper")
            return False
    else:
        # Standard encryption or no encryption, use built-in zipfile
        with zipfile.ZipFile(zip_path, 'r') as zf:
            zf.extractall(output_dir, pwd=password.encode('utf-8') if password else None)
        return True

def extract_7z(seven_path, output_dir, password):
    """
    Extract 7Z files
    
    Args:
        seven_path: Path to the 7Z file
        output_dir: Directory to extract to
        password: Password for extraction (None if no password)
    
    Returns:
        bool: True if extraction successful, False otherwise
    """
    try:
        import py7zr
        with py7zr.SevenZipFile(seven_path, mode='r', password=password) as szf:
            szf.extractall(output_dir)
        return True
    except ImportError:
        print("❌ py7zr library required for 7Z files")
        print("   Please install: pip install py7zr")
        return False

def extract_with_password(archive_path, output_dir, password):
    """
    Extract password-protected archive files
    
    Args:
        archive_path: Path to the archive file
        output_dir: Directory to extract to
        password: Password for extraction (None if no password)
    
    Returns:
        bool: True if extraction successful, False otherwise
    """
    archive_path = Path(archive_path)
    output_dir = Path(output_dir)
    
    # Create output directory if it doesn't exist
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Select extraction method based on file extension
    ext = archive_path.suffix.lower()
    
    try:
        if ext == '.zip':
            success = extract_zip(archive_path, output_dir, password)
        elif ext == '.7z':
            success = extract_7z(archive_path, output_dir, password)
        else:
            print(f"❌ Unsupported archive format: {ext}")
            print(f"   Supported formats: .zip, .7z")
            return False
        
        if success:
            print(f"✅ Successfully extracted: {archive_path}")
            print(f"📁 Extracted to: {output_dir}")
        return success
        
    except Exception as e:
        print(f"❌ Extraction failed: {e}")
        return False

def main():
    """Main function to handle user input and orchestrate extraction"""
    print("\n" + "="*50)
    print("Archive Extraction Tool")
    print("="*50)
    
    # Get archive file path
    archive_file = input("Enter archive file path: ").strip()
    if not os.path.exists(archive_file):
        print(f"❌ File not found: {archive_file}")
        return
    
    # Get password (optional)
    password = input("Enter password (press Enter for no password): ").strip()
    if not password:
        password = None
    
    # Get output directory
    output_folder = input("Enter extraction directory (press Enter for current directory): ").strip()
    if not output_folder:
        output_folder = "."
    
    # Perform extraction
    print("\nExtracting...")
    success = extract_with_password(archive_file, output_folder, password)
    
    if success:
        print("\n✨ Done!")
    else:
        print("\n❌ Extraction failed")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️ Interrupted by user")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")