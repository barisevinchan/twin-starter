"""Faz 3 sınavı: görmediğin 40 şirketin son 13 haftasını tahmin et.

    python forecast.py                  # her seferinde yeni şirketler
    python forecast.py --model benim.py

Model dosyası tek fonksiyon tanımlar: predict(train, future) -> 13 gelir tahmini
train: hafta, search, social, email, gelir (91 satır) · future: hafta, search, social, email (13 satır)
"""
import argparse, importlib.util, secrets
import numpy as np
from arena import Company


def features(d):
    angle = 2 * np.pi * d[:, 0] / 52
    return np.column_stack([np.ones(len(d)), np.sin(angle), np.cos(angle), d[:, 1:4] / 1e4])


def simple_regression(train, future):
    coef = np.linalg.lstsq(features(train), train[:, 4], rcond=None)[0]
    return features(future) @ coef


def evaluate(predict, seed, companies=40):
    mine, base = [], []
    for child in np.random.SeedSequence(seed).spawn(companies):
        d = Company(np.random.default_rng(child)).history
        train, future, actual = d[:91], d[91:, :4], d[91:, 4]
        guess = np.asarray(predict(train.copy(), future.copy()), float)
        if guess.shape != (13,) or not np.isfinite(guess).all():
            raise ValueError("predict 13 sonlu sayı döndürmeli")
        mine.append(np.abs(guess - actual).mean())
        base.append(np.abs(simple_regression(train, future) - actual).mean())
    return np.mean(mine), np.mean(base)


if __name__ == "__main__":
    args = argparse.ArgumentParser()
    args.add_argument("--model", default="model.py")
    args.add_argument("--seed", type=int)
    args = args.parse_args()
    seed = args.seed if args.seed is not None else secrets.randbelow(2**32)
    spec = importlib.util.spec_from_file_location("model", args.model)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    mine, base = evaluate(module.predict, seed)
    print(f"seed={seed} · ortalama hata {mine:,.0f} · basit regresyon {base:,.0f} · kazanç {1 - mine / base:.0%}")
