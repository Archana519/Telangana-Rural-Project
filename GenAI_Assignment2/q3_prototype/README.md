# Q3 prototype – LSTM melody generator (23ITE301 Assignment II)

Requirements: Python 3.10+, `torch` (CPU is fine), `numpy`, `matplotlib`.

```bash
python melody_lstm.py experiment                 # 3 seeds, all baselines, writes results/metrics.json + samples (~6 min CPU)
python melody_lstm.py train --model beat         # train + save one model (~1 min)
python melody_lstm.py generate --n 3 --prime "60:2,62:2,64:2,65:2" --temperature 0.9
```
`--prime` = opening notes as `midi_pitch:duration_in_eighths`. Output: `output/melodyN.mid/.wav/.png`.

Data: synthetic rule-based melodies + 3 public-domain tunes (transposed). No real or personal data.
Results in `results/metrics.json` are measured (seeded); see the report PDF for interpretation and limitations.
