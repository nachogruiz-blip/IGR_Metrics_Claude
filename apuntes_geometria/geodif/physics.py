"""Física: relatividad especial y mecánica hamiltoniana (apuntes, cap. 9–10).

Signatura ``η = diag(−1, 1, 1, 1)``, ``c = 1``. Un cambio de sistema inercial ``x'^μ = Λ^μ_ν x^ν``
transforma los cuadrivectores (contravariantes) con ``Λ`` y los tensores covariantes con ``Λ^{−1}``.
"""
from __future__ import annotations

import numpy as np

ETA = np.diag([-1.0, 1.0, 1.0, 1.0])


def boost(beta):
    """Boost de Lorentz de velocidad ``β`` (vector de ℝ³, ``|β| < 1``) (apuntes, ec. (10.1))."""
    beta = np.asarray(beta, float)
    b2 = beta @ beta
    g = 1 / np.sqrt(1 - b2)
    L = np.eye(4)
    L[0, 0] = g
    L[0, 1:] = L[1:, 0] = -g * beta
    if b2 > 0:
        L[1:, 1:] += (g - 1) * np.outer(beta, beta) / b2
    return L


def field_tensor(E, B):
    """Tensor electromagnético covariante ``F_{μν}``: ``F_{0i} = −E_i``, ``F_{ij} = ε_{ijk} B_k`` (apuntes, §10.2)."""
    Ex, Ey, Ez = E
    Bx, By, Bz = B
    return np.array([[0, -Ex, -Ey, -Ez],
                     [Ex, 0, Bz, -By],
                     [Ey, -Bz, 0, Bx],
                     [Ez, By, -Bx, 0]], float)


def fields_from_tensor(F):
    """Inversa de :func:`field_tensor`: devuelve ``(E, B)``."""
    return -F[0, 1:], np.array([F[2, 3], F[3, 1], F[1, 2]])


def transform_covariant2(F, L):
    """``F'_{μν} = (Λ^{−1})^α_μ (Λ^{−1})^β_ν F_{αβ}``, es decir ``F' = Λ^{−T} F Λ^{−1}`` (apuntes, §10.2)."""
    Li = np.linalg.inv(L)
    return Li.T @ F @ Li


def field_invariants(F):
    """Invariantes ``½F_{μν}F^{μν} = B² − E²`` y ``E·B`` (apuntes, prop. 10.1)."""
    Fup = ETA @ F @ ETA
    E, B = fields_from_tensor(F)
    return 0.5 * float(np.sum(F * Fup)), float(E @ B)


def symplectic_euler(q, p, dVdq, dt: float, n: int, mass: float = 1.0):
    """Euler simpléctico ``p ← p − dt V'(q)``, ``q ← q + dt p/m`` (apuntes, §9.4). Vectorizado."""
    q, p = np.array(q, float), np.array(p, float)
    for _ in range(n):
        p = p - dt * dVdq(q)
        q = q + dt * p / mass
    return q, p


def explicit_euler(q, p, dVdq, dt: float, n: int, mass: float = 1.0):
    """Euler explícito (no simpléctico): no conserva el área de fase (apuntes, §9.4)."""
    q, p = np.array(q, float), np.array(p, float)
    for _ in range(n):
        q, p = q + dt * p / mass, p - dt * dVdq(q)
    return q, p


def leapfrog(q, p, dVdq, dt: float, n: int, mass: float = 1.0):
    """Störmer–Verlet: medio paso en ``p``, paso en ``q``, medio paso en ``p``. Simpléctico, orden 2 (apuntes, sol. B.9.3)."""
    q, p = np.array(q, float), np.array(p, float)
    for _ in range(n):
        p = p - 0.5 * dt * dVdq(q)
        q = q + dt * p / mass
        p = p - 0.5 * dt * dVdq(q)
    return q, p


def polar_boost_rotation(L):
    """Descomposición polar ``Λ = B R`` de una transformación de Lorentz ortócrona: ``B`` boost (simétrica), ``R`` rotación.

    Para el producto de dos boosts no paralelos, ``R ≠ I`` es la rotación de Thomas–Wigner (apuntes, sol. B.10.1).
    """
    u = L[:, 0]  # Λ e_0 = cuadrivelocidad del nuevo origen: fija el boost
    B = boost(-u[1:] / u[0])
    return B, np.linalg.solve(B, L)
