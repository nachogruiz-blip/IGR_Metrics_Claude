"""Regenera todas las figuras de los apuntes en figuras/ (deterministas, sin red).

Uso (desde apuntes_geometria/):  python scripts/generar_figuras.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from geodif import finance as fi  # noqa: E402
from geodif import functional as fa  # noqa: E402
from geodif import plotting  # noqa: E402
from geodif import stochastic as st  # noqa: E402

S = plotting.SERIES


def f01_covariante():
    """Vector (flecha) y covector (familia de rectas de nivel) en dos bases (cap. 5)."""
    A = np.array([[1.0, 0.6], [0.2, 1.0]])  # columnas = base nueva
    v = np.array([1.6, 1.2])
    alpha = np.array([0.8, -0.5])
    fig, axes = plt.subplots(1, 2, figsize=(8, 3.8))
    for ax, B, nombre in ((axes[0], np.eye(2), "base canónica"), (axes[1], A, "base nueva $e'_j = A^i_{\\ j} e_i$")):
        X, Y = np.meshgrid(np.linspace(-0.5, 3, 300), np.linspace(-0.5, 2.5, 300))
        ax.contour(X, Y, alpha[0] * X + alpha[1] * Y, levels=np.arange(-2, 3), colors=S[2], linewidths=0.8)
        for j in range(2):
            ax.annotate("", B[:, j], (0, 0), arrowprops=dict(arrowstyle="->", color=S[5], lw=1.5))
        ax.annotate("", v, (0, 0), arrowprops=dict(arrowstyle="->", color=S[0], lw=2))
        vc = np.linalg.solve(B, v)
        ac = alpha @ B
        ax.set_title(f"{nombre}\n$v^i$=({vc[0]:.2f}, {vc[1]:.2f}),  $\\alpha_i$=({ac[0]:.2f}, {ac[1]:.2f}),  "
                     f"$\\alpha_i v^i$={ac @ vc:.2f}", fontsize=8)
        ax.set_aspect("equal"); ax.set_xlim(-0.5, 3); ax.set_ylim(-0.5, 2.5)
    axes[0].text(1.65, 1.25, "$v$", color=S[0]); axes[0].text(2.4, 0.2, r"$\alpha=$ cte.", color=S[2])
    plotting.save(fig, "f01_covariante")


def f02_hiperbolico_fisher():
    """Geodésicas del semiplano de Poincaré y geodésica de Fisher–Rao entre dos normales (cap. 7, 11)."""
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(8, 3.4))
    p = np.array([0.0, 1.0])
    for k, ang in enumerate(np.linspace(0.15, np.pi - 0.15, 7)):
        if abs(ang - np.pi / 2) < 1e-9:
            a1.plot([0, 0], [1, 3], color=S[0], lw=1)
            continue
        # semicírculo centrado en el eje x tangente a (cos ang, sin ang) en p
        c = p[0] + p[1] / np.tan(ang)
        R = np.hypot(p[0] - c, p[1])
        th = np.linspace(0.02, np.pi - 0.02, 300)
        a1.plot(c + R * np.cos(th), R * np.sin(th), color=S[0], lw=1, alpha=0.8)
    a1.plot(*p, "o", color=S[1]); a1.set_xlim(-3, 3); a1.set_ylim(0, 3); a1.set_aspect("equal")
    a1.set_title("Geodésicas por un punto del semiplano $y>0$, $ds^2=(dx^2+dy^2)/y^2$", fontsize=8)
    # Fisher–Rao entre N(-2, 0.6²) y N(2, 0.6²): semicírculo en (μ/√2, σ)
    u1, u2, s0 = -2 / np.sqrt(2), 2 / np.sqrt(2), 0.6
    c, R = 0.5 * (u1 + u2), np.hypot(0.5 * (u2 - u1), s0)
    t1 = np.arctan2(s0, u1 - c)
    x = np.linspace(-5, 5, 500)
    for k, th in enumerate(np.linspace(t1, np.pi - t1, 5)[::-1]):
        mu, sg = np.sqrt(2) * (c + R * np.cos(th)), R * np.sin(th)
        a2.plot(x, np.exp(-0.5 * ((x - mu) / sg) ** 2) / (sg * np.sqrt(2 * np.pi)), color=S[k % 5],
                label=f"$\\mu$={mu:+.1f}, $\\sigma$={sg:.2f}")
    a2.set_title("Densidades a lo largo de la geodésica de Fisher–Rao", fontsize=8); a2.legend(fontsize=7)
    plotting.save(fig, "f02_hiperbolico_fisher")


def f03_karhunen_loeve():
    """Autofunciones de Karhunen–Loève del browniano y reconstrucción truncada (cap. 2)."""
    t = np.linspace(0, 1, 500)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(8, 3.2))
    for k in range(1, 5):
        a1.plot(t, fa.brownian_kl_basis([k], t)[0], color=S[k - 1], label=f"$e_{k}$, $\\lambda_{k}$={fa.brownian_kl_eigen(k):.3f}")
    a1.legend(fontsize=7); a1.set_title("Autofunciones de $K f(t)=\\int_0^1 (s\\wedge t) f(s)\\,ds$", fontsize=8)
    rng = np.random.default_rng(11)
    xi = rng.standard_normal(400)
    for j, n in enumerate((3, 15, 400)):
        k = np.arange(1, n + 1)
        W = (xi[:n] * np.sqrt(fa.brownian_kl_eigen(k))) @ fa.brownian_kl_basis(k, t)
        a2.plot(t, W, color=S[j], lw=1.2 - 0.3 * j, label=f"{n} términos")
    a2.legend(fontsize=7); a2.set_title("Una trayectoria $W_t \\approx \\sum_k \\sqrt{\\lambda_k}\\,\\xi_k e_k(t)$", fontsize=8)
    plotting.save(fig, "f03_karhunen_loeve")


def f04_browniano_esfera():
    """Browniano en S² por Euler proyectado y E⟨X_t,x0⟩ = e^{−(d−1)t/2} (cap. 12)."""
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(8, 3.4))
    P = st.sphere_brownian([0, 0, 1], 1.5, 1500, 1, rng=12, return_path=True)[:, 0, :]
    th = np.linspace(0, 2 * np.pi, 200)
    a1.plot(np.cos(th), np.sin(th), color=S[5], lw=0.8)
    front = P[:, 2] >= 0
    a1.plot(np.where(front, P[:, 0], np.nan), np.where(front, P[:, 1], np.nan), color=S[0], lw=0.7, label="hemisferio norte")
    a1.plot(np.where(~front, P[:, 0], np.nan), np.where(~front, P[:, 1], np.nan), color=S[1], lw=0.7, label="hemisferio sur")
    a1.set_aspect("equal"); a1.legend(fontsize=7, loc="lower left"); a1.set_title("Trayectoria en $S^2$ (proyección ortográfica)", fontsize=8)
    t = np.linspace(0, 2, 11)
    for j, d in enumerate((3, 5)):
        X = st.sphere_brownian(np.eye(d)[0], 2.0, 2000, 10_000, rng=13 + d, return_path=True)[::200, :, 0]
        m, se = X.mean(axis=1), X.std(axis=1) / np.sqrt(X.shape[1])
        a2.errorbar(t, m, 2 * se, fmt="o", ms=3, color=S[j], label=f"Monte Carlo, $S^{{{d - 1}}}$")
        tt = np.linspace(0, 2, 200)
        a2.plot(tt, st.sphere_mean_cosine(tt, d), color=S[j], lw=1, label={3: "$e^{-t}$", 5: "$e^{-2t}$"}[d])
    a2.legend(fontsize=7); a2.set_xlabel("t"); a2.set_title("$E\\langle X_t, x_0\\rangle$: autovalor de $\\frac{1}{2}\\Delta$", fontsize=8)
    plotting.save(fig, "f04_browniano_esfera")


def f05_vol_geodesica():
    """Volatilidad implícita a vencimiento corto como distancia geodésica: BBF y SABR (cap. 13)."""
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(8, 3.2))
    K = np.linspace(60, 160, 200)
    for j, beta in enumerate((1.0, 0.5, 0.0)):
        lv = lambda s, b=beta: 0.25 * (s / 100.0) ** (b - 1)
        a1.plot(K, fi.bbf_implied_vol(lv, 100.0, K), color=S[j], label=f"CEV $\\beta$={beta}")
        if j:
            a1.plot(K, lv(K), color=S[j], ls="--", lw=0.8)
    a1.set_xlabel("strike K"); a1.set_title("BBF: $\\sigma_{BS}$ (continua) vs $\\sigma_{loc}$ (discontinua)", fontsize=8); a1.legend(fontsize=7)
    Kf = np.linspace(0.4, 1.6, 41)
    for j, nu in enumerate((0.3, 0.8, 1.5)):
        a2.plot(Kf, fi.hagan_normal_vol_b0r0(1.0, Kf, 0.2, nu), color=S[j], label=f"Hagan, $\\nu$={nu}")
        a2.plot(Kf[::4], fi.sabr_normal_vol_geodesic(1.0, Kf[::4], 0.2, nu), "o", ms=3, color=S[j])
    a2.set_xlabel("strike K"); a2.set_title("SABR $\\beta=\\rho=0$: $\\sigma_N$ por geodésica hiperbólica (puntos)", fontsize=8)
    a2.legend(fontsize=7)
    plotting.save(fig, "f05_vol_geodesica")


def f06_covarianzas():
    """Interpolación de covarianzas: euclídea vs geodésica afín-invariante (cap. 13)."""
    A = np.array([[1.0, 0.0], [0.0, 0.05]])
    B = np.array([[0.05, 0.0], [0.0, 1.0]])
    th = np.linspace(0, 2 * np.pi, 200)
    circ = np.c_[np.cos(th), np.sin(th)].T
    fig, axes = plt.subplots(2, 1, figsize=(8, 4.2))
    ts = np.linspace(0, 1, 5)
    for ax, nombre, f in ((axes[0], "Euclídea $(1-t)A+tB$", lambda t: (1 - t) * A + t * B),
                          (axes[1], "Geodésica afín-invariante $A^{1/2}(A^{-1/2}BA^{-1/2})^tA^{1/2}$", lambda t: fi.spd_geodesic(A, B, t))):
        for j, t in enumerate(ts):
            C = f(t)
            e = np.linalg.cholesky(C) @ circ
            ax.plot(e[0] + 2.4 * j, e[1], color=S[j])
            ax.text(2.4 * j, -1.35, f"t={t:.2f}\ndet={np.linalg.det(C):.3f}", ha="center", va="top", fontsize=7)
        ax.set_aspect("equal"); ax.set_title(nombre, fontsize=8)
        ax.set_ylim(-2.3, 1.2); ax.set_xlim(-1.3, 10.9); ax.set_xticks([]); ax.set_yticks([]); ax.grid(False)
    plotting.save(fig, "f06_covarianzas")


if __name__ == "__main__":
    plotting.setup()
    for f in (f01_covariante, f02_hiperbolico_fisher, f03_karhunen_loeve, f04_browniano_esfera, f05_vol_geodesica, f06_covarianzas):
        f()
        print("ok", f.__name__)
