"""Cálculo estocástico con geometría (apuntes, cap. 12).

* Itô vs Stratonovich: la regla de la cadena de Stratonovich es la clásica, de ahí que sea la
  adecuada para escribir EDE en variedades (apuntes, §12.1).
* Movimiento browniano en la esfera ``S^{d−1} ⊂ ℝ^d``: ``dX = P(X) ∘ dW`` con ``P(x) = I − x xᵀ``;
  su generador es ``½Δ_{S^{d−1}}`` y ``E⟨X_t, x_0⟩ = e^{−(d−1)t/2}`` (apuntes, prop. 12.4).
* Una difusión ``dX = b dt + σ dW`` define la métrica ``g = (σσᵀ)⁻¹``: la matriz de difusión es
  *contravariante* (subir índices) y su inversa es la métrica (apuntes, §12.3).
"""
from __future__ import annotations

import numpy as np


def ito_vs_stratonovich_wdw(T: float, n_steps: int, n_paths: int, rng=None):
    """Sumas de Riemann de ``∫W dW`` en el extremo izquierdo (Itô) y en el punto medio (Stratonovich).

    Devuelve ``(W_T, ito, strat)``; límites ``(W_T² − T)/2`` y ``W_T²/2`` (apuntes, ej. 12.1).
    """
    rng = np.random.default_rng(rng)
    dW = rng.standard_normal((n_paths, n_steps)) * np.sqrt(T / n_steps)
    W = np.concatenate([np.zeros((n_paths, 1)), np.cumsum(dW, axis=1)], axis=1)
    ito = np.sum(W[:, :-1] * dW, axis=1)
    strat = np.sum(0.5 * (W[:, :-1] + W[:, 1:]) * dW, axis=1)
    return W[:, -1], ito, strat


def stratonovich_drift(b, sigma, dsigma):
    """Deriva de Stratonovich equivalente en 1D: ``b̃ = b − ½ σ σ'`` (apuntes, prop. 12.2)."""
    return b - 0.5 * sigma * dsigma


def sphere_brownian(x0, t_max: float, n_steps: int, n_paths: int, rng=None, return_path: bool = False):
    """Movimiento browniano en ``S^{d−1}`` por Euler proyectado (apuntes, alg. 12.5).

    Paso: ``X ← normaliza(X + P(X) ΔW)``. Vectorizado sobre trayectorias. Devuelve ``X_T``
    con forma ``(n_paths, d)`` o, si ``return_path``, la trayectoria ``(n_steps+1, n_paths, d)``.
    """
    rng = np.random.default_rng(rng)
    x0 = np.asarray(x0, float) / np.linalg.norm(x0)
    X = np.tile(x0, (n_paths, 1))
    dt = t_max / n_steps
    path = [X.copy()] if return_path else None
    for _ in range(n_steps):
        dW = rng.standard_normal(X.shape) * np.sqrt(dt)
        X = X + dW - X * np.sum(X * dW, axis=1, keepdims=True)
        X /= np.linalg.norm(X, axis=1, keepdims=True)
        if return_path:
            path.append(X.copy())
    return np.array(path) if return_path else X


def sphere_mean_cosine(t, d: int = 3):
    """``E⟨X_t, x_0⟩ = exp(−(d−1)t/2)`` para el browniano en ``S^{d−1}`` (apuntes, prop. 12.4)."""
    return np.exp(-(d - 1) * np.asarray(t, float) / 2)


def diffusion_metric(sigma):
    """Métrica inducida por la difusión: ``g = (σσᵀ)⁻¹`` (apuntes, def. 12.6)."""
    sigma = np.atleast_2d(np.asarray(sigma, float))
    return np.linalg.inv(sigma @ sigma.T)


def heat_kernel_1d_logratio(x, y, t, sigma: float = 1.0):
    """``−2t log p_t(x,y)`` del browniano ``σW``: tiende a ``d(x,y)² = (x−y)²/σ²`` (Varadhan, apuntes, teor. 12.8)."""
    logp = -((x - y) ** 2) / (2 * sigma**2 * t) - 0.5 * np.log(2 * np.pi * sigma**2 * t)
    return -2 * t * logp
