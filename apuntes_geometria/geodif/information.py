"""Geometría de la información (apuntes, cap. 11).

La métrica de Fisher ``g_{ij}(θ) = E_θ[∂_i log p · ∂_j log p]`` convierte una familia paramétrica en
una variedad riemanniana. Para la normal ``N(μ, σ²)``: ``ds² = (dμ² + 2 dσ²)/σ²``, un plano hiperbólico
de curvatura ``−1/2`` (apuntes, ej. 11.4).
"""
from __future__ import annotations

import numpy as np
from scipy.integrate import trapezoid


def fisher_metric_1d(logpdf, theta, x, h: float = 1e-5):
    """Fisher de una familia sobre ℝ por cuadratura en la malla ``x`` (apuntes, def. 11.1).

    ``logpdf(x, θ)`` debe aceptar ``x`` vectorial. La puntuación se deriva por diferencias centradas.
    """
    theta = np.asarray(theta, float)
    scores = []
    for i in range(theta.size):
        e = np.zeros_like(theta)
        e[i] = h
        scores.append((logpdf(x, theta + e) - logpdf(x, theta - e)) / (2 * h))
    S = np.array(scores)
    p = np.exp(logpdf(x, theta))
    return trapezoid(S[:, None, :] * S[None, :, :] * p, x, axis=-1)


def normal_logpdf(x, theta):
    """``log`` de la densidad ``N(μ, σ²)`` con ``θ = (μ, σ)``."""
    mu, s = theta
    return -0.5 * ((x - mu) / s) ** 2 - np.log(s) - 0.5 * np.log(2 * np.pi)


def normal_fisher(mu, sigma):
    """Fisher cerrada de ``N(μ, σ²)`` en ``(μ, σ)``: ``diag(1/σ², 2/σ²)`` (apuntes, ej. 11.4)."""
    return np.diag([1 / sigma**2, 2 / sigma**2])


def normal_fisher_rao(mu1, s1, mu2, s2):
    """Distancia de Fisher–Rao entre ``N(μ1,σ1²)`` y ``N(μ2,σ2²)`` (apuntes, prop. 11.5).

    Con ``u = μ/√2``, ``ds² = 2(du² + dσ²)/σ²`` ⇒ ``d = √2 · d_H((μ1/√2, σ1), (μ2/√2, σ2))``.
    """
    du2 = (mu1 - mu2) ** 2 / 2
    return np.sqrt(2) * np.arccosh(1 + (du2 + (s1 - s2) ** 2) / (2 * s1 * s2))


def kl_normal(mu1, s1, mu2, s2):
    """``KL(N(μ1,σ1²) ‖ N(μ2,σ2²))`` cerrada."""
    return np.log(s2 / s1) + (s1**2 + (mu1 - mu2) ** 2) / (2 * s2**2) - 0.5


def spd_fisher_distance(S1, S2):
    """Fisher–Rao entre ``N(0,Σ1)`` y ``N(0,Σ2)``: ``√(½ Σ log² λ_i)``, ``λ_i`` autovalores de ``Σ1⁻¹Σ2`` (apuntes, §11.5)."""
    lam = np.linalg.eigvals(np.linalg.solve(S1, S2)).real
    return float(np.sqrt(0.5 * np.sum(np.log(lam) ** 2)))


def natural_gradient_normal(x, theta0, lr: float = 0.5, n_iter: int = 50, natural: bool = True):
    """Ajuste por máxima verosimilitud de ``N(μ,σ²)`` con gradiente natural ``θ ← θ + η g⁻¹∇ℓ`` (apuntes, §11.6).

    Con ``natural=False`` usa el gradiente euclídeo ``θ ← θ + η ∇ℓ`` (no covariante). Devuelve la trayectoria.
    """
    x = np.asarray(x, float)
    th = np.asarray(theta0, float).copy()
    path = [th.copy()]
    for _ in range(n_iter):
        mu, s = th
        z = (x - mu) / s
        grad = np.array([np.mean(z) / s, np.mean(z**2 - 1) / s])  # ∇ (1/n) log L
        step = np.linalg.solve(normal_fisher(mu, s), grad) if natural else grad
        th = th + lr * step
        th[1] = max(th[1], 1e-8)
        path.append(th.copy())
    return np.array(path)
