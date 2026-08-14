#!/usr/bin/env python3

import argparse
import hashlib
import subprocess
import shutil
from pathlib import Path


def sha256_file(path, chunk_size=1024 * 1024):
    """Calculate SHA-256 checksum of a file."""
    sha256 = hashlib.sha256()

    with path.open("rb") as f:
        while chunk := f.read(chunk_size):
            sha256.update(chunk)

    return sha256.hexdigest()


def create_tar_zst(source_dir, output_file, compression_level=6):
    """
    Create a .tar.zst archive from source_dir.

    Windows-compatible implementation:
        directory -> .tar -> zstd -> .tar.zst
    """

    tar_file = output_file.with_suffix(".tar")

    # Remove stale temporary tar file if it exists.
    if tar_file.exists():
        print(f"Removing stale temporary file: {tar_file}")
        tar_file.unlink()

    # Remove incomplete output file if it exists.
    if output_file.exists():
        print(f"Removing incomplete output file: {output_file}")
        output_file.unlink()

    print(f"Packing : {source_dir}")
    print(f"Tar    : {tar_file}")
    print(f"Output : {output_file}")

    # ------------------------------------------------------------
    # Step 1: Create .tar
    # ------------------------------------------------------------
    tar_command = [
        "tar",
        "-cf",
        str(tar_file),
        "-C",
        str(source_dir.parent),
        source_dir.name,
    ]

    subprocess.run(tar_command, check=True)

    if not tar_file.exists() or tar_file.stat().st_size == 0:
        raise RuntimeError(
            f"tar creation failed or produced an empty file: {tar_file}"
        )

    # ------------------------------------------------------------
    # Step 2: Compress .tar with zstd
    # ------------------------------------------------------------
    zstd_command = [
        "zstd",
        "-T0",
        f"-{compression_level}",
        "-f",
        str(tar_file),
        "-o",
        str(output_file),
    ]

    subprocess.run(zstd_command, check=True)

    # ------------------------------------------------------------
    # Step 3: Verify output
    # ------------------------------------------------------------
    if not output_file.exists():
        raise RuntimeError(
            f"zstd did not create output file: {output_file}"
        )

    if output_file.stat().st_size == 0:
        raise RuntimeError(
            f"zstd created an empty output file: {output_file}"
        )

    # ------------------------------------------------------------
    # Step 4: Remove temporary .tar
    # ------------------------------------------------------------
    tar_file.unlink()

    print(
        f"Created: {output_file} "
        f"({output_file.stat().st_size / (1024 ** 3):.2f} GB)"
    )


def main():

    parser = argparse.ArgumentParser(
        description=(
            "Pack direct subdirectories into .tar.zst archives "
            "and generate SHA256SUMS."
        )
    )

    parser.add_argument(
        "source",
        type=Path,
        help="Source folder whose direct subdirectories will be archived.",
    )

    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=None,
        help="Output directory. Default: <source>\\archive",
    )

    parser.add_argument(
        "--prefix",
        default="",
        help="Prefix added to archive filenames.",
    )

    parser.add_argument(
        "-l",
        "--level",
        type=int,
        default=6,
        choices=range(1, 20),
        metavar="LEVEL",
        help="Zstandard compression level (1-19). Default: 6.",
    )

    parser.add_argument(
        "--force",
        action="store_true",
        help="Re-create existing archives instead of skipping them.",
    )

    args = parser.parse_args()
    # ------------------------------------------------------------
    # Check required programs
    # ------------------------------------------------------------
    if shutil.which("tar") is None:
        raise SystemExit(
            "ERROR: 'tar' was not found in PATH."
        )

    if shutil.which("zstd") is None:
        raise SystemExit(
            "ERROR: 'zstd' was not found in PATH."
        )

    # ------------------------------------------------------------
    # Resolve paths
    # ------------------------------------------------------------
    source = args.source.resolve()

    if not source.is_dir():
        raise SystemExit(
            f"ERROR: Source directory does not exist: {source}"
        )

    output_dir = (
        args.output.resolve()
        if args.output
        else source / "archive"
    )

    output_dir.mkdir(parents=True, exist_ok=True)

    # ------------------------------------------------------------
    # Find direct subdirectories only
    # ------------------------------------------------------------
    subdirectories = sorted(
        p for p in source.iterdir()
        if p.is_dir() and p != output_dir
    )

    if not subdirectories:
        raise SystemExit(
            "ERROR: No direct subdirectories found."
        )

    print()
    print("=" * 70)
    print("Dataset archiving")
    print("=" * 70)
    print(f"Source directory : {source}")
    print(f"Output directory : {output_dir}")
    print(f"Subdirectories   : {len(subdirectories)}")
    print(f"Compression level: {args.level}")
    print(f"Prefix           : '{args.prefix}'")
    print("=" * 70)
    print()

    checksums = []

    # ------------------------------------------------------------
    # Process each subdirectory
    # ------------------------------------------------------------
    for index, subdir in enumerate(subdirectories, start=1):

        archive_path = (
            output_dir
            / f"{args.prefix}{subdir.name}.tar.zst"
        )

        print()
        print(
            f"[{index}/{len(subdirectories)}] "
            f"{subdir.name}"
        )

        # --------------------------------------------------------
        # Existing archive
        # --------------------------------------------------------
        if archive_path.exists():

            size = archive_path.stat().st_size

            if size == 0:
                print(
                    "WARNING: Existing archive is 0 bytes. "
                    "It will be recreated."
                )
            elif args.force:
                print(
                    "Existing archive found. "
                    "Recreating because --force was specified."
                )
            else:
                print(
                    f"Existing archive found "
                    f"({size / (1024 ** 2):.2f} MB). "
                    f"Skipping."
                )

                checksum = sha256_file(archive_path)

                checksums.append(
                    f"{checksum}  {archive_path.name}"
                )

                print(f"SHA256: {checksum}")
                continue

        # --------------------------------------------------------
        # Create archive
        # --------------------------------------------------------
        create_tar_zst(
            subdir,
            archive_path,
            compression_level=args.level,
        )

        # --------------------------------------------------------
        # Calculate SHA256
        # --------------------------------------------------------
        print("Calculating SHA256...")

        checksum = sha256_file(archive_path)

        checksums.append(
            f"{checksum}  {archive_path.name}"
        )

        print(f"SHA256: {checksum}")

    # ------------------------------------------------------------
    # Write SHA256SUMS
    # ------------------------------------------------------------
    checksum_file = output_dir / "SHA256SUMS"

    with checksum_file.open(
        "w",
        encoding="utf-8",
        newline="\n",
    ) as f:

        f.write("\n".join(checksums))
        f.write("\n")

    print()
    print("=" * 70)
    print("DONE")
    print("=" * 70)
    print(f"Archives : {output_dir}")
    print(f"Checksum : {checksum_file}")
    print(f"Archives : {len(checksums)}")
    print("=" * 70)
    
if __name__ == "__main__":
    main()