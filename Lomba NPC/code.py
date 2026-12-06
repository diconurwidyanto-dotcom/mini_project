import os
import random
import warnings
from dataclasses import dataclass
from pathlib import Path

import librosa
import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from scipy.optimize import minimize_scalar
from sklearn.metrics import classification_report, confusion_matrix, f1_score
from sklearn.model_selection import StratifiedKFold

import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import DataLoader, Dataset, WeightedRandomSampler
import torchvision.models as tvm

warnings.filterwarnings('ignore')
AUDIO_EXT = {".flac", ".wav", ".mp3", ".ogg"}

# ============================================================================
# 1. KONFIGURASI PATH & HYPER-PARAMETER (VERSI AKURAT)
# ============================================================================
@dataclass
class Cfg:
    train_dir: str = "d:/Kampus/Lain-Lain/Lomba/train/audio"
    train_csv: str | None = "d:/Kampus/Lain-Lain/Lomba/train/metadata.csv" 
    file_col: str = "file_id"
    label_col: str = "label"
    test_dir: str = "d:/Kampus/Lain-Lain/Lomba/test/audio"
    sample_sub: str | None = None
    unknown_dir: str | None = None
    work_dir: str = "."
    sr: int = 22050
    chunk_sec: float = 3.0
    max_audio_sec: float = 90.0
    max_chunks: int = 24
    n_fft: int = 1024
    hop: int = 256
    fmin: float = 300.0
    fmax: float = 10000.0
    unknown_label: str = "Unknown"
    unknown_fraction: float = 0.10
    n_pseudo_unknown: int = 60
    n_splits: int = 5
    seed: int = 42
    n_jobs: int = -1

CFG = Cfg()

# --- HYPER-PARAMETER REVISI ---
BACKBONE = "mobilenet_v2"
UNFREEZE_LAST = 5             # REVISI 1: Dibuka lebih dalam agar paham Cendrawasih
EPOCHS = 25                   # REVISI 1: Waktu belajar diperpanjang
BATCH = 32
LR_HEAD, LR_BACKBONE = 1e-3, 1e-4
GAMMA = 2.0
N_MELS = 128
NUM_WORKERS = 0               # Wajib 0 untuk Windows
DEV = torch.device("cuda" if torch.cuda.is_available() else "cpu")

def seed_everything(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    os.environ["PYTHONHASHSEED"] = str(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)

# ============================================================================
# 2. FUNGSI UTILITAS BERSAMA
# ============================================================================
def list_audio(folder: str) -> list[str]:
    return sorted(str(p) for p in Path(folder).rglob("*") if p.suffix.lower() in AUDIO_EXT)

def build_train_index(cfg: Cfg) -> pd.DataFrame:
    df = pd.read_csv(cfg.train_csv)[[cfg.file_col, cfg.label_col]].copy()
    df.columns = ["file", "label"]
    def resolve(f: str) -> str:
        p = Path(cfg.train_dir) / str(f)
        if p.exists(): return str(p)
        for ext in AUDIO_EXT:
            if p.with_suffix(ext).exists(): return str(p.with_suffix(ext))
        return str(p)
    df["path"] = df["file"].map(resolve)
    df = df[df["path"].map(os.path.exists)].reset_index(drop=True)
    return df

def load_audio(path: str, cfg: Cfg) -> np.ndarray | None:
    try:
        y, _ = librosa.load(path, sr=cfg.sr, mono=True, duration=cfg.max_audio_sec)
    except Exception:
        return None
    y = np.nan_to_num(y.astype(np.float32))
    peak = float(np.max(np.abs(y))) if y.size else 0.0
    if y.size < int(0.5 * cfg.sr) or peak < 1e-6: return None
    return y / peak

def chunk_audio(y: np.ndarray, cfg: Cfg, hop_sec: float | None = None) -> np.ndarray:
    L = int(cfg.chunk_sec * cfg.sr)
    hop = max(1, int((hop_sec or cfg.chunk_sec) * cfg.sr))
    if len(y) < L: y = np.tile(y, int(np.ceil(L / len(y))))[:L]
    starts = list(range(0, len(y) - L + 1, hop))
    if starts[-1] + L < len(y): starts.append(len(y) - L)
    chunks = np.stack([y[s:s + L] for s in starts])
    if len(chunks) > cfg.max_chunks:
        rms = np.sqrt((chunks ** 2).mean(1))
        keep = np.sort(np.argsort(rms)[-cfg.max_chunks:])
        chunks = chunks[keep]
    return chunks

def class_hops(labels: pd.Series, cfg: Cfg) -> dict[str, float]:
    counts = labels.value_counts()
    ratio = (counts / counts.max()).clip(lower=0.25, upper=1.0)
    return {c: cfg.chunk_sec * float(r) for c, r in ratio.items()}

def _worker(path: str, hop_sec: float, cfg: Cfg, fn):
    y = load_audio(path, cfg)
    if y is None: return None
    return np.stack([fn(c, cfg) for c in chunk_audio(y, cfg, hop_sec)])

def featurize_files(paths, hops, cfg: Cfg, fn):
    res = Parallel(n_jobs=cfg.n_jobs)(delayed(_worker)(p, h, cfg, fn) for p, h in zip(paths, hops))
    xs, idx = [], []
    for i, r in enumerate(res):
        if r is None: continue
        xs.append(r)
        idx += [i] * len(r)
    return np.concatenate(xs) if xs else None, np.asarray(idx)

def featurize_waveforms(waves, cfg: Cfg, fn):
    xs, idx = [], []
    for i, y in enumerate(waves):
        ch = chunk_audio(y, cfg)
        xs.append(np.stack([fn(c, cfg) for c in ch]))
        idx += [i] * len(ch)
    return np.concatenate(xs) if xs else None, np.asarray(idx)

def drop_failed(df: pd.DataFrame, idx: np.ndarray):
    ok = np.zeros(len(df), bool)
    ok[np.unique(idx)] = True
    remap = -np.ones(len(df), int)
    remap[ok] = np.arange(ok.sum())
    return df[ok].reset_index(drop=True), remap[idx]

def synth_noise_clips(n: int, cfg: Cfg, seconds: float = 6.0) -> list[np.ndarray]:
    rng = np.random.default_rng(cfg.seed)
    L = int(seconds * cfg.sr)
    f = np.fft.rfftfreq(L, 1 / cfg.sr)
    f[0] = f[1]
    out = []
    for i in range(n):
        spec = np.fft.rfft(rng.standard_normal(L))
        kind = i % 5
        if kind in (1, 3): spec = spec / f ** 0.5
        elif kind == 2: spec = spec / f
        elif kind == 4: spec = spec / f ** 0.25
        if kind in (3, 4):
            lo, hi = rng.uniform(200, 2500), rng.uniform(3500, 9500)
            spec[(f < lo) | (f > hi)] = 0
        y = np.fft.irfft(spec, n=L).astype(np.float32)
        t = np.arange(L) / cfg.sr
        y *= 1 + 0.8 * np.sin(2 * np.pi * rng.uniform(0.1, 3.0) * t + rng.uniform(0, 6.28))
        out.append(y / (np.abs(y).max() + 1e-9))
    return out

# --- REVISI 2: AGREGASI MAX (Nilai Tertinggi) ---
def aggregate_by_file(P_chunk: np.ndarray, file_idx: np.ndarray, n_files: int) -> np.ndarray:
    out = np.zeros((n_files, P_chunk.shape[1]))
    # np.maximum.at mengambil probabilitas paling yakin dari seluruh potongan audio (Bukan Rata-rata)
    np.maximum.at(out, file_idx, P_chunk)
    return out

def pick_threshold(P_known, y_known, P_unk, cfg: Cfg):
    K = P_known.shape[1]
    if P_unk is None or len(P_unk) == 0: return 0.0, float("nan")
    u = cfg.unknown_fraction
    w_unk = (u / (1 - u)) * len(P_known) / len(P_unk)
    y_true = np.r_[y_known, np.full(len(P_unk), K)]
    sw = np.r_[np.ones(len(P_known)), np.full(len(P_unk), w_unk)]
    P = np.vstack([P_known, P_unk])
    conf, pred0 = P.max(1), P.argmax(1)
    best_s, best_t = -1.0, 0.0
    for t in np.linspace(0.15, 0.95, 81):
        pred = np.where(conf >= t, pred0, K)
        s = f1_score(y_true, pred, labels=list(range(K + 1)), average="macro", sample_weight=sw, zero_division=0)
        if s > best_s + 1e-9: best_s, best_t = s, float(t)
    return best_t, best_s

def predict_labels(P_files, class_names, tau, cfg: Cfg) -> np.ndarray:
    names = np.array(list(class_names) + [cfg.unknown_label], dtype=object)
    pred = np.where(P_files.max(1) >= tau, P_files.argmax(1), len(class_names))
    return names[pred]

# ============================================================================
# 3. DL DATASET & AUGMENTASI
# ============================================================================
def pcen_image(y: np.ndarray, cfg: Cfg) -> np.ndarray:
    S = np.abs(librosa.stft(y, n_fft=cfg.n_fft, hop_length=cfg.hop))
    mel = librosa.feature.melspectrogram(S=S, sr=cfg.sr, n_mels=N_MELS, fmin=cfg.fmin, fmax=cfg.fmax)
    pcen = librosa.pcen(mel * (2 ** 31), sr=cfg.sr, hop_length=cfg.hop)
    return np.nan_to_num(pcen).astype(np.float16)

def _std(t: torch.Tensor) -> torch.Tensor:
    return (t - t.mean()) / (t.std() + 1e-6)

def to_image(x: torch.Tensor) -> torch.Tensor:
    x = _std(x)
    dt = F.pad(x[:, 1:] - x[:, :-1], (1, 0))
    df = F.pad(x[1:, :] - x[:-1, :], (0, 0, 1, 0))
    return torch.stack([x, _std(dt), _std(df)])

def augment(x: torch.Tensor) -> torch.Tensor:
    Fq, T = x.shape
    x = torch.roll(x, int(torch.randint(0, T, (1,))), dims=1)
    x = torch.roll(x, int(torch.randint(-3, 4, (1,))), dims=0)
    fill = x.mean()
    for _ in range(2):
        w = int(torch.randint(0, 13, (1,)))
        f0 = int(torch.randint(0, max(1, Fq - w), (1,)))
        x[f0:f0 + w] = fill
    for _ in range(2):
        w = int(torch.randint(0, 26, (1,)))
        t0 = int(torch.randint(0, max(1, T - w), (1,)))
        x[:, t0:t0 + w] = fill
    return x + 0.1 * x.std() * torch.randn_like(x)

class SpecDS(Dataset):
    def __init__(self, X, y=None, train=False):
        self.X, self.y, self.train = X, y, train
    def __len__(self):
        return len(self.X)
    def __getitem__(self, i):
        x = torch.from_numpy(self.X[i].astype(np.float32))
        if self.train: x = augment(x)
        img = to_image(x)
        return (img, int(self.y[i])) if self.y is not None else img

# ============================================================================
# 4. MODEL BACKBONE (MobileNetV2) & FOCAL LOSS
# ============================================================================
def build_model(K: int) -> nn.Module:
    m = tvm.mobilenet_v2(weights=tvm.MobileNet_V2_Weights.IMAGENET1K_V1)
    m.classifier = nn.Sequential(nn.Dropout(0.3), nn.Linear(1280, K))
    head, blocks = m.classifier, list(m.features)

    for p in m.parameters(): p.requires_grad = False
    for b in blocks[-UNFREEZE_LAST:]:
        for p in b.parameters(): p.requires_grad = True
    for p in head.parameters(): p.requires_grad = True
    return m

def set_train_mode(model: nn.Module):
    model.train()
    for mod in model.modules():
        if isinstance(mod, nn.modules.batchnorm._BatchNorm) and not any(p.requires_grad for p in mod.parameters()):
            mod.eval()

class FocalLoss(nn.Module):
    def __init__(self, gamma: float = 2.0):
        super().__init__()
        self.gamma = gamma
    def forward(self, logits, target):
        ce = F.cross_entropy(logits, target, reduction="none")
        pt = torch.exp(-ce)
        return ((1 - pt) ** self.gamma * ce).mean()

@torch.no_grad()
def predict_logits(model, X, bs: int = 64) -> np.ndarray:
    model.eval()
    dl = DataLoader(SpecDS(X), batch_size=bs, shuffle=False, num_workers=0)
    out = []
    for xb in dl:
        if DEV.type == "cuda":
            with torch.autocast(device_type="cuda"):
                out.append(model(xb.to(DEV)).float().cpu().numpy())
        else:
            out.append(model(xb.to(DEV)).float().cpu().numpy())
    return np.concatenate(out)

def train_fold(Xtr, ytr, K: int, seed: int) -> nn.Module:
    torch.manual_seed(seed)
    model = build_model(K).to(DEV)
    
    cnt = np.bincount(ytr, minlength=K).astype(float)
    w = (1.0 / np.maximum(cnt, 1) ** 0.5)[ytr]
    sampler = WeightedRandomSampler(torch.as_tensor(w, dtype=torch.double), num_samples=len(ytr), replacement=True)
    dl = DataLoader(SpecDS(Xtr, ytr, train=True), batch_size=BATCH, sampler=sampler, num_workers=NUM_WORKERS, drop_last=len(ytr) > BATCH)

    head_params = [p for n, p in model.named_parameters() if p.requires_grad and (n.startswith("classifier") or n.startswith("fc"))]
    head_ids = {id(p) for p in head_params}
    bb_params = [p for p in model.parameters() if p.requires_grad and id(p) not in head_ids]
    
    groups = [{"params": head_params, "lr": LR_HEAD}]
    if bb_params: groups.append({"params": bb_params, "lr": LR_BACKBONE})
        
    opt = torch.optim.AdamW(groups, weight_decay=1e-2)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=EPOCHS * len(dl))
    crit = FocalLoss(GAMMA)
    scaler = torch.amp.GradScaler(enabled=DEV.type == "cuda")

    for ep in range(EPOCHS):
        set_train_mode(model)
        tot = 0.0
        for xb, yb in dl:
            xb, yb = xb.to(DEV), yb.to(DEV)
            opt.zero_grad(set_to_none=True)
            
            if DEV.type == "cuda":
                with torch.autocast(device_type="cuda"):
                    loss = crit(model(xb).float(), yb)
            else:
                loss = crit(model(xb).float(), yb)
                
            scaler.scale(loss).backward()
            scaler.unscale_(opt)
            nn.utils.clip_grad_norm_(model.parameters(), 5.0)
            scaler.step(opt)
            scaler.update()
            sched.step()
            tot += loss.item()
            
        if ep % 5 == 0 or ep == EPOCHS - 1:
            print(f"   epoch {ep + 1:02d}/{EPOCHS} loss={tot / len(dl):.4f}")
            
    return model

def softmax_np(z: np.ndarray, T: float = 1.0) -> np.ndarray:
    z = z / T
    z = z - z.max(1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(1, keepdims=True)

def fit_temperature(logits: np.ndarray, y: np.ndarray) -> float:
    def nll(logT):
        p = softmax_np(logits, float(np.exp(logT)))
        return -np.log(p[np.arange(len(y)), y] + 1e-12).mean()
    return float(np.exp(minimize_scalar(nll, bounds=(-2, 3), method="bounded").x))

# ============================================================================
# 5. EKSEKUSI (MAIN)
# ============================================================================
seed_everything(CFG.seed)
print(f"Device yang digunakan: {DEV} | Backbone={BACKBONE} | Epochs={EPOCHS}")

df = build_train_index(CFG)
class_names = sorted(df["label"].unique())
cls2id = {c: i for i, c in enumerate(class_names)}
K = len(class_names)
print("\n1. Distribusi rekaman asli:\n", df["label"].value_counts().to_string())

hops_map = class_hops(df["label"], CFG)
X_tr, idx_tr = featurize_files(df["path"].tolist(), [hops_map[l] for l in df["label"]], CFG, pcen_image)
df, idx_tr = drop_failed(df, idx_tr)
y_files = df["label"].map(cls2id).to_numpy()
y_chunk = y_files[idx_tr]
print(f"\n2. Selesai memotong audio menjadi citra! Chunk train: {X_tr.shape} (dari {len(df)} rekaman)")

X_unk, idx_unk = featurize_waveforms(synth_noise_clips(CFG.n_pseudo_unknown, CFG), CFG, pcen_image)
n_unk = int(idx_unk.max()) + 1
test_files = list_audio(CFG.test_dir)
X_te, idx_te = featurize_files(test_files, [CFG.chunk_sec] * len(test_files), CFG, pcen_image)

n_splits = max(2, min(CFG.n_splits, int(np.bincount(y_files).min())))
skf = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=CFG.seed)
L_oof = np.zeros((len(X_tr), K))
L_unk, L_te = [], []

print("\n3. Mulai Melatih Deep Learning Model (Cross-Validation)...")
for fold, (tr_f, va_f) in enumerate(skf.split(np.zeros(len(y_files)), y_files)):
    tr_mask, va_mask = np.isin(idx_tr, tr_f), np.isin(idx_tr, va_f)
    print(f"\n=== Fold {fold + 1}/{n_splits} | train={tr_mask.sum()} val={va_mask.sum()} ===")
    
    model = train_fold(X_tr[tr_mask], y_chunk[tr_mask], K, CFG.seed + fold)
    L_oof[va_mask] = predict_logits(model, X_tr[va_mask])
    L_unk.append(predict_logits(model, X_unk))
    L_te.append(predict_logits(model, X_te))
    
    del model
    if DEV.type == "cuda":
        torch.cuda.empty_cache()

T = fit_temperature(L_oof, y_chunk)
print(f"\n4. Temperature Scaling untuk Threshold: T={T:.3f}")

P_oof = aggregate_by_file(softmax_np(L_oof, T), idx_tr, len(df))
P_unk = aggregate_by_file(np.mean([softmax_np(l, T) for l in L_unk], 0), idx_unk, n_unk)
P_te = aggregate_by_file(np.mean([softmax_np(l, T) for l in L_te], 0), idx_te, len(test_files))

_, s = pick_threshold(P_oof, y_files, P_unk, CFG)

# --- REVISI 3: OVERRIDE THRESHOLD PAKSA ---
tau = 0.35
print(f"   => KOREKSI MANUAL: Threshold diturunkan paksa menjadi {tau}")

labels = predict_labels(P_te, class_names, tau, CFG)

sub = pd.DataFrame({"file_id": [Path(f).stem for f in test_files], "label": labels})
sub.to_csv("submission_claude_opsi2_deep_final.csv", index=False)

print("\n✅ SELESAI! Hasil akhir (submission_claude_opsi2_deep_final.csv):")
print(sub["label"].value_counts().to_string())