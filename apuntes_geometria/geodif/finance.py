"""Aplicaciones financieras de la geometría (apuntes, cap. 13).

* Carteras: posiciones contravariantes, rentabilidades esperadas covariantes, covarianza tensor
  ``(0,2)``; Markowitz ``w = γ⁻¹ Σ⁻¹ μ`` es covariante (sube un índice) (apuntes, §13.1).
* Matrices de covarianza como variedad riemanniana (métrica afín-invariante) (apuntes, §13.2).
* Volatilidad implícita a vencimiento corto = distancia geodésica: fórmula BBF para volatilidad
  local y fórmula de Hagan para SABR ``β = 0, ρ = 0`` en el plano hiperbólico (apuntes, §13.3–13.4).
"""
from __future__ import annotations

import numpy as np
from scipy.linalg import expm, logm, sqrtm
from scipy.optimize import minimize_scalar

from .riemann import hyperbolic_distance


# --- carteras -------------------------------------------------------------------------------------

def markowitz(mu, Sigma, gamma: float = 1.0):
    """Cartera media-varianza sin restricciones ``w^i = γ⁻¹ Σ^{ij} μ_j`` (apuntes, prop. 13.1)."""
    return np.linalg.solve(Sigma, mu) / gamma


def repackage(mu, Sigma, A):
    """Activos nuevos = carteras de los antiguos (columnas de ``A``): ``μ' = Aᵀμ``, ``Σ' = AᵀΣA`` (apuntes, §13.1)."""
    A = np.asarray(A, float)
    return A.T @ mu, A.T @ Sigma @ A


def naive_gradient_step(w, mu, eta: float):
    """Paso «euclídeo» ``w + η μ``: suma un covector a un vector, *no* es covariante (apuntes, obs. 13.2)."""
    return w + eta * mu


def natural_gradient_step(w, mu, Sigma, eta: float):
    """Paso covariante ``w + η Σ⁻¹ μ`` (gradiente respecto a la métrica de riesgo; apuntes, obs. 13.2)."""
    return w + eta * np.linalg.solve(Sigma, mu)


# --- variedad de matrices de covarianza ------------------------------------------------------------

def _sym(M):
    return 0.5 * (M + M.T)


def spd_distance(A, B):
    """Distancia afín-invariante ``‖log(A^{−½} B A^{−½})‖_F`` (apuntes, prop. 13.4)."""
    lam = np.linalg.eigvals(np.linalg.solve(A, B)).real
    return float(np.sqrt(np.sum(np.log(lam) ** 2)))


def spd_geodesic(A, B, t: float):
    """Geodésica ``γ(t) = A^{½}(A^{−½} B A^{−½})^t A^{½}`` (apuntes, prop. 13.4)."""
    Ah = sqrtm(A).real
    Aih = np.linalg.inv(Ah)
    M = _sym(Aih @ B @ Aih)
    return _sym(Ah @ expm(t * logm(M).real) @ Ah)


def spd_karcher_mean(mats, n_iter: int = 50, tol: float = 1e-12):
    """Media de Fréchet/Karcher de matrices SPD (iteración de punto fijo; apuntes, §13.2)."""
    X = np.mean(mats, axis=0)
    for _ in range(n_iter):
        Xh = sqrtm(X).real
        Xih = np.linalg.inv(Xh)
        T = np.mean([logm(_sym(Xih @ S @ Xih)).real for S in mats], axis=0)
        X = _sym(Xh @ expm(T) @ Xh)
        if np.linalg.norm(T) < tol:
            break
    return X


# --- volatilidad implícita y geodésicas -----------------------------------------------------------

_GL_X, _GL_W = np.polynomial.legendre.leggauss(64)


def bbf_implied_vol(local_vol, S0: float, K):
    """Límite ``T→0`` de la volatilidad implícita con volatilidad local ``dS/S = σ(S) dW`` (BBF).

    ``σ_BS(K) = |log(K/S0)| / d(S0,K)`` con ``d(S0,K) = |∫_{log S0}^{log K} dy/σ(e^y)|`` la distancia
    geodésica de la métrica ``ds² = dy²/σ²`` (apuntes, teor. 13.5). Vectorizada en ``K``.
    """
    K = np.atleast_1d(np.asarray(K, float))
    y0, y1 = np.log(S0), np.log(K)
    mid, half = 0.5 * (y0 + y1), 0.5 * (y1 - y0)
    nodes = mid[:, None] + half[:, None] * _GL_X[None, :]
    dist = np.abs(half * np.sum(_GL_W / local_vol(np.exp(nodes)), axis=1))
    atm = np.abs(half) < 1e-12
    out = np.empty_like(K)
    out[~atm] = 2 * np.abs(half[~atm]) / dist[~atm]
    out[atm] = local_vol(np.array([S0]))[0]
    return out


def cev_bbf_closed(S0: float, K, sigma0: float, beta: float):
    """BBF cerrada para CEV ``σ(S) = σ0 (S/S0)^{β−1}`` (apuntes, ej. 13.6)."""
    K = np.asarray(K, float)
    d = S0 ** (beta - 1) * (K ** (1 - beta) - S0 ** (1 - beta)) / ((1 - beta) * sigma0)
    return np.log(K / S0) / d


def sabr_normal_vol_geodesic(F0: float, K, alpha0: float, nu: float):
    """SABR ``β=0, ρ=0`` a vencimiento corto: ``σ_N = |K−F0| / dist((F0,α0), {F=K})`` (apuntes, teor. 13.7).

    La métrica ``g = a⁻¹`` es ``(dF² + dα²/ν²)/α²``: plano hiperbólico de curvatura ``−ν²``. La distancia
    a la recta ``{F = K}`` se minimiza numéricamente sobre el volatilidad final ``α``.
    """
    K = np.atleast_1d(np.asarray(K, float))
    out = np.empty_like(K)
    p = np.array([F0, alpha0 / nu])
    for i, k in enumerate(K):
        if abs(k - F0) < 1e-14:
            out[i] = alpha0
            continue
        res = minimize_scalar(lambda la: hyperbolic_distance(p, np.array([k, np.exp(la) / nu])),
                              bracket=(np.log(alpha0) - 1, np.log(alpha0) + 1), tol=1e-12)
        out[i] = abs(k - F0) / (res.fun / nu)
    return out


def hagan_normal_vol_b0r0(F0: float, K, alpha0: float, nu: float):
    """Orden cero de Hagan para ``β=0, ρ=0``: ``σ_N = α0 ζ / arcsinh ζ``, ``ζ = ν(K−F0)/α0``."""
    K = np.asarray(K, float)
    z = nu * (K - F0) / alpha0
    with np.errstate(invalid="ignore", divide="ignore"):
        r = np.where(np.abs(z) < 1e-12, 1.0, z / np.arcsinh(z))
    return alpha0 * r
