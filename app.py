
import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

st.set_page_config(page_title="Дыбыс зертханасы", layout="wide")
st.title("🔊 Дыбыс толқындары мен жиілікті зерттеу")

st.sidebar.header("Параметрлер")

mode = st.sidebar.selectbox(
    "Режим", ["Бір толқын", "Екі толқын (соғу)"]
)

kind = st.sidebar.selectbox(
    "Толқын пішіні",
    ["Синусоида", "Тікбұрышты", "Үшбұрышты", "Ара тәрізді"]
)

f1 = st.sidebar.slider("Жиілік f₁ (Гц)", 100, 2000, 440)
f2 = st.sidebar.slider("Жиілік f₂ (Гц)", 100, 2000, 444)
A = st.sidebar.slider("Амплитуда", 0.1, 2.0, 1.0)
duration = st.sidebar.slider("Уақыт аралығы (мс)", 1, 1000, 10)

SR = 44100
V_SOUND = 343.0

def make_wave(kind, f, a, t):
    phase = 2 * np.pi * f * t
    if kind == "Синусоида":
        return a * np.sin(phase)
    if kind == "Тікбұрышты":
        return a * np.sign(np.sin(phase))
    if kind == "Үшбұрышты":
        return a * (2 / np.pi) * np.arcsin(np.sin(phase))
    if kind == "Ара тәрізді":
        return a * 2 * (f*t - np.floor(0.5 + f*t))

def spectrum(y):
    amp = np.abs(np.fft.rfft(y)) * 2 / len(y)
    freqs = np.fft.rfftfreq(len(y), 1 / SR)
    return freqs, amp

t = np.arange(0, duration / 1000, 1 / SR)

y1 = make_wave(kind, f1, A, t)

if mode == "Екі толқын (соғу)":
    y2 = make_wave(kind, f2, A, t)
    y = y1 + y2
else:
    y = y1

T = 1 / f1
lam = V_SOUND / f1
omega = 2 * np.pi * f1

c1, c2, c3, c4 = st.columns(4)
c1.metric("Период", f"{T*1000:.3f} мс")
c2.metric("Толқын ұзындығы", f"{lam:.3f} м")
c3.metric("Циклдік жиілік", f"{omega:.1f} рад/с")
c4.metric("Жиілік", f"{f1} Гц")

fig, ax = plt.subplots()
ax.plot(t * 1000, y)
ax.set_xlabel("Уақыт (мс)")
ax.set_ylabel("Амплитуда")
ax.set_title("Дыбыс толқыны")
ax.grid()
st.pyplot(fig)

freqs, amps = spectrum(y)

fig2, ax2 = plt.subplots()
ax2.plot(freqs, amps)
ax2.set_xlim(0, min(10000, SR/2))
ax2.set_xlabel("Жиілік (Гц)")
ax2.set_ylabel("Амплитуда")
ax2.set_title("Жиілік спектрі (FFT)")
ax2.grid()
st.pyplot(fig2)

if mode == "Екі толқын (соғу)":
    beat = abs(f1 - f2)
    st.subheader("Дыбыс соғуы")
    st.write(f"Соғу жиілігі: {beat} Гц")
    if beat:
        st.write(f"Соғу периоды: {1/beat:.3f} с")

st.subheader("Негізгі шыңдар")
indices = np.where(amps > amps.max() * 0.05)[0]
peaks = sorted(indices, key=lambda i: amps[i], reverse=True)[:10]
for i in sorted(peaks):
    st.write(f"{freqs[i]:.1f} Гц — {amps[i]:.3f}")

st.subheader("Қорытынды")
st.write("Жиілік артқанда период пен толқын ұзындығы азаяды.")
st.write("FFT сигналдың жиілік құрамын көрсетеді.")

if st.button("Дыбысты тыңдау"):
    audio = (y / max(np.max(np.abs(y)), 1e-9) * 32767).astype(np.int16)
    st.audio(audio.tobytes(), sample_rate=SR)
