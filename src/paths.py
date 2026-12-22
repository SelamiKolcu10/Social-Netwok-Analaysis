"""Ortak yollar ve veri yükleme. SAHİBİ: ortak (değiştirmeden önce gruba sor)."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUTPUTS = ROOT / "outputs"


def data_dir() -> Path:
    """Gerçek veri hazırsa processed/, değilse sample/ kullanılır."""
    p = DATA / "processed"
    return p if (p / "transfers_clean.csv").exists() else DATA / "sample"


def load_inputs() -> tuple[pd.DataFrame, pd.DataFrame]:
    d = data_dir()
    return pd.read_csv(d / "transfers_clean.csv"), pd.read_csv(d / "clubs.csv")


def load_values() -> pd.DataFrame | None:
    """Kadro değerleri (club, squad_value M€). Sadece gerçek veride var."""
    p = data_dir() / "club_values.csv"
    return pd.read_csv(p) if p.exists() else None
