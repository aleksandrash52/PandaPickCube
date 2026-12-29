"""Проверка записей из вывода Colab и построение диаграммы точности."""
import csv
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent
runs = json.loads((root / 'runs.json').read_text(encoding='utf-8'))
assert len(set(row[0] for row in runs)) == len(runs)
fig, ax = plt.subplots(figsize=(11, 1.15 * len(runs) + 1.9))
with (root / 'episodes.csv').open('w', encoding='utf-8', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['experiment', 'episode', 'evaluation_reward', 'lift', 'distance_mm', 'success'])
    for j, (name, steps, reward, sec, lifts, sr, distances, rewards, flags) in enumerate(runs):
        assert len(distances) == len(rewards) == len(flags) == 10
        assert flags.count('1') == lifts
        assert sum(d < 50 for d in distances) == sr
        for i, (distance, value, lifted) in enumerate(zip(distances, rewards, flags), start=1):
            ok = distance < 50
            writer.writerow([name, i, value, lifted, distance, int(ok)])
            ax.add_patch(plt.Rectangle((i-.47, j-.42), .94, .84, color='#D5F2E9' if ok else '#FFE2D7', lw=0))
            ax.text(i, j, str(distance), ha='center', va='center', color='#115F51' if ok else '#993915', fontsize=12)
        ax.text(10.8, j, f'{sr}/10', va='center', weight='bold', color='#18273D', fontsize=13)
        print(name, 'SR', sr, 'reward', round(reward, 3), 'mean mm', sum(distances)/10)
ax.set_xlim(.4, 11.8)
ax.set_ylim(len(runs)-.5,-.5)
ax.set_xticks(range(1,11))
ax.set_yticks(range(len(runs)), [r[0] for r in runs])
ax.xaxis.tick_top()
ax.tick_params(length=0,pad=8,colors='#27354B', labelsize=11)
ax.text(10.8,-.64,'SR',weight='bold',color='#18273D')
ax.set_title('Расстояние от кубика до цели в конце каждого эпизода, мм',loc='left',pad=38,fontsize=15,weight='bold',color='#18273D')
for spine in ax.spines.values():
    spine.set_visible(False)
ax.set_xlabel('Зелёный — меньше 50 мм. Оранжевый — цель не достигнута.',labelpad=14,loc='left')
fig.tight_layout()
fig.savefig(root/'distances.png',dpi=165,bbox_inches='tight')
