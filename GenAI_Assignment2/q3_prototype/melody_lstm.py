#!/usr/bin/env python3
"""
Q3 prototype - symbolic melody generation with an LSTM (CBIT 23ITE301, Assignment II).

What it does
  1. builds a SYNTHETIC corpus of 8-bar melodies (rule-based generator, random keys/modes)
     plus a few PUBLIC-DOMAIN folk tunes (transposed to 12 keys);
  2. trains a 2-layer LSTM language model over (pitch, duration) note events;
  3. generates new melodies (optionally primed with a user-supplied opening);
  4. writes MIDI + WAV + piano-roll PNG;
  5. evaluates LSTM vs. two baselines (uniform-random, bigram Markov) with
     objective, MEASURED metrics.

Usage (CPU only, ~2-3 minutes for the full experiment):
  python melody_lstm.py experiment            # train 3 seeds, evaluate, write results/
  python melody_lstm.py train --model beat    # quick: train + save one model (~1 min)
  python melody_lstm.py generate --n 3        # sample from the saved model
  python melody_lstm.py generate --prime "60:2,62:2,64:2" --temperature 0.9

Pitch = MIDI number, duration = number of eighth notes (1,2,3,4,6,8).
"""
import argparse
import json
import math
import os
import random
import struct
import wave
from collections import Counter, defaultdict

import numpy as np
import torch
import torch.nn as nn

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(HERE, "results")
LOW, HIGH = 48, 84
DURS = [1, 2, 3, 4, 6, 8]
PAD, BOS, EOS = 0, 1, 2
VOCAB = [("PAD",), ("BOS",), ("EOS",)] + [(p, d) for p in range(LOW, HIGH + 1) for d in DURS]
TOK = {v: i for i, v in enumerate(VOCAB)}
MAJOR = [0, 2, 4, 5, 7, 9, 11]
MINOR = [0, 2, 3, 5, 7, 8, 10]

# ----------------------------------------------------------------------------
# 1. Data: synthetic generator + public-domain tunes
# ----------------------------------------------------------------------------
BAR_RHYTHMS = [(2, 2, 2, 2), (4, 2, 2), (2, 2, 4), (2, 1, 1, 2, 2), (1, 1, 2, 2, 2),
               (4, 4), (2, 2, 1, 1, 2), (1, 1, 1, 1, 2, 2), (2, 1, 1, 4)]
CADENCE_RHYTHMS = [(2, 2, 4), (4, 4), (2, 2, 2, 2), (2, 1, 1, 4), (8,)]
STEPS = [-3, -2, -1, 0, 1, 2, 3]
STEP_W = [0.03, 0.10, 0.30, 0.14, 0.30, 0.10, 0.03]


def deg2pitch(tonic, scale, deg):
    octave, idx = divmod(deg, 7)
    return tonic + 12 * octave + scale[idx]


def walk(rng, start, n, lo=-4, hi=9):
    degs, d = [], start
    for _ in range(n):
        degs.append(d)
        d = min(hi, max(lo, d + rng.choices(STEPS, STEP_W)[0]))
    return degs


def make_bar(rng, start_deg):
    rh = rng.choice(BAR_RHYTHMS)
    return rh, walk(rng, start_deg, len(rh))


def cadence(rng, prev_deg, final_deg, half):
    """Final bar: approach the target degree from a neighbouring degree."""
    rh = rng.choice(CADENCE_RHYTHMS)
    n = len(rh)
    degs = walk(rng, prev_deg, n - 2) if n > 2 else []
    if n >= 2:
        degs.append(final_deg + rng.choice([-1, 1]))
    degs.append(final_deg)
    return rh, degs


def synth_melody(rng):
    """8 bars of 4/4 (64 eighth-units) in a random key/mode. Form ~ A A' B cad | A A'' B' cad."""
    tonic = rng.randint(55, 66)
    scale = rng.choice([MAJOR, MINOR])
    s = rng.choice([0, 2, 4])
    a_rh, a_dg = make_bar(rng, s)
    bars = [(a_rh, a_dg)]
    shift = rng.choice([-2, -1, 0, 1, 2])
    bars.append((a_rh, [d + shift for d in a_dg]) if rng.random() < .75 else make_bar(rng, a_dg[-1]))
    b_rh, b_dg = make_bar(rng, bars[-1][1][-1])
    bars.append((b_rh, b_dg))
    bars.append(cadence(rng, b_dg[-1], 4, True))                       # half cadence on the 5th degree
    bars.append((a_rh, [d + rng.choice([0, 0, 1]) for d in a_dg]))     # A returns
    bars.append((a_rh, [d + shift + rng.choice([0, 1]) for d in a_dg]) if rng.random() < .6 else make_bar(rng, a_dg[0]))
    bars.append(make_bar(rng, bars[-1][1][-1]))
    bars.append(cadence(rng, bars[-1][1][-1], 0, False))               # full cadence on the tonic
    notes = []
    for rh, dg in bars:
        for dur, d in zip(rh, dg):
            p = deg2pitch(tonic, scale, d)
            while p > HIGH:
                p -= 12
            while p < LOW:
                p += 12
            notes.append((p, dur))
    return notes


# Public-domain tunes (simplified; C major; pitch, duration in eighths). Train / held-out split below.
_C, _D, _E, _F, _G, _A, _B = 60, 62, 64, 65, 67, 69, 71
TUNES = {
    "twinkle": [(_C, 2), (_C, 2), (_G, 2), (_G, 2), (_A, 2), (_A, 2), (_G, 4), (_F, 2), (_F, 2), (_E, 2), (_E, 2), (_D, 2), (_D, 2), (_C, 4),
                (_G, 2), (_G, 2), (_F, 2), (_F, 2), (_E, 2), (_E, 2), (_D, 4), (_G, 2), (_G, 2), (_F, 2), (_F, 2), (_E, 2), (_E, 2), (_D, 4),
                (_C, 2), (_C, 2), (_G, 2), (_G, 2), (_A, 2), (_A, 2), (_G, 4), (_F, 2), (_F, 2), (_E, 2), (_E, 2), (_D, 2), (_D, 2), (_C, 4)],
    "ode_to_joy": [(_E, 2), (_E, 2), (_F, 2), (_G, 2), (_G, 2), (_F, 2), (_E, 2), (_D, 2), (_C, 2), (_C, 2), (_D, 2), (_E, 2), (_E, 3), (_D, 1), (_D, 4),
                   (_E, 2), (_E, 2), (_F, 2), (_G, 2), (_G, 2), (_F, 2), (_E, 2), (_D, 2), (_C, 2), (_C, 2), (_D, 2), (_E, 2), (_D, 3), (_C, 1), (_C, 4)],
    "au_clair": [(_C, 2), (_C, 2), (_C, 2), (_D, 2), (_E, 4), (_D, 4), (_C, 2), (_E, 2), (_D, 2), (_D, 2), (_C, 8),
                 (_C, 2), (_C, 2), (_C, 2), (_D, 2), (_E, 4), (_D, 4), (_C, 2), (_E, 2), (_D, 2), (_D, 2), (_C, 8),
                 (_D, 2), (_D, 2), (_D, 2), (_D, 2), (_A, 4), (_A, 4), (_D, 2), (_C, 2), (_B, 2), (_A, 2), (_G, 8),
                 (_C, 2), (_C, 2), (_C, 2), (_D, 2), (_E, 4), (_D, 4), (_C, 2), (_E, 2), (_D, 2), (_D, 2), (_C, 8)],
    "mary_lamb": [(_E, 2), (_D, 2), (_C, 2), (_D, 2), (_E, 2), (_E, 2), (_E, 4), (_D, 2), (_D, 2), (_D, 4), (_E, 2), (_G, 2), (_G, 4),
                  (_E, 2), (_D, 2), (_C, 2), (_D, 2), (_E, 2), (_E, 2), (_E, 2), (_E, 2), (_D, 2), (_D, 2), (_E, 2), (_D, 2), (_C, 8)],
    "frere_jacques": [(_C, 2), (_D, 2), (_E, 2), (_C, 2), (_C, 2), (_D, 2), (_E, 2), (_C, 2), (_E, 2), (_F, 2), (_G, 4), (_E, 2), (_F, 2), (_G, 4),
                      (_G, 1), (_A, 1), (_G, 1), (_F, 1), (_E, 2), (_C, 2), (_G, 1), (_A, 1), (_G, 1), (_F, 1), (_E, 2), (_C, 2),
                      (_C, 2), (_G - 12, 2), (_C, 4), (_C, 2), (_G - 12, 2), (_C, 4)],
}
TRAIN_TUNES = ["twinkle", "ode_to_joy", "au_clair"]
TEST_TUNES = ["mary_lamb", "frere_jacques"]


def transpose_all(tune):
    return [[(p + k, d) for p, d in tune] for k in range(-6, 6)]


def encode(notes):
    return [BOS] + [TOK[n] for n in notes] + [EOS]


def build_corpus(seed=0, n_synth=900):
    rng = random.Random(seed)
    synth = [synth_melody(rng) for _ in range(n_synth)]
    n_val = 100
    real_train = [m for t in TRAIN_TUNES for m in transpose_all(TUNES[t])]
    real_test = [m for t in TEST_TUNES for m in transpose_all(TUNES[t])]
    train = synth[n_val:] + real_train
    return {"train": train, "val": synth[:n_val], "test_real": real_test, "n_real_train": len(real_train)}


# ----------------------------------------------------------------------------
# 2. Models
# ----------------------------------------------------------------------------
DUR_TABLE = torch.tensor([0, 0, 0] + [v[1] for v in VOCAB[3:]])


def beat_pos(x, offset=0):
    """Position (0..7, in eighths) inside the bar at which the NEXT note starts, after consuming token x[t]."""
    return (offset + torch.cumsum(DUR_TABLE[x], dim=1)) % 8


class MelodyLSTM(nn.Module):
    """use_pos=True adds an explicit 'position in bar' input (the improvement tested in the ablation)."""

    def __init__(self, vocab=len(VOCAB), emb=64, hid=192, layers=2, dropout=0.3, use_pos=False):
        super().__init__()
        self.use_pos = use_pos
        self.emb = nn.Embedding(vocab, emb, padding_idx=PAD)
        self.pos_emb = nn.Embedding(8, 16) if use_pos else None
        self.lstm = nn.LSTM(emb + (16 if use_pos else 0), hid, layers, batch_first=True, dropout=dropout)
        self.drop = nn.Dropout(dropout)
        self.out = nn.Linear(hid, vocab)

    def forward(self, x, state=None, offset=0):
        e = self.emb(x)
        if self.use_pos:
            e = torch.cat([e, self.pos_emb(beat_pos(x, offset))], -1)
        h, state = self.lstm(self.drop(e), state)
        return self.out(self.drop(h)), state


class Bigram:
    """Baseline: first-order Markov chain over note events with add-k smoothing."""

    def __init__(self, seqs, k=0.05):
        self.k, self.V = k, len(VOCAB)
        self.c = defaultdict(Counter)
        for s in seqs:
            for a, b in zip(s[:-1], s[1:]):
                self.c[a][b] += 1

    def probs(self, prev):
        row = self.c[prev]
        tot = sum(row.values()) + self.k * self.V
        p = np.full(self.V, self.k / tot)
        for b, n in row.items():
            p[b] = (n + self.k) / tot
        p[[PAD, BOS]] = 0
        return p / p.sum()

    def perplexity(self, seqs):
        nll, n = 0.0, 0
        for s in seqs:
            for a, b in zip(s[:-1], s[1:]):
                nll -= math.log(self.probs(a)[b]); n += 1
        return math.exp(nll / n)


def batchify(seqs, idx):
    m = max(len(seqs[i]) for i in idx)
    x = torch.full((len(idx), m), PAD, dtype=torch.long)
    for r, i in enumerate(idx):
        x[r, :len(seqs[i])] = torch.tensor(seqs[i])
    return x


@torch.no_grad()
def lstm_perplexity(model, seqs):
    model.eval()
    lossf = nn.CrossEntropyLoss(ignore_index=PAD, reduction="sum")
    nll, n = 0.0, 0
    for i in range(0, len(seqs), 64):
        x = batchify(seqs, range(i, min(i + 64, len(seqs))))
        lg, _ = model(x[:, :-1])
        nll += lossf(lg.reshape(-1, lg.size(-1)), x[:, 1:].reshape(-1)).item()
        n += (x[:, 1:] != PAD).sum().item()
    return math.exp(nll / n)


def train_lstm(corpus, seed, epochs=60, bs=32, lr=3e-3, patience=8, verbose=True, use_pos=False):
    torch.manual_seed(seed); np.random.seed(seed); random.seed(seed)
    train = [encode(m) for m in corpus["train"]]
    val = [encode(m) for m in corpus["val"]]
    model = MelodyLSTM(use_pos=use_pos)
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    lossf = nn.CrossEntropyLoss(ignore_index=PAD)
    best, best_state, bad, hist = 1e9, None, 0, []
    for ep in range(1, epochs + 1):
        model.train()
        order = list(range(len(train))); random.shuffle(order)
        tl, nb = 0.0, 0
        for i in range(0, len(order), bs):
            x = batchify(train, order[i:i + bs])
            lg, _ = model(x[:, :-1])
            loss = lossf(lg.reshape(-1, lg.size(-1)), x[:, 1:].reshape(-1))
            opt.zero_grad(); loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step(); tl += loss.item(); nb += 1
        vp = lstm_perplexity(model, val)
        hist.append((ep, math.exp(tl / nb), vp))
        if verbose and (ep % 5 == 0 or ep == 1):
            print(f"  seed {seed} epoch {ep:2d}  train ppl {math.exp(tl / nb):6.2f}  val ppl {vp:6.2f}")
        if vp < best - 1e-3:
            best, bad = vp, 0
            best_state = {k: v.clone() for k, v in model.state_dict().items()}
        else:
            bad += 1
            if bad >= patience:
                break
    model.load_state_dict(best_state)
    return model, hist


# ----------------------------------------------------------------------------
# 3. Generation
# ----------------------------------------------------------------------------
def sample_idx(probs, rng):
    return int(rng.choice(len(probs), p=probs))


@torch.no_grad()
def gen_lstm(model, rng, temperature=1.0, prime=None, max_notes=80):
    model.eval()
    seq = [BOS] + [TOK[n] for n in (prime or [])]
    x = torch.tensor([seq])
    lg, state = model(x)
    notes = list(prime or [])
    t_run = sum(d for _, d in notes)
    ended = False
    while len(notes) < max_notes:
        logits = lg[0, -1] / temperature
        logits[[PAD, BOS]] = -1e9
        p = torch.softmax(logits, -1).numpy().astype(np.float64); p /= p.sum()
        t = sample_idx(p, rng)
        if t == EOS:
            ended = True; break
        notes.append(VOCAB[t])
        # offset = onset position before this token, so beat_pos adds its duration
        lg, state = model(torch.tensor([[t]]), state, offset=t_run % 8)
        t_run += VOCAB[t][1]
    return notes, ended


def gen_bigram(bg, rng, temperature=1.0, max_notes=80):
    prev, notes, ended = BOS, [], False
    while len(notes) < max_notes:
        p = bg.probs(prev) ** (1 / temperature); p /= p.sum()
        t = sample_idx(p, rng)
        if t == EOS:
            ended = True; break
        notes.append(VOCAB[t]); prev = t
    return notes, ended


def gen_random(rng, max_notes=80):
    n = int(rng.integers(24, 45))
    return [(int(rng.integers(55, 80)), int(rng.choice([1, 2, 4]))) for _ in range(n)], True


# ----------------------------------------------------------------------------
# 4. Metrics (all objective, computed on generated note lists)
# ----------------------------------------------------------------------------
def best_key_fit(notes):
    pcs = [p % 12 for p, _ in notes]
    best = (0.0, 0)
    for t in range(12):
        sc = {(t + x) % 12 for x in MAJOR}
        f = sum(pc in sc for pc in pcs) / len(pcs)
        if f > best[0]:
            best = (f, t)
    return best  # (in-scale fraction, major-tonic pc)


def intervals(notes):
    return [b[0] - a[0] for a, b in zip(notes[:-1], notes[1:])]


def interval_hist(all_melodies):
    c = Counter()
    for m in all_melodies:
        for i in intervals(m):
            c[max(-12, min(12, i))] += 1
    tot = sum(c.values())
    return np.array([c[i] / tot for i in range(-12, 13)])


def ngrams(seq, n):
    return [tuple(seq[i:i + n]) for i in range(len(seq) - n + 1)]


def evaluate_set(mels, ended, train_mels, ref_hist):
    """Return dict of metrics over a list of generated melodies."""
    train_6 = set(g for m in train_mels for g in ngrams(m, 6))
    fits = [best_key_fit(m) for m in mels]
    in_scale = np.mean([f for f, _ in fits])
    strict = np.mean([f >= 0.97 for f, _ in fits])
    # final note = tonic of best-fit major key or of its relative minor
    cad = np.mean([(m[-1][0] % 12) in (t, (t + 9) % 12) for m, (_, t) in zip(mels, fits)])
    steps = np.mean([abs(i) <= 2 for m in mels for i in intervals(m)])
    leaps = np.mean([abs(i) > 7 for m in mels for i in intervals(m)])
    l1 = float(np.abs(interval_hist(mels) - ref_hist).sum())
    seen6 = np.mean([g in train_6 for m in mels for g in ngrams(m, 6)])
    bars_ok = np.mean([sum(d for _, d in m) % 8 == 0 for m in mels])
    full8 = np.mean([sum(d for _, d in m) == 64 for m in mels])

    def has_rep(m):  # transposition-invariant motif repetition: repeated (interval,duration) 4-gram
        ev = [(b[0] - a[0], b[1]) for a, b in zip(m[:-1], m[1:])]
        c = Counter(ngrams(ev, 4))
        return any(v > 1 for v in c.values())
    rep = np.mean([has_rep(m) for m in mels])
    return {"in_scale_fraction": float(in_scale), "strictly_in_key_(>=97%)": float(strict),
            "final_note_is_tonic": float(cad), "stepwise_motion": float(steps), "leaps_gt_fifth": float(leaps),
            "interval_hist_L1_vs_train": l1, "6gram_seen_in_train": float(seen6),
            "ends_with_EOS": float(np.mean(ended)), "complete_bars": float(bars_ok),
            "exactly_8_bars": float(full8), "motif_repetition": float(rep),
            "mean_notes": float(np.mean([len(m) for m in mels]))}


# ----------------------------------------------------------------------------
# 5. Output: MIDI, WAV, piano roll
# ----------------------------------------------------------------------------
def _vlq(n):
    out = [n & 0x7F]
    n >>= 7
    while n:
        out.append((n & 0x7F) | 0x80); n >>= 7
    return bytes(reversed(out))


def write_midi(notes, path, bpm=120):
    tpq = 480; eighth = tpq // 2
    trk = _vlq(0) + b"\xff\x51\x03" + struct.pack(">I", int(60_000_000 / bpm))[1:]
    trk += _vlq(0) + b"\xc0\x00"
    for p, d in notes:
        trk += _vlq(0) + bytes([0x90, p, 80]) + _vlq(d * eighth) + bytes([0x80, p, 0])
    trk += _vlq(0) + b"\xff\x2f\x00"
    with open(path, "wb") as f:
        f.write(b"MThd" + struct.pack(">IHHH", 6, 0, 1, tpq) + b"MTrk" + struct.pack(">I", len(trk)) + trk)


def write_wav(notes, path, bpm=120, sr=22050):
    eighth = 30.0 / bpm
    chunks = []
    for p, d in notes:
        n = int(sr * d * eighth); t = np.arange(n) / sr
        f = 440.0 * 2 ** ((p - 69) / 12)
        w = np.sin(2 * np.pi * f * t) + .4 * np.sin(4 * np.pi * f * t) + .15 * np.sin(6 * np.pi * f * t)
        env = np.minimum(1, t / 0.01) * np.exp(-2.2 * t / max(d * eighth, .25))
        env[-int(sr * .02):] *= np.linspace(1, 0, int(sr * .02))
        chunks.append(w * env)
    a = np.concatenate(chunks); a = a / (np.abs(a).max() + 1e-9) * 0.8
    with wave.open(path, "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr)
        f.writeframes((a * 32767).astype("<i2").tobytes())


def piano_roll(notes, path, title=""):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(9, 2.6))
    t = 0
    for p, d in notes:
        ax.add_patch(plt.Rectangle((t / 8, p - .4), d / 8 - .02, .8, color="#2b6cb0"))
        t += d
    ax.set_xlim(0, max(8, t / 8)); ax.set_ylim(min(p for p, _ in notes) - 2, max(p for p, _ in notes) + 2)
    ax.set_xlabel("bars (4/4)"); ax.set_ylabel("MIDI pitch"); ax.set_title(title, fontsize=9)
    for b in range(0, int(t / 8) + 1):
        ax.axvline(b, color="#ccc", lw=.5)
    fig.tight_layout(); fig.savefig(path, dpi=150); plt.close(fig)


NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]


def describe(notes):
    f, t = best_key_fit(notes)
    return f"{len(notes)} notes, best-fit key set = {NAMES[t]} major / {NAMES[(t + 9) % 12]} minor ({f:.0%} of notes in key)"


# ----------------------------------------------------------------------------
# 6. Commands
# ----------------------------------------------------------------------------
def cmd_experiment(a):
    os.makedirs(RESULTS, exist_ok=True)
    corpus = build_corpus(0)
    train_ids = [encode(m) for m in corpus["train"]]
    val_ids = [encode(m) for m in corpus["val"]]
    real_ids = [encode(m) for m in corpus["test_real"]]
    ref_hist = interval_hist(corpus["train"])
    print(f"corpus: {len(corpus['train'])} train ({corpus['n_real_train']} from public-domain tunes), "
          f"{len(corpus['val'])} val, {len(corpus['test_real'])} held-out real; vocab={len(VOCAB)}")
    ref_val = evaluate_set(corpus["val"], [True] * len(corpus["val"]), corpus["train"], ref_hist)
    bg = Bigram(train_ids)
    res = {"corpus": {"train": len(corpus["train"]), "real_in_train": corpus["n_real_train"],
                      "val": len(corpus["val"]), "heldout_real": len(corpus["test_real"]), "vocab": len(VOCAB)},
           "perplexity": {"uniform": len(VOCAB) - 3, "bigram_val": bg.perplexity(val_ids),
                          "bigram_heldout_real": bg.perplexity(real_ids)},
           "reference_synthetic_val_set": ref_val, "per_seed": {}, "models": {}}
    N = a.n_eval
    sets = defaultdict(list)       # method -> list of metric dicts over seeds
    hists, ppl = {}, {"val": [], "real": []}
    best_model = None
    for seed in a.seeds:
        print(f"== training LSTM, seed {seed}")
        model, hist = train_lstm(corpus, seed)
        hists[seed] = hist
        print(f"== training LSTM + beat-position input (ablation), seed {seed}")
        model_p, _ = train_lstm(corpus, seed, verbose=False, use_pos=True)
        pvp, prp = lstm_perplexity(model_p, val_ids), lstm_perplexity(model_p, real_ids)
        ppl.setdefault("val_pos", []).append(pvp); ppl.setdefault("real_pos", []).append(prp)
        print(f"  seed {seed} (+beat-pos): val ppl {pvp:.2f}, held-out real-tune ppl {prp:.2f}")
        rngp = np.random.default_rng(2000 + seed)
        for T in (0.8, 1.0):
            out = [gen_lstm(model_p, rngp, T) for _ in range(N)]
            sets[f"LSTM+beat T={T}"].append(evaluate_set([o[0] for o in out], [o[1] for o in out], corpus["train"], ref_hist))
            if T == 1.0 and seed == a.seeds[0]:
                samples_pos = out; best_model_p = model_p
        pv, pr = lstm_perplexity(model, val_ids), lstm_perplexity(model, real_ids)
        ppl["val"].append(pv); ppl["real"].append(pr)
        print(f"  seed {seed}: val ppl {pv:.2f}, held-out real-tune ppl {pr:.2f}, epochs {len(hist)}")
        rng = np.random.default_rng(1000 + seed)
        for name, fn in [("LSTM T=0.8", lambda: gen_lstm(model, rng, 0.8)),
                         ("LSTM T=1.0", lambda: gen_lstm(model, rng, 1.0)),
                         ("LSTM T=1.3", lambda: gen_lstm(model, rng, 1.3)),
                         ("Bigram T=1.0", lambda: gen_bigram(bg, rng, 1.0)),
                         ("Random", lambda: gen_random(rng))]:
            if name in ("Bigram T=1.0", "Random") and seed != a.seeds[0]:
                continue   # baselines are not seed-trained; evaluate once
            out = [fn() for _ in range(N)]
            sets[name].append(evaluate_set([o[0] for o in out], [o[1] for o in out], corpus["train"], ref_hist))
            if name == "LSTM T=1.0" and seed == a.seeds[0]:
                best_model = model
                samples = out
    res["perplexity"]["lstm_val_mean"] = float(np.mean(ppl["val"])); res["perplexity"]["lstm_val_sd"] = float(np.std(ppl["val"]))
    res["perplexity"]["lstm_heldout_real_mean"] = float(np.mean(ppl["real"])); res["perplexity"]["lstm_heldout_real_sd"] = float(np.std(ppl["real"]))
    res["perplexity"]["lstm_val_per_seed"] = ppl["val"]
    res["perplexity"]["lstm_beat_val_mean"] = float(np.mean(ppl["val_pos"])); res["perplexity"]["lstm_beat_val_sd"] = float(np.std(ppl["val_pos"]))
    res["perplexity"]["lstm_beat_heldout_real_mean"] = float(np.mean(ppl["real_pos"])); res["perplexity"]["lstm_beat_heldout_real_sd"] = float(np.std(ppl["real_pos"]))
    res["metrics"] = {k: {m: [float(np.mean([d[m] for d in v])), float(np.std([d[m] for d in v]))] for m in v[0]} for k, v in sets.items()}
    res["n_melodies_per_method_per_seed"] = N
    res["seeds"] = a.seeds
    res["curves"] = {str(s): h for s, h in hists.items()}
    json.dump(res, open(os.path.join(RESULTS, "metrics.json"), "w"), indent=1)
    torch.save({"state": best_model.state_dict(), "use_pos": False}, os.path.join(HERE, "melody_lstm.pth"))
    torch.save({"state": best_model_p.state_dict(), "use_pos": True}, os.path.join(HERE, "melody_lstm_beat.pth"))
    # samples for the report / demo
    sd = os.path.join(RESULTS, "samples"); os.makedirs(sd, exist_ok=True)
    k = 0
    for notes, ended in samples:
        if ended and len(notes) >= 16 and k < 4:
            k += 1
            write_midi(notes, f"{sd}/lstm_sample{k}.mid"); write_wav(notes, f"{sd}/lstm_sample{k}.wav")
            piano_roll(notes, f"{sd}/lstm_sample{k}.png", f"LSTM sample {k}: {describe(notes)}")
            json.dump([list(n) for n in notes], open(f"{sd}/lstm_sample{k}.json", "w"))
    for notes, ended in samples_pos:
        if ended and len(notes) >= 16:
            write_midi(notes, f"{sd}/lstm_beat_sample.mid"); write_wav(notes, f"{sd}/lstm_beat_sample.wav")
            piano_roll(notes, f"{sd}/lstm_beat_sample.png", f"LSTM+beat-position sample: {describe(notes)}")
            break
    rng = np.random.default_rng(7)
    rn, _ = gen_random(rng); write_midi(rn, f"{sd}/random_baseline.mid"); piano_roll(rn, f"{sd}/random_baseline.png", f"Random baseline: {describe(rn)}")
    bn, _ = gen_bigram(bg, rng); write_midi(bn, f"{sd}/bigram_baseline.mid"); piano_roll(bn, f"{sd}/bigram_baseline.png", f"Bigram baseline: {describe(bn)}")
    print_summary(res)


def print_summary(res):
    print("\nPerplexity:", {k: round(v, 2) for k, v in res["perplexity"].items() if not isinstance(v, list)})
    keys = ["in_scale_fraction", "strictly_in_key_(>=97%)", "final_note_is_tonic", "stepwise_motion", "interval_hist_L1_vs_train",
            "6gram_seen_in_train", "ends_with_EOS", "complete_bars", "exactly_8_bars", "motif_repetition"]
    print(f"{'method':14s}" + "".join(f"{k[:14]:>16s}" for k in keys))
    ref = res["reference_synthetic_val_set"]
    print(f"{'train-like ref':14s}" + "".join(f"{ref[k]:16.3f}" for k in keys))
    for m, d in res["metrics"].items():
        print(f"{m:14s}" + "".join(f"{d[k][0]:16.3f}" for k in keys))


def cmd_train(a):
    """Train/save one model quickly (seed 0 reproduces the model used in the experiment)."""
    corpus = build_corpus(0)
    model, _ = train_lstm(corpus, a.seed, use_pos=(a.model == "beat"), verbose=False)
    name = "melody_lstm_beat.pth" if a.model == "beat" else "melody_lstm.pth"
    torch.save({"state": model.state_dict(), "use_pos": a.model == "beat"}, os.path.join(HERE, name))
    print("saved", name, "val perplexity", round(lstm_perplexity(model, [encode(m) for m in corpus["val"]]), 2))


def cmd_generate(a):
    ck = os.path.join(HERE, "melody_lstm_beat.pth" if a.model == "beat" else "melody_lstm.pth")
    if not os.path.exists(ck):
        raise SystemExit("No saved model - run `python melody_lstm.py train --model beat` (or `experiment`) first.")
    d = torch.load(ck)
    model = MelodyLSTM(use_pos=d.get("use_pos", False)); model.load_state_dict(d["state"])
    prime = [(int(x.split(":")[0]), int(x.split(":")[1])) for x in a.prime.split(",")] if a.prime else None
    rng = np.random.default_rng(a.seed)
    os.makedirs(a.out, exist_ok=True)
    for i in range(1, a.n + 1):
        notes, ended = gen_lstm(model, rng, a.temperature, prime)
        stem = f"{a.out}/melody{i}"
        write_midi(notes, stem + ".mid"); write_wav(notes, stem + ".wav"); piano_roll(notes, stem + ".png", describe(notes))
        print(f"melody {i}: {describe(notes)}; ended properly={ended}; -> {stem}.mid/.wav/.png")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("experiment"); e.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2]); e.add_argument("--n-eval", type=int, default=200)
    e.set_defaults(fn=cmd_experiment)
    t = sub.add_parser("train"); t.add_argument("--model", choices=["beat", "base"], default="beat"); t.add_argument("--seed", type=int, default=0)
    t.set_defaults(fn=cmd_train)
    g = sub.add_parser("generate"); g.add_argument("--n", type=int, default=3); g.add_argument("--temperature", type=float, default=1.0)
    g.add_argument("--model", choices=["beat", "base"], default="beat"); g.add_argument("--prime", default=""); g.add_argument("--seed", type=int, default=42); g.add_argument("--out", default=os.path.join(HERE, "output"))
    g.set_defaults(fn=cmd_generate)
    args = ap.parse_args(); args.fn(args)
