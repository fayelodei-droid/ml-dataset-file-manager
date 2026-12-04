from pathlib import Path
from datetime import datetime
import json


def validate_directory(directory):
    path = Path(directory)
    path = path.expanduser()
    path = path.resolve()
    if not path.is_dir():
        raise ValueError("Invalid dataset directory.")
    return path


def collect_files(directory):
    files = sorted([file for file in directory.rglob("*") if file.is_file()])
    return files


def extract_metadata(file_path, base_dir):
    stat = file_path.stat()
    name = file_path.name
    suffix = file_path.suffix
    size = stat.st_size
    size_mib = size / (1024 ** 2)
    date = datetime.fromtimestamp(stat.st_mtime)
    modified_date = date.strftime("%Y-%m-%d %H:%M:%S")
    is_empty = False
    if size == 0:
        is_empty = True
    relative_path = str(file_path.relative_to(base_dir))
    results = {
        "name": name,
        "relative_path": relative_path,
        "extension": suffix,
        "size_bytes": size,
        "size_mib": size_mib,
        "modified_at": modified_date,
        "is_empty": is_empty
    }
    return results


def summarize_dataset(metadata):
    total_files = len(metadata)
    total_size = sum(value["size_bytes"] for value in metadata)
    size_mib = total_size / (1024 ** 2)
    files_by_extension = {}
    suffixes = [suffix["extension"] for suffix in metadata]
    for suffix in suffixes:
        files_by_extension[suffix] = files_by_extension.get(suffix, 0) + 1
    empty_files = [value["relative_path"] for value in metadata if value["size_bytes"] == 0]
    empty_count = len(empty_files)
    max_size = max(metadata, key=lambda value: value["size_bytes"], default=None)
    if max_size:
        largest_file = {
            "relative_path": max_size["relative_path"],
            "size_bytes": max_size["size_bytes"]
        }
    else:
        largest_file = None
    results = {
        "total_files": total_files,
        "total_size_bytes": total_size,
        "total_size_mib": size_mib,
        "empty_count": empty_count,
        "empty_files": empty_files,
        "files_by_extension": files_by_extension,
        "largest_file": largest_file
    }
    return results


def save_report(report, output_path):
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    json_text = json.dumps(report, indent=4, ensure_ascii=False)
    path.write_text(json_text, encoding="utf-8")
    resolve_path = str(path.resolve())
    return resolve_path


def run_pipeline(directory, output_path):
    validated_directory = validate_directory(directory)
    files = collect_files(validated_directory)
    extract_data = [extract_metadata(file_path, validated_directory) for file_path in files]
    report = {
        "summary": summarize_dataset(extract_data),
        "files": extract_data
    }
    save_data = save_report(report, output_path)
    final_result = {
        "status": "success",
        "report_path": save_data,
        "summary": report["summary"]
    }
    return final_result
