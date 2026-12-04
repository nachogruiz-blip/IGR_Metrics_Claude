"""Análisis funcional aplicado a procesos gaussianos y riesgo (apuntes, cap. 2 y 4).

* Operadores de covarianza como operadores integrales compactos y autoadjuntos en ``L²[0,T]``
  (teorema espectral, Mercer) y desarrollo de Karhunen–Loève (apuntes, §2.4–2.5).
* Espacio de Cameron–Martin y fórmula de Cameron–Martin–Girsanov (apuntes, §4.2).
* Representación dual de la medida de riesgo entrópica (Fenchel–Moreau / Donsker–Varadhan; §4.4).
"""
from __future__ import annotations

import numpy as np
from scipy.optimize import brentq


def brownian_kl_eigen(k, T: float = 1.0):
    """Autovalores ``λ_k = T²/((k−½)²π²)`` del operador ``(Kf)(t) = ∫ min(s,t) f(s) ds`` (apuntes, ej. 2.12)."""
    k = np.asarray(k, float)
    return T**2 / ((k - 0.5) ** 2 * np.pi**2)


def brownian_kl_basis(k, t, T: float = 1.0):
    """Autofunciones ``e_k(t) = √(2/T) sin((k−½)πt/T)``; devuelve array ``(len(k), len(t))``."""
    k = np.atleast_1d(np.asarray(k, float))[:, None]
    return np.sqrt(2 / T) * np.sin((k - 0.5) * np.pi * np.asarray(t, float)[None, :] / T)


def bridge_kl_eigen(k, T: float = 1.0):
    """Puente browniano, núcleo ``min(s,t) − st/T``: ``λ_k = T²/(k²π²)`` (apuntes, ej. 2.13)."""
    return T**2 / (np.asarray(k, float) ** 2 * np.pi**2)


def covariance_operator_eigen(kernel, T: float = 1.0, n: int = 400):
    """Autovalores/autofunciones de ``(Kf)(t) = ∫_0^T k(s,t) f(s) ds`` por Nyström (punto medio).

    Devuelve ``(λ, t, φ)`` con ``λ`` decreciente y ``φ[:, j]`` normalizada en ``L²[0,T]`` (apuntes, §2.4–2.5).
    """
    t = (np.arange(n) + 0.5) * T / n
    w = T / n
    K = kernel(t[:, None], t[None, :])
    lam, vec = np.linalg.eigh(w * K)
    order = np.argsort(lam)[::-1]
    return lam[order], t, vec[:, order] / np.sqrt(w)


def ou_kl_eigen(theta: float, T: float, n_eigen: int):
    """Autovalores de Karhunen–Loève del OU estacionario, ``k(s,t) = e^{−θ|s−t|}/(2θ)`` en ``[0,T]``.

    ``λ = 1/(θ² + ω²)`` con ``ω > 0`` raíz de ``(ω² − θ²) sin ωT − 2θω cos ωT = 0`` (apuntes, sol. B.2.2).
    """
    F = lambda w: (w**2 - theta**2) * np.sin(w * T) - 2 * theta * w * np.cos(w * T)
    grid = np.linspace(1e-9, (n_eigen + 2) * np.pi / T, 200 * (n_eigen + 2))
    vals = F(grid)
    roots = [brentq(F, a, b) for a, b, fa, fb in zip(grid[:-1], grid[1:], vals[:-1], vals[1:]) if fa * fb < 0]
    return 1 / (theta**2 + np.array(roots[:n_eigen]) ** 2)


def kl_brownian_paths(t, n_terms: int, n_paths: int, T: float = 1.0, rng=None):
    """Trayectorias de ``W`` por Karhunen–Loève truncado: ``W_t ≈ Σ_k √λ_k ξ_k e_k(t)`` (apuntes, teor. 2.11)."""
    rng = np.random.default_rng(rng)
    k = np.arange(1, n_terms + 1)
    xi = rng.standard_normal((n_paths, n_terms))
    return (xi * np.sqrt(brownian_kl_eigen(k, T))) @ brownian_kl_basis(k, t, T)


def cameron_martin_norm2(h, t):
    """``‖h‖²_H = ∫_0^T ḣ(s)² ds`` para ``h`` muestreada en la malla ``t`` (apuntes, def. 4.3)."""
    hdot = np.diff(h) / np.diff(t)
    return float(np.sum(hdot**2 * np.diff(t)))


def girsanov_expectation(F, h, t, n_paths: int, rng=None):
    """Estima ``E[F(W + h)]`` como ``E[F(W) exp(∫ḣ dW − ½‖h‖²_H)]`` (apuntes, teor. 4.4).

    ``F`` recibe trayectorias ``(n_paths, len(t))``. Devuelve ``(media, error estándar)``.
    """
    rng = np.random.default_rng(rng)
    dt = np.diff(t)
    dW = rng.standard_normal((n_paths, dt.size)) * np.sqrt(dt)
    W = np.concatenate([np.zeros((n_paths, 1)), np.cumsum(dW, axis=1)], axis=1)
    hdot = np.diff(h) / dt
    weight = np.exp(dW @ hdot - 0.5 * cameron_martin_norm2(h, t))
    y = F(W) * weight
    return float(y.mean()), float(y.std(ddof=1) / np.sqrt(n_paths))


def entropic_risk(X, gamma: float, p=None):
    """Medida de riesgo entrópica ``ρ(X) = γ⁻¹ log E[e^{−γX}]`` sobre una muestra (apuntes, prop. 4.8)."""
    X = np.asarray(X, float)
    p = np.full(X.size, 1 / X.size) if p is None else np.asarray(p, float)
    m = (-gamma * X).max()
    return float((m + np.log(np.sum(p * np.exp(-gamma * X - m)))) / gamma)


def entropic_dual(X, gamma: float, q, p=None):
    """Funcional dual ``E_Q[−X] − H(Q|P)/γ``; su supremo en ``Q`` es ``ρ(X)`` (apuntes, prop. 4.8)."""
    X, q = np.asarray(X, float), np.asarray(q, float)
    p = np.full(X.size, 1 / X.size) if p is None else np.asarray(p, float)
    mask = q > 0
    H = float(np.sum(q[mask] * np.log(q[mask] / p[mask])))
    return float(np.sum(q * -X) - H / gamma)


def entropic_optimal_measure(X, gamma: float, p=None):
    """Medida maximizante ``dQ*/dP ∝ e^{−γX}`` (apuntes, prop. 4.8)."""
    X = np.asarray(X, float)
    p = np.full(X.size, 1 / X.size) if p is None else np.asarray(p, float)
    w = p * np.exp(-gamma * X - (-gamma * X).max())
    return w / w.sum()


def cvar_rockafellar_uryasev(X, alpha: float):
    """``CVaR_α(X) = min_z { z + E[(−X − z)^+]/α }`` sobre la muestra (apuntes, sol. B.4.2).

    La función es convexa y lineal a trozos en ``z``: el mínimo se alcanza en un punto de la muestra de ``−X``.
    """
    L = -np.asarray(X, float)
    z = np.sort(L)
    vals = z + np.mean(np.maximum(L[None, :] - z[:, None], 0.0), axis=1) / alpha
    return float(vals.min())


def cvar_dual(X, alpha: float):
    """``CVaR_α(X) = sup { E_Q[−X] : dQ/dP ≤ 1/α }``: peso ``1/(αn)`` en las peores pérdidas (apuntes, sol. B.4.2)."""
    L = np.sort(-np.asarray(X, float))[::-1]
    n = L.size
    w = np.clip(1 / (alpha * n) * np.ones(n), 0, None)
    cum = np.cumsum(w)
    w = np.where(cum <= 1, w, np.maximum(1 - (cum - w), 0))  # recorta para que sume 1
    return float(np.sum(w * L))
