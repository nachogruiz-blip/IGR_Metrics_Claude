"""Álgebra multilineal: vectores contravariantes y covariantes (apuntes, cap. 5).

Convención: un cambio de base viene dado por una matriz invertible ``A`` cuyas *columnas* son los
vectores de la base nueva expresados en la antigua, ``e'_j = A^i_j e_i`` (apuntes, ec. (5.1)).
Entonces

* componentes de un vector (contravariantes):  ``v'^j = (A^{-1})^j_i v^i``,
* componentes de un covector (covariantes):    ``α'_j = α_i A^i_j``,
* tensor métrico (2 veces covariante):         ``g'_{kl} = A^i_k A^j_l g_{ij}``,
* métrica inversa (2 veces contravariante):    ``g'^{kl} = (A^{-1})^k_i (A^{-1})^l_j g^{ij}``.

Las funciones aceptan lotes: el último eje (o los dos últimos) son los índices tensoriales.
"""
from __future__ import annotations

import numpy as np


def vector_components(v, A):
    """Componentes contravariantes en la base nueva: ``v' = A^{-1} v`` (apuntes, prop. 5.1)."""
    return np.linalg.solve(A, np.asarray(v, float).T).T


def covector_components(alpha, A):
    """Componentes covariantes en la base nueva: ``α' = α A`` (apuntes, prop. 5.1)."""
    return np.asarray(alpha, float) @ A


def bilinear_components(g, A):
    """Tensor ``(0,2)`` en la base nueva: ``g' = Aᵀ g A`` (apuntes, ec. (5.3))."""
    return A.T @ np.asarray(g, float) @ A


def inverse_bilinear_components(ginv, A):
    """Tensor ``(2,0)`` en la base nueva: ``g'^{-1} = A^{-1} g^{-1} A^{-T}`` (apuntes, ec. (5.3))."""
    Ainv = np.linalg.inv(A)
    return Ainv @ np.asarray(ginv, float) @ Ainv.T


def pairing(alpha, v):
    """Contracción ``α(v) = α_i v^i``: invariante bajo cambios de base (apuntes, ec. (5.2))."""
    return np.einsum("...i,...i->...", alpha, v)


def lower(v, g):
    """Bajar el índice (isomorfismo musical ♭): ``v_i = g_{ij} v^j`` (apuntes, §5.4)."""
    return np.einsum("ij,...j->...i", g, v)


def raise_(alpha, g):
    """Subir el índice (♯): ``α^i = g^{ij} α_j`` (apuntes, §5.4)."""
    return np.linalg.solve(g, np.asarray(alpha, float).T).T


def wedge2(a, b):
    """Producto exterior de dos covectores: ``(a∧b)_{ij} = a_i b_j − a_j b_i`` (apuntes, §5.5)."""
    return np.multiply.outer(a, b) - np.multiply.outer(b, a)
