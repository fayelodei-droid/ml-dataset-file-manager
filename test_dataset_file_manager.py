import json
import tempfile
import unittest
from pathlib import Path
from dataset_file_manager import (
    validate_directory, collect_files, extract_metadata,
    summarize_dataset, save_report, run_pipeline,
)


class DatasetFileManagerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.dataset = self.root / 'dataset'
        self.dataset.mkdir()
        self.sizes = {
            'raw/train.csv': 4096, 'raw/test.csv': 2048,
            'raw/labels.json': 512, 'raw/empty.csv': 0,
            'processed/features.npy': 8192, 'processed/cleaned.csv': 3072,
            'models/classifier.pkl': 16384, 'configs/training.json': 256,
            'logs/training.log': 1024,
        }
        for name, size in self.sizes.items():
            path = self.dataset / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b'\x00' * size)
        self.output = self.root / 'reports' / 'report.json'

    def metadata(self):
        return [extract_metadata(p, self.dataset) for p in collect_files(self.dataset)]

    def test_validate_directory(self):
        result = validate_directory(str(self.dataset))
        self.assertIsInstance(result, Path)
        self.assertEqual(result, self.dataset.resolve())

    def test_validate_missing_directory(self):
        with self.assertRaisesRegex(ValueError, 'Invalid dataset directory'):
            validate_directory(self.root / 'missing')

    def test_validate_file_instead_of_directory(self):
        with self.assertRaises(ValueError):
            validate_directory(self.dataset / 'raw/train.csv')

    def test_collect_files(self):
        result = collect_files(self.dataset)
        self.assertEqual(result, sorted(self.dataset / p for p in self.sizes))
        self.assertTrue(all(isinstance(p, Path) for p in result))

    def test_collect_empty_directory(self):
        empty = self.root / 'empty'
        empty.mkdir()
        self.assertEqual(collect_files(empty), [])

    def test_extract_metadata(self):
        result = extract_metadata(self.dataset / 'raw/train.csv', self.dataset)
        self.assertEqual(result['name'], 'train.csv')
        self.assertEqual(result['relative_path'], str(Path('raw/train.csv')))
        self.assertEqual(result['extension'], '.csv')
        self.assertEqual(result['size_bytes'], 4096)
        self.assertEqual(result['size_mib'], 4096 / 1024**2)
        self.assertFalse(result['is_empty'])
        self.assertRegex(result['modified_at'], r'^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}$')
        json.dumps(result)

    def test_extract_empty_file(self):
        result = extract_metadata(self.dataset / 'raw/empty.csv', self.dataset)
        self.assertTrue(result['is_empty'])
        self.assertEqual(result['size_bytes'], 0)

    def test_summary_total(self):
        result = summarize_dataset(self.metadata())
        self.assertEqual(result['total_files'], 9)
        self.assertEqual(result['total_size_bytes'], 35584)
        self.assertEqual(result['total_size_mib'], 35584 / 1024**2)

    def test_summary_extensions(self):
        self.assertEqual(summarize_dataset(self.metadata())['files_by_extension'],
                         {'.csv': 4, '.json': 2, '.npy': 1, '.pkl': 1, '.log': 1})

    def test_summary_empty_files(self):
        result = summarize_dataset(self.metadata())
        self.assertEqual(result['empty_count'], 1)
        self.assertEqual(result['empty_files'], [str(Path('raw/empty.csv'))])

    def test_summary_largest_file(self):
        self.assertEqual(summarize_dataset(self.metadata())['largest_file'],
                         {'relative_path': str(Path('models/classifier.pkl')), 'size_bytes': 16384})

    def test_summary_empty_dataset(self):
        self.assertEqual(summarize_dataset([]), {
            'total_files': 0, 'total_size_bytes': 0, 'total_size_mib': 0.0,
            'empty_count': 0, 'empty_files': [], 'files_by_extension': {}, 'largest_file': None,
        })

    def test_save_report_unicode(self):
        report = {'name': 'дані', 'files': []}
        result = save_report(report, self.output)
        self.assertEqual(result, str(self.output.resolve()))
        text = self.output.read_text(encoding='utf-8')
        self.assertIn('дані', text)
        self.assertEqual(json.loads(text), report)

    def test_pipeline(self):
        result = run_pipeline(self.dataset, self.output)
        self.assertEqual(result['status'], 'success')
        self.assertEqual(result['report_path'], str(self.output.resolve()))
        report = json.loads(self.output.read_text(encoding='utf-8'))
        self.assertEqual(set(report), {'summary', 'files'})
        self.assertEqual(result['summary'], report['summary'])
        self.assertEqual(report['summary']['total_files'], 9)
        self.assertEqual(len(report['files']), 9)
        self.assertTrue(all(isinstance(f, dict) for f in report['files']))
        self.assertEqual(report['files'], self.metadata())

    def test_pipeline_empty_dataset(self):
        empty = self.root / 'empty'
        empty.mkdir()
        result = run_pipeline(empty, self.output)
        self.assertEqual(result['summary'], summarize_dataset([]))
        self.assertEqual(json.loads(self.output.read_text(encoding='utf-8'))['files'], [])

    def test_pipeline_invalid_directory(self):
        with self.assertRaises(ValueError):
            run_pipeline(self.root / 'missing', self.output)
        self.assertFalse(self.output.exists())


if __name__ == '__main__':
    unittest.main()
