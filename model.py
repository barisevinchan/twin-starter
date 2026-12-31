import numpy as np


def ozellikler(d, oran):
    aci = 2 * np.pi * d[:, 0] / 52
    harcama = d[:, 1:4] / 10000
    for t in range(1, len(d)):
        harcama[t] = harcama[t] + oran * harcama[t-1]
    return np.column_stack([np.ones(len(d)), np.sin(aci), np.cos(aci), np.log1p(harcama)])


def tahmin(train, future, oran):
    hepsi = np.vstack([train[:, :4], future[:, :4]])
    x = ozellikler(hepsi, oran)
    n = len(train)
    katsayi = np.linalg.lstsq(x[:n], train[:, 4], rcond=None)[0]
    return x[n:] @ katsayi


def predict(train, future):
    ogren = train[:-13]
    dene = train[-13:]
    en_iyi_oran = 0.0
    en_az_hata = np.inf
    for oran in np.arange(0, 0.99, 0.01):
        sonuc = tahmin(ogren, dene, oran)
        hata = np.mean(np.abs(sonuc - dene[:, 4]))
        if hata < en_az_hata:
            en_az_hata = hata
            en_iyi_oran = oran
    return tahmin(train, future, en_iyi_oran)