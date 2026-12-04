import argparse
import json
from dataset_file_manager import run_pipeline


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate a dataset inventory report.")
    parser.add_argument("directory", help="Dataset directory to scan")
    parser.add_argument("output_path", help="JSON report path outside the dataset")
    args = parser.parse_args()
    print(json.dumps(run_pipeline(args.directory, args.output_path), indent=4, ensure_ascii=False))
