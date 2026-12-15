# Hoja de referencia de ecuaciones

Resumen de las fórmulas que usa el simulador. Para las explicaciones y el porqué de cada una, consulta [`theory.es.md`](theory.es.md).

> 🇬🇧 Versión en inglés: [`equations.md`](equations.md).

**Notación:** `M` = tamaño de la constelación · `k = log₂M` = bits por símbolo · `γ̄` = Eb/N0 medio (en lineal) · `Es` = energía por símbolo · `Eb` = energía por bit · `N0` = densidad espectral de ruido.

---

## 1. Modelos de canal

| Canal | Ecuación |
|-------|----------|
| AWGN | `r = s + n` |
| Rayleigh plano | `r = h·s + w`, con `h ~ CN(0,1)` |

Ecualización *zero-forcing* con CSI perfecta:

```
ŝ = r / h = s + w/h
```

---

## 2. Definiciones de SNR

```
SNR_símbolo = Es/N0
SNR_bit     = Eb/N0 = Es / (N0·k)

Es/N0 = Eb/N0 · k
Es/N0 [dB] = Eb/N0 [dB] + 10·log10(k)
Eb/N0 [dB] = Es/N0 [dB] − 10·log10(k)
```

| Modulación | k | Es/N0 − Eb/N0 |
|------------|---|---------------|
| BPSK       | 1 | 0 dB          |
| QPSK       | 2 | 3,01 dB       |
| 16-QAM     | 4 | 6,02 dB       |
| 64-QAM     | 6 | 7,78 dB       |
| 256-QAM    | 8 | 9,03 dB       |

> En el código, `awgn` y `rayleigh_channel` reciben **Es/N0**, mientras que las curvas teóricas de `metrics/ber.py` están en **Eb/N0**.

---

## 3. Potencia de ruido en AWGN

```
σ² = P_señal / SNR_lineal
σ² = P_señal / 10^(SNR_dB / 10)
```

Para ruido complejo, la potencia se reparte entre I y Q:

```
n = (σ/√2) · (nI + j·nQ),        nI, nQ ~ N(0, 1)
```

---

## 4. Función Q

```
Q(x) = (1/√(2π)) ∫ₓ^∞ e^(−t²/2) dt = ½ · erfc(x/√2)
```

---

## 5. BER teórica en AWGN

| Esquema | BER |
|---------|-----|
| BPSK    | `Q(√(2·Eb/N0))` |
| QPSK    | `Q(√(2·Eb/N0))` |
| 16-QAM  | `(3/4) · Q(√(4/5 · Eb/N0))` (aprox.) |
| 64-QAM  | `(7/12) · Q(√(2/7 · Eb/N0))` (aprox.) |
| M-QAM   | `(4/k)·(1 − 1/√M)·Q(√(3·k·Eb/N0 / (M−1)))` (aprox., con Gray) |

Las fórmulas de 16-QAM y 64-QAM son casos particulares de la fórmula general de M-QAM.

---

## 6. BER teórica en Rayleigh plano (CSI perfecta)

Resultado auxiliar, con `γ = |h|²·Eb/N0` exponencial de media `γ̄`:

```
E[ Q(√(c·γ)) ] = ½ · ( 1 − √( c·γ̄ / (2 + c·γ̄) ) )
```

| Esquema | BER |
|---------|-----|
| BPSK    | `½·(1 − √(γ̄/(1+γ̄)))`  ≈ `1/(4·γ̄)` si `γ̄ ≫ 1` |
| QPSK    | igual que BPSK, por bit |
| M-QAM   | `(4/k)·(1 − 1/√M)·½·(1 − √(c·γ̄/(2 + c·γ̄)))`, con `c = 3·k/(M−1)` (aprox.) |

Comparación para BPSK a BER = 10⁻³: unos 7 dB en AWGN y unos 24 dB en Rayleigh, es decir, **≈ 17 dB de pérdida** por desvanecimiento.

---

## 7. Distribución del canal Rayleigh

```
h = (hI + j·hQ)/√2,         hI, hQ ~ N(0,1)

|h|   ~ Rayleigh:     f(a) = 2a·e^(−a²),    a ≥ 0
|h|²  ~ Exponencial:  f(x) = e^(−x),        x ≥ 0
E[|h|²] = 1
```

Probabilidad de que la potencia caiga por debajo de `x` veces la media:

```
P(|h|² < x) = 1 − e^(−x)
```

**Probabilidad de corte (*outage*)**, es decir, de que la SNR instantánea caiga por debajo de un umbral `γ_th`:

```
P_out = P(γ < γ_th) = 1 − e^(−γ_th / γ̄)
```

**Diversidad.** Con `L` ramas independientes y combinación MRC, a SNR alta:

```
Pb ∝ γ̄^(−L)
```

---

## 8. Normalización de M-QAM cuadrada

Con niveles de amplitud en cada eje de `±1, ±3, …, ±(√M − 1)` (distancia mínima `d_min = 2`):

```
E_avg = 2·(M − 1) / 3           (sin normalizar)
E_avg = (M − 1)·d_min² / 6      (en función de la distancia mínima)

símbolo normalizado = símbolo / √E_avg      →  energía media = 1
```

Para 16-QAM, `E_avg = 10`. Para 64-QAM, `E_avg = 42`.

---

## 9. Eficiencia espectral

```
η = log₂(M)        [bits por símbolo]
```

| Esquema | M | η |
|---------|---|---|
| BPSK    | 2 | 1 |
| QPSK    | 4 | 2 |
| 8-PSK   | 8 | 3 |
| 16-QAM  | 16 | 4 |
| 64-QAM  | 64 | 6 |
| 256-QAM | 256 | 8 |

---

## 10. BER empírica (Monte Carlo)

```
BER = (número de bits erróneos) / (número total de bits) = mean(tx_bits ≠ rx_bits)
```

Para que la estimación sea fiable hacen falta del orden de 100 errores observados, es decir, unos `100 / BER` bits en total.
