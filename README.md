# ML Dataset File Manager

A Python utility for inspecting dataset directories before machine learning workflows. It recursively inventories files, extracts filesystem metadata, summarizes storage usage, identifies zero-byte files, and exports a structured UTF-8 JSON report without reading file contents.

## Features

- Normalize and validate dataset paths with `pathlib`.
- Recursively collect files in sorted order.
- Extract relative paths, extensions, sizes, and modification timestamps.
- Calculate total size in bytes and MiB, counts by extension, empty files, and the largest file.
- Handle empty datasets and reject invalid input directories.
- Export JSON reports with Unicode support.
- 16 automated unit and integration tests using `unittest`.

## Requirements

Python 3.8+; standard library only. No external dependencies.

## Usage

From the repository directory, run the example with an existing dataset directory and an output path **outside** that directory:

```bash
python3 example.py ./data ./reports/dataset_report.json
```

Alternatively, use the Python API:

```python
from dataset_file_manager import run_pipeline

result = run_pipeline("data", "reports/dataset_report.json")
print(result["summary"])
```

The saved report has two top-level keys: `summary` and `files`. The API returns `status`, an absolute `report_path`, and `summary`.

## Example summary

For the nine synthetic files used in the test suite:

```json
{
    "total_files": 9,
    "total_size_bytes": 35584,
    "total_size_mib": 0.033935546875,
    "empty_count": 1,
    "empty_files": ["raw/empty.csv"],
    "files_by_extension": {".csv": 4, ".json": 2, ".npy": 1, ".pkl": 1, ".log": 1},
    "largest_file": {"relative_path": "models/classifier.pkl", "size_bytes": 16384}
}
```

## Architecture

| Function | Responsibility |
| --- | --- |
| `validate_directory` | Normalize and validate the input directory |
| `collect_files` | Recursively collect and sort file paths |
| `extract_metadata` | Convert file metadata to JSON-compatible values |
| `summarize_dataset` | Aggregate metadata and identify empty/largest files |
| `save_report` | Create output directories and write JSON |
| `run_pipeline` | Coordinate the workflow and return the result |

## Testing

```bash
python3 -m unittest test_dataset_file_manager -v
```

The tests create isolated temporary directories and cover validation, recursive discovery, metadata, aggregation, Unicode serialization, and end-to-end behavior.

## Limitations

- This is a metadata inventory, not a content or schema validator; extensions do not establish actual file formats.
- Empty means zero bytes, not an empty table or semantically empty content.
- Output should be outside the scanned directory to avoid including previous reports in later scans. Existing output files are overwritten.
- Paths use native OS separators; timestamps use local time.
- File permissions, symlinks, and concurrent filesystem changes are not comprehensively handled. Only scan directories you trust.
- File size is logical size in bytes, not necessarily disk allocation or memory required to load the data.

## Skills demonstrated

Python, pathlib, JSON serialization, list comprehensions, generator expressions, dictionary aggregation, modular design, unit and integration testing, and dataset inventory automation.
