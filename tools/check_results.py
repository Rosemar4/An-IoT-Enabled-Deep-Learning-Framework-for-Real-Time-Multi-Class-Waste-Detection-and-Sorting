"""Run python3 tools/check_results.py to verify the published validation table."""
import csv
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOG = ROOT / 'train_results_new/kaggle/working/runs/detect/train/results.csv'
METRICS = ('mAP50', 'mAP50-95', 'precision', 'recall')


def percent(value):
    return str((value * 100).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)) + '%'


def verify(log, readme):
    with log.open(encoding='utf-8', newline='') as stream:
        records = list(csv.DictReader(stream))
    if [int(r['epoch']) for r in records] != list(range(1, 101)):
        raise ValueError('Expected exactly the 100 recorded epochs, in order')
    rows = {int(r['epoch']): [Decimal(r[f'metrics/{m}(B)']) for m in METRICS]
            for r in records}
    peaks = [max(rows, key=lambda e: rows[e][i]) for i in range(2)]
    expected = []
    for epoch in sorted(set(peaks + [100])):
        values = [percent(v) for v in rows[epoch]]
        for i, peak in enumerate(peaks):
            if epoch == peak:
                values[i] = '**' + values[i] + '**'
        label = '100 (final)' if epoch == 100 else str(epoch)
        expected.append('| ' + ' | '.join([label] + values) + ' |')
    section = readme.split('## YOLOv8n validation results', 1)[-1].split('\n## ', 1)[0]
    actual = [line for line in section.splitlines() if line.startswith('| ') and '%' in line]
    if actual != expected:
        raise ValueError('Validation table does not match the CSV. Expected rows:\n' +
                         '\n'.join(expected))
    return expected


if __name__ == '__main__':
    print(*verify(LOG, (ROOT / 'README.md').read_text(encoding='utf-8')), sep='\n')
