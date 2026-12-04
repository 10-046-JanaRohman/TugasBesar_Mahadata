"""Buat grafik dari tabel hasil, tanpa menghitung atau mengubah metrik model."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def main():
    folder = Path('results')
    with (folder / 'metrics.csv').open(encoding='utf-8') as f:
        test = [r for r in csv.DictReader(f) if r['split'] == 'test']
    fig, ax = plt.subplots(figsize=(8, 3.5))
    ax.bar([r['model'] for r in test], [float(r['mae']) for r in test], color=['#4264a3', '#7c8999'])
    ax.set_ylabel('MAE kasus per juta per hari')
    ax.set_title('Galat uji Januari sampai Maret 2022')
    fig.tight_layout()
    fig.savefig(folder / 'model_mae.png', dpi=180)
    plt.close(fig)
    with (folder / 'monthly.csv').open(encoding='utf-8') as f:
        rows = list(csv.DictReader(f))
    fig, ax = plt.subplots(figsize=(8, 3.5))
    ax.plot([r['month'] for r in rows], [float(r['mean_cases_pm']) for r in rows])
    ax.set_ylabel('Rerata kasus per juta')
    ax.tick_params(axis='x', rotation=60)
    ax.set_title('Rerata observasi negara per bulan, tidak tertimbang populasi')
    fig.tight_layout()
    fig.savefig(folder / 'monthly_cases.png', dpi=180)
    plt.close(fig)


if __name__ == '__main__':
    main()
