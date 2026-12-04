"""Geometría riemanniana numérica a partir de una métrica en coordenadas (apuntes, cap. 6–7).

La métrica se da como función ``metric(x) -> (n, n)``. Las derivadas se calculan por diferencias
centradas, así que todo vale para cualquier métrica suave (esfera, plano hiperbólico, Schwarzschild,
métrica de Fisher...). Convenios (apuntes, §7.2–7.4):

* ``Γ^k_{ij} = ½ g^{kl}(∂_i g_{jl} + ∂_j g_{il} − ∂_l g_{ij})``  → array ``G[k, i, j]``;
* ``R^l_{ijk} = ∂_j Γ^l_{ik} − ∂_k Γ^l_{ij} + Γ^l_{jm}Γ^m_{ik} − Γ^l_{km}Γ^m_{ij}``, es decir
  ``R(∂_j, ∂_k)∂_i = R^l_{ijk} ∂_l``                                → array ``R[l, i, j, k]``;
* ``Ric_{ik} = R^l_{ilk}``, ``Scal = g^{ik} Ric_{ik}``; en dimensión 2, ``K = Scal / 2``.
"""
from __future__ import annotations

import numpy as np
from scipy.integrate import solve_ivp


def _partials(f, x, h):
    """``∂_m f(x)`` por diferencias centradas; devuelve array con el índice ``m`` delante."""
    x = np.asarray(x, float)
    out = []
    for m in range(x.size):
        e = np.zeros_like(x)
        e[m] = h
        out.append((np.asarray(f(x + e)) - np.asarray(f(x - e))) / (2 * h))
    return np.array(out)


def metric_from_embedding(f, h: float = 1e-6):
    """Métrica inducida (pull-back) ``g = Jᵀ J`` por una inmersión ``f: U ⊂ ℝⁿ → ℝᴺ`` (apuntes, ej. 7.1)."""
    def g(x):
        J = _partials(f, x, h).T  # (N, n)
        return J.T @ J
    return g


def christoffel(metric, x, h: float = 1e-5):
    """Símbolos de Christoffel de Levi-Civita ``G[k, i, j] = Γ^k_{ij}`` (apuntes, teor. 7.2)."""
    dg = _partials(metric, x, h)  # dg[l, i, j] = ∂_l g_ij
    ginv = np.linalg.inv(metric(np.asarray(x, float)))
    gamma_low = 0.5 * (np.einsum("ijl->lij", dg) + np.einsum("jil->lij", dg) - dg)  # [l, i, j]
    # gamma_low[l,i,j] = ½(∂_i g_jl + ∂_j g_il − ∂_l g_ij)
    return np.einsum("kl,lij->kij", ginv, gamma_low)


def riemann_tensor(metric, x, h: float = 1e-4, h_inner: float = 1e-5):
    """Tensor de curvatura ``R[l, i, j, k] = R^l_{ijk}`` (apuntes, def. 7.6)."""
    G = christoffel(metric, x, h_inner)
    dG = _partials(lambda y: christoffel(metric, y, h_inner), x, h)  # dG[m, l, i, k] = ∂_m Γ^l_ik
    term1 = np.einsum("jlik->lijk", dG)          # ∂_j Γ^l_{ik}
    term2 = np.einsum("klij->lijk", dG)          # ∂_k Γ^l_{ij}
    term3 = np.einsum("ljm,mik->lijk", G, G)     # Γ^l_{jm} Γ^m_{ik}
    term4 = np.einsum("lkm,mij->lijk", G, G)     # Γ^l_{km} Γ^m_{ij}
    return term1 - term2 + term3 - term4


def ricci_tensor(metric, x, **kw):
    """``Ric_{ik} = R^l_{ilk}`` (apuntes, §7.4)."""
    return np.einsum("lilk->ik", riemann_tensor(metric, x, **kw))


def scalar_curvature(metric, x, **kw):
    """``Scal = g^{ik} Ric_{ik}`` (apuntes, §7.4)."""
    return float(np.einsum("ik,ik->", np.linalg.inv(metric(np.asarray(x, float))), ricci_tensor(metric, x, **kw)))


def gaussian_curvature(metric, x, **kw):
    """Curvatura de Gauss de una superficie: ``K = Scal/2`` (apuntes, §7.4)."""
    return 0.5 * scalar_curvature(metric, x, **kw)


def geodesic(metric, x0, v0, t_max: float, n: int = 200, h: float = 1e-5):
    """Integra ``ẍ^k + Γ^k_{ij} ẋ^i ẋ^j = 0`` (apuntes, ec. (7.4)). Devuelve ``(t, x, v)``."""
    x0 = np.asarray(x0, float)
    d = x0.size

    def rhs(_, y):
        x, v = y[:d], y[d:]
        return np.concatenate([v, -np.einsum("kij,i,j->k", christoffel(metric, x, h), v, v)])

    t = np.linspace(0.0, t_max, n)
    sol = solve_ivp(rhs, (0.0, t_max), np.concatenate([x0, v0]), t_eval=t, rtol=1e-10, atol=1e-12)
    return sol.t, sol.y[:d].T, sol.y[d:].T


def parallel_transport(metric, curve, dcurve, v0, t_max: float, n: int = 200, h: float = 1e-5):
    """Transporte paralelo ``V̇^k + Γ^k_{ij} ẋ^i V^j = 0`` a lo largo de ``curve(t)`` (apuntes, §7.3)."""
    def rhs(t, V):
        return -np.einsum("kij,i,j->k", christoffel(metric, curve(t), h), dcurve(t), V)

    t = np.linspace(0.0, t_max, n)
    sol = solve_ivp(rhs, (0.0, t_max), np.asarray(v0, float), t_eval=t, rtol=1e-10, atol=1e-12)
    return sol.t, sol.y.T


def laplace_beltrami(f, metric, x, h: float = 1e-4):
    """``Δ_g f = g^{ij}(∂_i∂_j f − Γ^k_{ij} ∂_k f)`` (apuntes, prop. 7.9)."""
    x = np.asarray(x, float)
    grad = _partials(f, x, h)
    hess = _partials(lambda y: _partials(f, y, h), x, h)
    G = christoffel(metric, x)
    ginv = np.linalg.inv(metric(x))
    return float(np.einsum("ij,ij->", ginv, hess - np.einsum("kij,k->ij", G, grad)))


# --- métricas de ejemplo (apuntes, ej. 7.1 y §10.3) ------------------------------------------

def sphere_metric(r: float = 1.0):
    """Esfera de radio ``r`` en coordenadas ``(θ, φ)``: ``ds² = r²(dθ² + sin²θ dφ²)``."""
    return lambda x: np.diag([r**2, (r * np.sin(x[0])) ** 2])


def hyperbolic_metric(c: float = 1.0):
    """Semiplano de Poincaré ``(x, y), y > 0``: ``ds² = (dx² + dy²)/(c² y²)`` (curvatura ``−c²``)."""
    return lambda x: np.eye(2) / (c * x[1]) ** 2


def hyperbolic_distance(p, q):
    """Distancia en el semiplano de Poincaré (``c = 1``): ``arccosh(1 + |p−q|²/(2 p_y q_y))``."""
    p, q = np.asarray(p, float), np.asarray(q, float)
    return np.arccosh(1 + np.sum((p - q) ** 2, axis=-1) / (2 * p[..., 1] * q[..., 1]))


def schwarzschild_metric(M: float = 1.0):
    """Schwarzschild ``(t, r, θ, φ)``, ``G = c = 1``, signatura ``(−,+,+,+)`` (apuntes, §10.3)."""
    def g(x):
        _, r, th, _ = x
        f = 1 - 2 * M / r
        return np.diag([-f, 1 / f, r**2, (r * np.sin(th)) ** 2])
    return g
