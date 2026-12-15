# Teoría de la modulación digital y de los canales

Este documento explica los conceptos que hay detrás del simulador, en el mismo orden en que aparecen en el código: desde los bits hasta la medida de la tasa de error. Al final (sección 7) se desarrolla el canal Rayleigh y se relaciona con los módulos del repositorio.

Hoja de fórmulas: [`equations.md`](equations.md).

## Índice

1. [Modelo del sistema](#1-modelo-del-sistema)
2. [Canal AWGN](#2-canal-awgn)
3. [Relación señal a ruido: SNR, Es/N0 y Eb/N0](#3-relación-señal-a-ruido-snr-esn0-y-ebn0)
4. [Esquemas de modulación](#4-esquemas-de-modulación)
5. [La función Q y la probabilidad de error](#5-la-función-q-y-la-probabilidad-de-error)
6. [Eficiencia espectral](#6-eficiencia-espectral)
7. [Desvanecimiento Rayleigh](#7-desvanecimiento-rayleigh)
8. [Cómo se mide la BER: simulación Monte Carlo](#8-cómo-se-mide-la-ber-simulación-monte-carlo)
9. [Correspondencia entre teoría y código](#9-correspondencia-entre-teoría-y-código)
10. [Lecturas recomendadas](#10-lecturas-recomendadas)

---

## 1. Modelo del sistema

El simulador trabaja con el modelo estándar en **banda base discreta**. Esto significa que no se simula la portadora de radiofrecuencia: se trabaja directamente con las muestras complejas de la señal, una por símbolo.

```
b[n] ──► Modulador ──► s[n] ──► CANAL ──► r[n] ──► Detector ──► b̂[n]
                                  ▲
                      ruido (AWGN) y, opcionalmente, desvanecimiento
```

- `b[n]`: bits transmitidos (ceros y unos equiprobables).
- `s[n]`: símbolos complejos que salen del modulador. Un símbolo agrupa uno o varios bits.
- `r[n]`: señal recibida, ya afectada por el canal.
- `b̂[n]`: bits estimados por el detector.

Un símbolo complejo `s = I + jQ` tiene dos componentes: la **en fase (I)**, parte real, y la **en cuadratura (Q)**, parte imaginaria. Se pueden ver como dos portadoras desfasadas 90° que transportan información independiente.

La **BER** es la fracción de bits en que `b̂[n]` difiere de `b[n]`. Todo el proyecto gira en torno a calcularla, tanto por simulación como por fórmulas.

---

## 2. Canal AWGN

AWGN significa *Additive White Gaussian Noise*, ruido blanco gaussiano aditivo. Es el canal de referencia de las comunicaciones digitales, porque modela bien el ruido térmico de los equipos y permite obtener fórmulas exactas.

```
r = s + n
```

- **Aditivo:** el ruido se suma a la señal.
- **Blanco:** su densidad espectral de potencia es plana, `N0/2` W/Hz (bilateral). Muestras distintas del ruido son independientes.
- **Gaussiano:** cada muestra sigue una distribución normal de media cero.

Con señales complejas, el ruido se reparte a partes iguales entre I y Q:

```
n = nI + j·nQ        nI, nQ ~ N(0, σ²/2)        potencia total = σ²
```

En el código, `awgn()` calcula `σ²` a partir de la potencia **medida** de la señal y de la SNR pedida, de forma que sirve para cualquier modulación sin tener que ajustar nada.

---

## 3. Relación señal a ruido: SNR, Es/N0 y Eb/N0

Hay tres formas de medir «cuánto ruido hay», y confundirlas es el error más frecuente al comparar simulación con teoría.

| Magnitud | Significado |
|----------|-------------|
| **SNR** | Potencia de señal dividida por potencia de ruido. |
| **Es/N0** | Energía por **símbolo** dividida por la densidad espectral de ruido. |
| **Eb/N0** | Energía por **bit** dividida por la densidad espectral de ruido. |

Si cada símbolo lleva `k = log₂M` bits, la energía de un símbolo se reparte entre ellos:

```
Es/N0 = Eb/N0 · log₂(M)
Es/N0 [dB] = Eb/N0 [dB] + 10·log10(log₂M)
```

**¿Por qué se usa Eb/N0 en las gráficas?** Porque permite comparar justamente modulaciones que transmiten distinto número de bits por símbolo. A igual Eb/N0, cada bit recibe la misma energía sea cual sea la modulación.

**Qué espera cada función del repositorio:**

- `awgn(signal, snr_db)` y `rayleigh_channel(signal, snr_db)` esperan la SNR **por símbolo (Es/N0)**, con la señal normalizada a energía 1.
- Las fórmulas teóricas de `metrics/ber.py` están en función de **Eb/N0**.
- Para pasar de una a otra se usa `eb_n0_to_snr` (en `utils/snr_tools.py`): suma `10·log10(log₂M)`.

| Modulación | Bits por símbolo | Corrección Es/N0 − Eb/N0 |
|------------|------------------|--------------------------|
| BPSK       | 1                | 0 dB                     |
| QPSK       | 2                | 3,01 dB                  |
| 16-QAM     | 4                | 6,02 dB                  |
| 64-QAM     | 6                | 7,78 dB                  |

---

## 4. Esquemas de modulación

Modular es asignar a cada grupo de bits un punto de la **constelación**, un diagrama en el plano I-Q. En el receptor, el ruido desplaza el punto recibido, y el detector elige el punto de la constelación más probable.

Todas las constelaciones del repositorio se normalizan a **energía media 1 por símbolo**, para que la SNR tenga el mismo significado en todas.

### 4.1 BPSK: modulación binaria por desplazamiento de fase

Un bit por símbolo, con dos símbolos opuestos (antipodales):

```
0 → s = −1    (fase π)
1 → s = +1    (fase 0)
```

La frontera de decisión es el eje imaginario: si `Re{r} ≥ 0` se decide 1, y si no, 0. Es el esquema más robusto, pero el menos eficiente.

```
BER_BPSK = Q(√(2·Eb/N0))
```

### 4.2 QPSK: desplazamiento de fase en cuadratura

Dos bits por símbolo, con cuatro puntos en las diagonales y **código Gray**:

```
00 → +1+j      01 → −1+j
10 → +1−j      11 → −1−j        (todos divididos entre √2)
```

QPSK equivale a **dos BPSK independientes**, uno en el eje I y otro en el Q. Cada uno recibe la mitad de la energía del símbolo, pero cada símbolo lleva el doble de bits, de modo que la energía por bit es la misma que en BPSK. Por eso:

```
BER_QPSK = Q(√(2·Eb/N0))        (la misma que BPSK en función de Eb/N0)
```

QPSK duplica la eficiencia espectral de BPSK **sin penalización en BER** al compararlas en Eb/N0.

### 4.3 M-QAM: modulación de amplitud en cuadratura

Combina amplitud y fase. En QAM cuadrada (M = 4, 16, 64, 256…) los puntos forman una rejilla `√M × √M`:

- Cada símbolo lleva `log₂M` bits.
- Cada eje (I y Q) transporta `log₂(√M)` bits, con `√M` niveles de amplitud.
- Para 16-QAM los niveles de cada eje son −3, −1, +1, +3, y luego se normaliza.

**Normalización.** Con niveles espaciados de 2 en 2 (distancia mínima `d_min = 2`), la energía media es `E_avg = 2(M−1)/3`. Se divide cada punto entre `√E_avg` para que la energía media final sea 1. En general `E_avg = (M−1)·d_min² / 6`.

**Aproximación de la BER con Gray:**

```
BER ≈ (4/log₂M) · (1 − 1/√M) · Q( √( 3·log₂M·Eb/N0 / (M−1) ) )
```

Para 16-QAM esto queda `(3/4)·Q(√(4/5·Eb/N0))`.

### 4.4 Código Gray

En el código Gray, dos puntos vecinos de la constelación difieren **en un solo bit**. Es importante porque el error más probable es confundir un símbolo con su vecino más cercano. Con Gray, ese error cuesta un único bit equivocado, y no dos o más. Así la BER se aproxima a `(1/log₂M)` veces la probabilidad de error de símbolo, que es lo que usan las fórmulas anteriores.

En `qam.py`, el código Gray se aplica por separado en cada eje, con la función `n ^ (n >> 1)`.

### 4.5 Demodulación (decisión dura)

El detector decide, símbolo a símbolo, qué punto se transmitió. Es **decisión dura**: devuelve bits directamente, sin información de fiabilidad.

- **BPSK:** signo de la parte real.
- **QPSK:** signo de la parte real y de la imaginaria.
- **QAM:** punto de la constelación a **mínima distancia** euclídea del símbolo recibido. Con ruido gaussiano y símbolos equiprobables, es el detector óptimo (máxima verosimilitud).

---

## 5. La función Q y la probabilidad de error

Un error ocurre cuando el ruido empuja la muestra recibida al otro lado de una frontera de decisión. Como el ruido es gaussiano, esa probabilidad es el área de una **cola de la gaussiana**, y se expresa con la función Q:

```
Q(x) = (1/√(2π)) ∫ₓ^∞ e^(−t²/2) dt = ½ · erfc(x/√2)
```

`Q(x)` es la probabilidad de que una variable normal estándar supere `x`. Decrece muy rápido, aproximadamente como `e^(−x²/2)`. De ahí que en AWGN la BER caiga de forma **exponencial** al subir la SNR.

**Ejemplo con BPSK.** Se envía `+1`. Al receptor llega `1 + n`, con `n` real de varianza `N0/2`. Hay error si `n < −1`:

```
Pb = Q( 1 / √(N0/2) ) = Q( √(2/N0) ) = Q( √(2·Eb/N0) )     (con Eb = 1)
```

---

## 6. Eficiencia espectral

| Esquema | M   | bits/símbolo | Ancho de banda relativo | Robustez   |
|---------|-----|--------------|-------------------------|------------|
| BPSK    | 2   | 1            | 1×                      | Muy alta   |
| QPSK    | 4   | 2            | ½                       | Alta       |
| 8-PSK   | 8   | 3            | ⅓                       | Media      |
| 16-QAM  | 16  | 4            | ¼                       | Media-baja |
| 64-QAM  | 64  | 6            | ⅙                       | Baja       |
| 256-QAM | 256 | 8            | ⅛                       | Muy baja   |

La eficiencia espectral es `η = log₂M` bits por símbolo (por segundo y por hercio, con filtrado ideal). El «ancho de banda relativo» es el que hace falta para una misma tasa de bits, tomando BPSK como referencia.

**El compromiso de fondo:** una modulación de orden alto transmite más bits en el mismo ancho de banda, pero sus puntos están más juntos, y necesita más Eb/N0 para alcanzar la misma BER. Los sistemas reales (LTE, 5G, Wi-Fi) eligen la modulación según la calidad del enlace en cada momento: 256-QAM con señal muy buena, QPSK o BPSK cuando es mala.

---

## 7. Desvanecimiento Rayleigh

### 7.1 Origen físico

En un entorno real, la señal llega al receptor por muchos caminos (multicamino): rebota en edificios, suelo, vehículos y paredes. Cada copia llega con una amplitud, un retardo y una fase distintos. Se suman todas, y como las fases varían de forma aleatoria, la suma fluctúa:

- si las copias están en fase, se **refuerzan** y la señal sube;
- si están en oposición de fase, se **anulan** y la señal cae. Es un *deep fade* o desvanecimiento profundo.

Cuando hay muchas copias de potencia similar y **ninguna domina** (no hay visión directa), el teorema central del límite hace que la suma se comporte como una variable gaussiana compleja. Su módulo sigue una distribución **Rayleigh**. Si existiera una componente directa dominante (línea de vista), el modelo sería **Rician**, que se parece cada vez más a AWGN conforme esa componente crece.

### 7.2 Modelo matemático

Cada símbolo se multiplica por un coeficiente complejo aleatorio `h`:

```
r[n] = h[n] · s[n] + w[n]

h = (hI + j·hQ) / √2        hI, hQ ~ N(0, 1)        ⇒  h ~ CN(0, 1)
```

- La **amplitud** `|h|` sigue una distribución Rayleigh: `f(a) = 2a·e^(−a²)` para `a ≥ 0`.
- La **potencia** `|h|²` sigue una exponencial de media 1: `f(x) = e^(−x)`.
- La fase de `h` es uniforme en `[0, 2π)`.
- La ganancia media es `E[|h|²] = 1`, de modo que el desvanecimiento no cambia la potencia media recibida, solo la reparte de forma aleatoria.

Como `|h|²` es exponencial, los desvanecimientos profundos son relativamente frecuentes. La probabilidad de que la potencia caiga por debajo de una fracción `x` de la media es `1 − e^(−x)`. Por ejemplo, un 9,5 % de los símbolos sufre una caída de más de 10 dB.

### 7.3 Terminología: qué significa «plano»

| Concepto | Significado |
|----------|-------------|
| **Desvanecimiento plano** | El canal afecta igual a todas las frecuencias de la señal. Se modela con **un único coeficiente** por símbolo. Ocurre cuando el ancho de banda de la señal es menor que el *ancho de banda de coherencia* del canal. |
| **Selectivo en frecuencia** | El canal afecta de forma distinta a distintas frecuencias (la señal es más ancha que el ancho de banda de coherencia). Aparece interferencia entre símbolos, y se combate con ecualización u OFDM. |
| **Rápido / lento** | Según lo deprisa que cambie `h` respecto a la duración de un símbolo. Depende del efecto Doppler, es decir, de la velocidad del móvil. |

El repositorio implementa el caso **plano**, con un `h` independiente por símbolo. Eso equivale a desvanecimiento rápido o a un entrelazado ideal. En la realidad `h` se mantiene casi constante durante muchos símbolos (*block fading*) y los errores aparecen agrupados en ráfagas.

### 7.4 Ecualización *zero-forcing* con CSI ideal

Si el receptor conoce `h` (información de estado del canal o CSI, *Channel State Information*), puede deshacer el efecto del canal dividiendo por `h`:

```
ŝ = r / h = (h·s + w) / h = s + w/h
```

Se recupera `s`, pero el ruido queda multiplicado por `1/h`. Cuando `|h|` es pequeño (desvanecimiento profundo), el ruido efectivo se dispara. Es el mismo defecto que tiene la ecualización ZF en cualquier canal: **amplifica el ruido donde el canal es malo**.

En este caso de un solo coeficiente, la decisión resultante coincide con la de un **detector coherente óptimo** con CSI perfecta. Para BPSK, el signo de `Re{r/h}` es el mismo que el de `Re{r·h*}`.

### 7.5 Probabilidad de error en Rayleigh

La BER instantánea depende de la SNR instantánea `γ = |h|²·Eb/N0`, que es aleatoria. La BER media se obtiene promediando la fórmula de AWGN sobre la distribución exponencial de `|h|²`:

```
Pb = ∫₀^∞ Pb_AWGN(γ) · f(γ) dγ ,     f(γ) = (1/γ̄)·e^(−γ/γ̄)
```

donde `γ̄ = Eb/N0` es la SNR media. Para un término `Q(√(c·γ))` el resultado es:

```
E[ Q(√(c·γ)) ] = ½ · ( 1 − √( c·γ̄ / (2 + c·γ̄) ) )
```

**BPSK (y QPSK por bit)**, con `c = 2`:

```
Pb = ½ · ( 1 − √( γ̄ / (1 + γ̄) ) )   ≈   1 / (4·γ̄)      para γ̄ ≫ 1
```

**M-QAM**, con `c = 3·log₂M / (M−1)`:

```
Pb ≈ (4/log₂M) · (1 − 1/√M) · ½ · ( 1 − √( c·γ̄ / (2 + c·γ̄) ) )
```

### 7.6 Qué se ve en las gráficas

| | AWGN | Rayleigh |
|---|---|---|
| Caída de la BER | **Exponencial** con la SNR | **Inversamente proporcional** a la SNR (1/γ̄) |
| BPSK, BER = 10⁻³ | ≈ 7 dB | ≈ 24 dB |
| Pérdida por desvanecimiento | | ≈ 17 dB |
| ¿Cada 10 dB de SNR extra? | La BER se reduce muchísimo más rápido | La BER solo se divide por 10 |

En la curva de Rayleigh (escala semilogarítmica) se observa una recta con pendiente suave. Con modulaciones de orden más alto la curva sube, pero sigue la misma pendiente.

> **Aclaración sobre el «suelo de error».** Con CSI perfecta **no existe un suelo de error** (*error floor*) en Rayleigh: la BER sigue bajando como `1/γ̄`, solo que lentamente. Un suelo de error aparece cuando se tiene una estimación imperfecta del canal o un efecto Doppler importante, que impiden que el receptor conozca bien `h`.

### 7.7 Cómo combatir el desvanecimiento

Como el problema son los pocos símbolos con desvanecimiento profundo, las soluciones consisten en no depender de un único camino:

- **Diversidad** (espacial, de frecuencia o de tiempo). Se reciben varias copias con desvanecimientos independientes, y es poco probable que todas caigan a la vez. Con `L` ramas de diversidad con combinación óptima (MRC), la BER pasa a caer como `γ̄^(−L)`, con lo que la curva se «endereza».
- **Codificación de canal con entrelazado** (Turbo, LDPC, convolucional). Reparte los bits afectados por una ráfaga y permite corregirlos.
- **OFDM.** Convierte un canal selectivo en muchos canales planos estrechos, fáciles de ecualizar.
- **MIMO.** Usa varias antenas de transmisión y recepción para aprovechar la diversidad espacial.
- **Control de potencia y modulación adaptativa.** Se ajusta el esquema a la calidad instantánea del enlace.

### 7.8 Relación con el código del repositorio

El canal está en [`src/channel/rayleigh.py`](../src/channel/rayleigh.py):

```python
h = (np.random.randn(*signal.shape) + 1j * np.random.randn(*signal.shape)) / np.sqrt(2)  # h ~ CN(0,1)
faded = h * signal                 # r = h·s
rx = awgn(faded, snr_db)           # + w
rx_eq = rx / h                     # ecualizador ZF con CSI perfecta: ŝ = r/h
return rx_eq, h
```

| Línea de la teoría | Dónde está en el código |
|--------------------|-------------------------|
| `h ~ CN(0,1)` | Generación de `h` con dos gaussianas reales divididas por `√2`. |
| `r = h·s + w` | `faded = h * signal` seguido de `awgn(faded, snr_db)`. |
| `ŝ = r/h` | `rx_eq = rx / h`. |
| BER de Rayleigh | Se mide con `ber()` tras `bpsk_demod`/`qpsk_demod`/`qam_demod`, y se compara con las fórmulas de 7.5, que están en `ber_rayleigh_theory` (`metrics/ber.py`). La comparación completa está en `run_rayleigh()` de `simulations/ber_vs_snr.py`, y una demostración visual del canal en `simulations/rayleigh_demo.py`. |

Detalles a tener en cuenta:

- `awgn` calcula el ruido a partir de la potencia **media** de la señal ya desvanecida. Como `E[|h|²] = 1`, `snr_db` actúa como **SNR media**, la `γ̄` de las fórmulas.
- Se genera un `h` por símbolo: desvanecimiento rápido o entrelazado ideal (7.3).
- Los módulos `demodulation/` reciben `rx_eq`, que ya está ecualizada y es comparable con la constelación original.
- Recuerda convertir Eb/N0 a Es/N0 (sección 3) antes de llamar al canal con QPSK o QAM.

---

## 8. Cómo se mide la BER: simulación Monte Carlo

Para cada valor de SNR, `ber_vs_snr.py` repite el mismo procedimiento:

1. Genera `N` bits aleatorios.
2. Los modula, los pasa por el canal y los demodula.
3. Cuenta los bits distintos y divide entre `N`.

Así se estima la probabilidad de error. La precisión depende de cuántos errores se hayan observado: para una estimación fiable hacen falta del orden de **100 errores o más**. Para una BER de `10⁻⁵` eso son unos `10⁷` bits. Por eso las curvas simuladas se vuelven ruidosas (o llegan a cero) cuando la BER es muy baja, y el código aplica un suelo de `10⁻⁷` para poder dibujarlas en escala logarítmica.

Los puntos simulados sobre las líneas teóricas son la comprobación de que el simulador está bien hecho.

---

## 9. Correspondencia entre teoría y código

| Concepto | Módulo |
|----------|--------|
| Bits aleatorios | `src/bits_generator.py` |
| BPSK, QPSK, M-QAM, código Gray | `src/modulation/` |
| Canal AWGN | `src/channel/awgn.py` |
| Canal Rayleigh + ecualización ZF | `src/channel/rayleigh.py` |
| Detectores de decisión dura | `src/demodulation/` |
| BER empírica y teórica, función Q | `src/metrics/ber.py` |
| Conversión SNR ↔ Eb/N0 | `src/utils/snr_tools.py` |
| Barrido Monte Carlo | `simulations/ber_vs_snr.py` |
| Constelaciones | `simulations/constellation_examples.py` |

---

## 10. Lecturas recomendadas

- J. G. Proakis y M. Salehi, *Digital Communications*.
- A. Goldsmith, *Wireless Communications*. El capítulo sobre canales con desvanecimiento es una referencia estándar sobre Rayleigh y diversidad.
- B. Sklar, *Digital Communications: Fundamentals and Applications*.
- D. Tse y P. Viswanath, *Fundamentals of Wireless Communication*.
