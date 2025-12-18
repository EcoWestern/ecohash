# ecohash

A tiny CLI to **hash files** and **verify checksums** (SHA-256/SHA-1/MD5). Designed to be fast to clone, fast to run, and easy to audit.

## Install

```bash
python -m pip install -U pip
pip install .
```

Or with pipx:

```bash
pipx install .
```

## Usage

Hash one or more files:

```bash
ecohash path/to/file.iso
ecohash --algo sha1 file1 file2
```

Write a checksum file (sha256sum-style):

```bash
ecohash --write checksums.txt file1 file2
```

Verify:

```bash
ecohash --check checksums.txt
```

## License

MIT (see LICENSE).
