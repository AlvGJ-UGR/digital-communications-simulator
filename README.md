# Simulador de Comunicaciones Digitales

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Licencia: MIT](https://img.shields.io/badge/Licencia-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Esquemas: BPSK·QPSK·QAM](https://img.shields.io/badge/Esquemas-BPSK%20%C2%B7%20QPSK%20%C2%B7%20M--QAM-blue)](https://github.com/AlvGJ-UGR/digital-communications-simulator)
[![Canales: AWGN · Rayleigh](https://img.shields.io/badge/Canales-AWGN%20%C2%B7%20Rayleigh-orange)](https://github.com/AlvGJ-UGR/digital-communications-simulator)

Simulador en Python de una cadena de comunicaciones digitales en banda base. Recorre todo el camino de la señal (generación de bits, modulación, canal, demodulación y medida de la tasa de error) para **BPSK, QPSK, 16-QAM y 64-QAM**, y dispone de dos modelos de canal: **AWGN** y **desvanecimiento Rayleigh plano**. El simulador está pensado para ver con números y gráficas **qué le hace el canal Rayleigh a una comunicación digital** y compararlo con el canal ideal gaussiano.

Está pensado como un código de referencia, claro y bien comentado, para estudiantes de telecomunicaciones. Solo usa NumPy, SciPy y Matplotlib, sin frameworks de DSP ni de aprendizaje automático, de modo que se puede leer entero y entender línea a línea.

---

## 📑 Contenido

1. ¿Qué simula este proyecto?
2. Características
3. Arquitectura
4. El canal Rayleigh en este repositorio
5. Resultados
6. Fundamento técnico rápido
7. Puesta en marcha
8. Limitaciones conocidas
9. Documentación, contribuir y licencia

---

## 📡 ¿Qué simula este proyecto?

Los estándares inalámbricos actuales (LTE, 5G NR, Wi-Fi 6) intentan meter el máximo de bits en un espectro limitado sin perder fiabilidad. Para lograrlo combinan modulaciones de orden alto, codificación de canal y técnicas contra el desvanecimiento. Este simulador reproduce el núcleo matemático de ese proceso:

```
Bits → Modulador → s[n] → Canal → r[n] → Detector → Bits estimados
                              ↑
                     AWGN  /  Rayleigh
```

La idea central es sencilla: se envían muchos bits aleatorios por un canal con ruido, se cuentan los que llegan mal y se obtiene la **BER** (*Bit Error Rate*, tasa de error de bit). Repetir esto para distintos niveles de ruido da las curvas BER-vs-SNR con las que se comparan modulaciones y canales. A esta técnica se le llama simulación **Monte Carlo**.

---

## 🔬 Características

- **Tres familias de modulación.** BPSK, QPSK (código Gray) y M-QAM cuadrada de 4 a 256 niveles (código Gray en cada eje).
- **Dos canales.** AWGN y Rayleigh plano con ecualización *zero-forcing* ideal.
- **Estudio del canal Rayleigh.** Distribución del desvanecimiento, desvanecimientos profundos, efecto sobre la constelación y curvas de BER simuladas frente a teóricas.
- **Curvas teóricas de BER.** Expresiones cerradas con la función Q para BPSK, QPSK y M-QAM.
- **Simulaciones Monte Carlo.** Barridos de BER frente a Eb/N0 para comparar con la teoría.
- **Diagramas de constelación.** Señal limpia frente a señal con ruido, y barrido de SNR.
- **Arquitectura modular.** Cada bloque (modulación, canal, detección, métricas) vive en su propio módulo y se puede cambiar de forma independiente.
- **Dependencias mínimas.** Solo NumPy, SciPy y Matplotlib.

---

## 🏗️ Arquitectura

### Cadena de procesamiento

```
1. Generación de bits      generate_bits(N)
        │
2. Modulación              bpsk_mod / qpsk_mod / qam_mod
        │
3. Canal                   awgn(signal, snr_db)
        │                  rayleigh_channel(signal, snr_db)
        │
4. Demodulación            bpsk_demod / qpsk_demod / qam_demod
        │
5. Medida de BER           ber(tx_bits, rx_bits)
        │
6. Visualización           curvas de BER · diagramas de constelación
```

### Estructura del repositorio

```
digital-communications-simulator/
│
├── main.py                          # Punto de entrada: ejecuta todas las simulaciones
├── requirements.txt
│
├── src/
│   ├── __init__.py                  # API de alto nivel (reexporta las funciones)
│   ├── bits_generator.py            # Generador de bits aleatorios
│   │
│   ├── modulation/
│   │   ├── bpsk.py                  # BPSK
│   │   ├── qpsk.py                  # QPSK con código Gray
│   │   └── qam.py                   # M-QAM cuadrada con código Gray por eje
│   │
│   ├── channel/
│   │   ├── awgn.py                  # Ruido blanco gaussiano aditivo
│   │   └── rayleigh.py              # Desvanecimiento Rayleigh plano + ecualizador ZF
│   │
│   ├── demodulation/
│   │   ├── bpsk_demod.py            # Detector de decisión dura para BPSK
│   │   ├── qpsk_demod.py            # Detector de decisión dura para QPSK
│   │   └── qam_demod.py             # Detector de mínima distancia para M-QAM
│   │
│   ├── metrics/
│   │   └── ber.py                   # BER empírica y curvas teóricas (AWGN y Rayleigh)
│   │
│   └── utils/
│       ├── constellation_plots.py   # Funciones de dibujo de constelaciones
│       └── snr_tools.py             # Conversión SNR ↔ Eb/N0, tabla de eficiencia
│
├── simulations/
│   ├── ber_vs_snr.py                # Barridos Monte Carlo de BER: AWGN y AWGN frente a Rayleigh
│   ├── rayleigh_demo.py             # Demostración visual del canal Rayleigh (distribución, desvanecimientos, constelación)
│   └── constellation_examples.py    # Generador de paneles de constelaciones
│
├── docs/
│   ├── theory.md                    # Teoría de modulación y modelos de canal (incluye Rayleigh)
│   └── equations.md                 # Hoja de referencia de ecuaciones
│
└── results/
    └── plots/                       # Figuras generadas
```

---

## 🌫️ El canal Rayleigh en este repositorio

### Qué puedes comprobar sobre Rayleigh con este repositorio

| Pregunta | Dónde se responde |
|----------|-------------------|
| ¿Qué distribución tiene el desvanecimiento? Rayleigh en amplitud y exponencial en potencia. | Panel (a) de `rayleigh_fading_demo.png` |
| ¿Cómo son los desvanecimientos profundos y cada cuánto aparecen? | Panel (b): el 9,5 % de los símbolos cae más de 10 dB bajo la media |
| ¿Qué le ocurre al receptor? El ecualizador ZF amplifica el ruido donde h es pequeño. | Panel (d): constelación 16-QAM dispersa frente a la de AWGN (panel c) |
| ¿Cuánto cuesta el desvanecimiento en BER? | `ber_rayleigh.png`: unos 17 dB para BPSK a BER = 10⁻³ |
| ¿Coincide la simulación con la teoría? | Curvas de `ber_rayleigh_theory` frente a los puntos simulados |

```bash
python main.py --only ray     # demostración visual del canal Rayleigh
python main.py --only ber     # curvas de BER en AWGN y en Rayleigh
```

![Demostración del canal Rayleigh](results/plots/rayleigh_fading_demo.png)

### Qué es y por qué importa

En una comunicación móvil, la señal rara vez llega por un único camino: rebota en edificios, vehículos y paredes, y al receptor llegan varias copias con retardos y fases distintas. Si no hay visión directa entre emisor y receptor, la suma de todas esas copias da una amplitud que fluctúa de forma aleatoria y que sigue una **distribución Rayleigh**. A veces las copias se refuerzan y a veces se anulan (un **desvanecimiento profundo**, o *deep fade*).

Es el modelo clásico para móviles en entornos urbanos, interiores con Wi-Fi y, en general, cualquier enlace sin línea de vista.

### Qué hace `rayleigh_channel`

El módulo [`src/channel/rayleigh.py`](src/channel/rayleigh.py) implementa el modelo más sencillo de desvanecimiento, el **plano**:

```
r[n] = h[n] · s[n] + w[n]            h[n] ~ CN(0, 1)
```

- `h[n]` es un coeficiente complejo gaussiano independiente para cada símbolo, con potencia media 1. Su módulo `|h|` sigue una distribución Rayleigh.
- `w[n]` es ruido AWGN, añadido mediante la función `awgn` del mismo repositorio.
- El receptor **conoce `h` perfectamente** (CSI ideal) y aplica un ecualizador *zero-forcing* de un solo coeficiente: `ŝ[n] = r[n] / h[n]`.

La función devuelve la señal ecualizada y los coeficientes `h` usados:

```python
rx_eq, h = rayleigh_channel(signal, snr_db)
```

Dos detalles de la implementación conviene tenerlos presentes:

1. **`snr_db` es la SNR por símbolo (Es/N0) antes del desvanecimiento**, igual que en `awgn`. Para comparar modulaciones en términos de Eb/N0 hay que convertirla con `eb_n0_to_snr` (de `src/utils/snr_tools.py`), es decir, sumar `10·log10(bits por símbolo)`.
2. **Se genera un `h` nuevo para cada símbolo.** Equivale a un canal de desvanecimiento rápido, o a un entrelazado ideal. En un móvil real `h` se mantiene casi constante durante muchos símbolos (*block fading*), y los errores aparecen en ráfagas.

### Qué cabe esperar: la penalización del desvanecimiento

En AWGN la BER cae de forma **exponencial** al subir la SNR. En Rayleigh solo cae como **1/SNR**: en una gráfica semilogarítmica la curva es mucho más plana. La razón es que el error medio lo dominan los pocos símbolos que sufren un desvanecimiento profundo, pues cuando `|h|` es pequeño el ecualizador amplifica el ruido (`ŝ = s + w/h`).

Para BPSK (y QPSK por bit) las fórmulas son:

```
AWGN:      Pb = Q(√(2·γ))
Rayleigh:  Pb = ½ · (1 − √(γ / (1 + γ)))  ≈  1 / (4·γ)      (γ alto)
```

con `γ = Eb/N0` en lineal. Para alcanzar una BER de 10⁻³ en BPSK hacen falta unos **7 dB** de Eb/N0 en AWGN y unos **24 dB** en Rayleigh, una pérdida de unos 17 dB. Esa diferencia es la razón de ser de la diversidad de antenas, la codificación de canal con entrelazado, OFDM y MIMO.

> Con CSI perfecta **no hay suelo de error** (*error floor*). La BER sigue bajando, aunque lentamente. Un suelo de error aparece cuando la estimación del canal es imperfecta o hay efecto Doppler elevado.

### Ejemplo de uso: BPSK en AWGN frente a Rayleigh

Este código compara la BER simulada con la teórica en ambos canales. En BPSK hay un bit por símbolo, así que Es/N0 = Eb/N0 y no hace falta convertir.

```python
import numpy as np
from scipy.special import erfc
from src import generate_bits, bpsk_mod, bpsk_demod, awgn, rayleigh_channel, ber

eb_n0_db = 8.0
bits = generate_bits(500_000, seed=1)
tx   = bpsk_mod(bits).astype(complex)

rx_awgn   = awgn(tx, eb_n0_db)
rx_ray, h = rayleigh_channel(tx, eb_n0_db)

g = 10 ** (eb_n0_db / 10)
print(f"AWGN     simulada: {ber(bits, bpsk_demod(rx_awgn)):.2e}   teórica: {0.5 * erfc(np.sqrt(g)):.2e}")
print(f"Rayleigh simulada: {ber(bits, bpsk_demod(rx_ray)):.2e}   teórica: {0.5 * (1 - np.sqrt(g / (1 + g))):.2e}")
```

Con una SNR moderada la BER en Rayleigh es varios órdenes de magnitud mayor que en AWGN para el mismo Eb/N0. La simulación completa (las cuatro modulaciones en AWGN y Rayleigh, comparadas con la teoría de `ber_rayleigh_theory`) está en `simulations/ber_vs_snr.py`, función `run_rayleigh()`, y se ejecuta con `python main.py --only ber`. La teoría completa y las fórmulas para M-QAM están en [`docs/theory.md`](docs/theory.md#7-desvanecimiento-rayleigh).

---

## 📊 Resultados

### BER frente a Eb/N0 en canal AWGN

Curvas de BER simuladas (puntos) frente a las teóricas (líneas). BPSK y QPSK coinciden exactamente, porque tienen la misma BER expresada en función de Eb/N0. 16-QAM y 64-QAM necesitan más Eb/N0 para la misma BER.

![BER frente a SNR](results/plots/ber_vs_snr.png)

### BER frente a Eb/N0: AWGN frente a Rayleigh

Línea discontinua = AWGN, línea continua = Rayleigh plano con ecualización ZF ideal. Las líneas son la teoría y los marcadores la simulación Monte Carlo.

En AWGN la BER cae de forma exponencial con la SNR. En Rayleigh solo cae como 1/SNR, de modo que BPSK necesita unos 17 dB más para llegar a BER = 10⁻³.

![BER en AWGN frente a Rayleigh](results/plots/ber_rayleigh.png)

### Constelaciones: señal limpia frente a señal con ruido (SNR = 10 dB)

Los puntos cian son los símbolos ideales. La nube violeta son los símbolos recibidos tras pasar por el canal AWGN.

![Constelación limpia y con ruido](results/plots/constellation_clean_noisy.png)

### Constelación 16-QAM con distintas SNR

La nube de ruido se ensancha al bajar la SNR, hasta que las regiones de decisión se solapan y empiezan los errores.

![Barrido de SNR en 16-QAM](results/plots/constellation_snr_sweep.png)

---

## 📐 Fundamento técnico rápido

### Eficiencia espectral

Cuantos más bits por símbolo, más datos caben en el mismo ancho de banda, pero los puntos de la constelación quedan más juntos y el ruido los confunde con más facilidad.

| Esquema | M   | bits/símbolo | Ancho de banda relativo | Robustez   |
|---------|-----|--------------|-------------------------|------------|
| BPSK    | 2   | 1            | 1×                      | Muy alta   |
| QPSK    | 4   | 2            | ½                       | Alta       |
| 8-PSK   | 8   | 3            | ⅓                       | Media      |
| 16-QAM  | 16  | 4            | ¼                       | Media-baja |
| 64-QAM  | 64  | 6            | ⅙                       | Baja       |
| 256-QAM | 256 | 8            | ⅛                       | Muy baja   |

### Fórmulas de BER en AWGN

| Esquema | BER teórica                                           |
|---------|-------------------------------------------------------|
| BPSK    | `Q(√(2·Eb/N0))`                                       |
| QPSK    | `Q(√(2·Eb/N0))`                                       |
| M-QAM   | `(4/log₂M)·(1−1/√M)·Q(√(3·log₂M·Eb/N0 / (M−1)))`      |

donde `Q(x) = ½·erfc(x/√2)`. Las demostraciones y los modelos de canal están en [`docs/theory.md`](docs/theory.md), y un resumen de todas las fórmulas en [`docs/equations.md`](docs/equations.md).

---

## 🚀 Puesta en marcha

### Requisitos

- Python 3.10 o superior
- `pip`

### Instalación

```bash
git clone https://github.com/AlvGJ-UGR/digital-communications-simulator.git
cd digital-communications-simulator
pip install -r requirements.txt
```

### Ejecutar todas las simulaciones

```bash
python main.py
```

Las figuras se guardan en `results/plots/`. Con `--only ber` se generan `ber_vs_snr.png` (AWGN) y `ber_rayleigh.png` (AWGN frente a Rayleigh).

### Ejecutar solo una parte

```bash
python main.py --only ber      # solo las curvas de BER
python main.py --only const    # solo los diagramas de constelación
python main.py --quick         # menos muestras: demostración rápida, con curvas más ruidosas
```

### Usar la API directamente

```python
import numpy as np
from src import generate_bits, qam_mod, awgn, qam_demod, ber, ber_qam_theory

N    = 100_000
bits = generate_bits(N)
n    = (N // 4) * 4          # 16-QAM necesita un número de bits múltiplo de 4

tx      = qam_mod(bits[:n], M=16)
rx      = awgn(tx, snr_db=16.0)   # snr_db es Es/N0; para 16-QAM, Eb/N0 = 16 − 6,02 ≈ 10 dB
rx_bits = qam_demod(rx, M=16)

print(f"BER simulada: {ber(bits[:n], rx_bits):.4e}")
print(f"BER teórica : {ber_qam_theory(np.array([10.0]), M=16)[0]:.4e}")
```

> **Cuidado con la SNR.** `awgn` y `rayleigh_channel` reciben la SNR **por símbolo** (Es/N0). Las curvas teóricas están en función de **Eb/N0**. Entre ambas hay un factor `log₂M`, que en dB es `+10·log10(log₂M)`. Para BPSK vale 0 dB, para QPSK 3 dB y para 16-QAM 6 dB.

---

## ⚠️ Limitaciones

- **Modelo simplificado de Rayleigh.** Canal plano, un coeficiente independiente por símbolo (desvanecimiento rápido o entrelazado ideal), CSI perfecta y ecualización ideal. No incluye efecto Doppler, selectividad en frecuencia ni estimación de canal.
- **Solo decisión dura.** Los demoduladores devuelven bits sin información de fiabilidad (LLR), por lo que no se puede añadir codificación de canal con decodificación blanda sin ampliarlos.
- **Fórmulas aproximadas para QAM.** La BER teórica de M-QAM (en AWGN y en Rayleigh) es una aproximación con código Gray que es muy precisa a SNR media y alta y se separa algo a SNR muy baja.
- **Precisión de las curvas.** Con pocos bits la BER simulada se vuelve ruidosa por debajo de unos 10⁻⁵. Para estimar una BER `p` con fiabilidad hacen falta del orden de `100/p` bits.

---

## 📚 Documentación

| Archivo | Contenido |
|---------|-----------|
| [`docs/theory.md`](docs/theory.md) | Teoría: AWGN, modulaciones, función Q, SNR, Rayleigh y su relación con el código |
| [`docs/equations.md`](docs/equations.md) | Hoja de referencia rápida con todas las ecuaciones |
| Docstrings | Cada función documenta sus parámetros y lo que devuelve |

---

## 🤝 Contribuir

Las contribuciones son bienvenidas. Algunas ideas:

- **Canal Rayleigh más realista.** Desvanecimiento por bloques, efecto Doppler (modelo de Jakes), estimación de canal con pilotos y canal Rician.
- **Turbo / LDPC.** Codificación de canal para ver la ganancia de codificación en las curvas.
- **OFDM.** Extensión multiportadora con prefijo cíclico y FFT.
- **Detección blanda.** Demoduladores con LLR para sistemas codificados.
- **Diversidad.** Combinación MRC con varias ramas, para ver cómo se «endereza» la curva de Rayleigh.
- **Panel interactivo con Streamlit.** Deslizador de SNR con BER y constelación en vivo.

Por favor, abre un *issue* antes de enviar un *pull request* grande, para acordar el alcance. Consulta [`CONTRIBUTING.md`](CONTRIBUTING.md) para las normas de estilo.

---

## 📜 Licencia

Proyecto publicado bajo la **licencia MIT**. Puedes usarlo, modificarlo y distribuirlo para cualquier fin, incluido el comercial, siempre que mantengas el aviso de copyright original. Consulta [`LICENSE`](LICENSE).

---

## 📞 Contacto

Para informar de errores o dudas técnicas, [abre un issue en GitHub](https://github.com/AlvGJ-UGR/digital-communications-simulator/issues).

---

**⭐ Si te ha sido útil para estudiar, deja una estrella al repositorio.**
