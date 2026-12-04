"""Tensores y geometría riemanniana (apuntes, cap. 5–7 y 10)."""
import numpy as np
import pytest

from geodif import riemann as rg
from geodif import tensors as tn

RNG = np.random.default_rng(0)
A = RNG.normal(size=(3, 3)) + 3 * np.eye(3)
G = (lambda M: M @ M.T + np.eye(3))(RNG.normal(size=(3, 3)))


def test_contraccion_invariante():
    v, a = RNG.normal(size=3), RNG.normal(size=3)
    assert np.isclose(tn.pairing(tn.covector_components(a, A), tn.vector_components(v, A)), tn.pairing(a, v))


def test_norma_invariante_y_musical():
    v = RNG.normal(size=3)
    v2, G2 = tn.vector_components(v, A), tn.bilinear_components(G, A)
    assert np.isclose(v2 @ G2 @ v2, v @ G @ v)
    # bajar y luego cambiar de base = cambiar de base y luego bajar
    np.testing.assert_allclose(tn.covector_components(tn.lower(v, G), A), tn.lower(v2, G2))
    np.testing.assert_allclose(tn.raise_(tn.lower(v, G), G), v)
    np.testing.assert_allclose(tn.inverse_bilinear_components(np.linalg.inv(G), A), np.linalg.inv(G2))


def test_lotes_y_wedge():
    V = RNG.normal(size=(5, 3))
    np.testing.assert_allclose(tn.vector_components(V, A), (np.linalg.inv(A) @ V.T).T)
    a, b = RNG.normal(size=3), RNG.normal(size=3)
    W = tn.wedge2(a, b)
    np.testing.assert_allclose(W, -W.T)
    # (a∧b) se transforma como tensor (0,2)
    np.testing.assert_allclose(tn.bilinear_components(W, A), tn.wedge2(a @ A, b @ A), atol=1e-12)


@pytest.mark.parametrize("r", [1.0, 2.5])
def test_curvatura_esfera(r):
    assert np.isclose(rg.gaussian_curvature(rg.sphere_metric(r), [0.9, 0.3]), 1 / r**2, rtol=1e-5)


def test_curvatura_hiperbolica_y_plana():
    assert np.isclose(rg.gaussian_curvature(rg.hyperbolic_metric(), [0.2, 1.3]), -1, rtol=1e-5)
    assert np.isclose(rg.gaussian_curvature(rg.hyperbolic_metric(2.0), [0.2, 0.7]), -4, rtol=1e-5)
    polar = lambda x: np.diag([1.0, x[0] ** 2])
    assert abs(rg.gaussian_curvature(polar, [1.7, 0.4])) < 1e-5


def test_christoffel_esfera():
    th = 0.7
    G_ = rg.christoffel(rg.sphere_metric(), [th, 0.1])
    assert np.isclose(G_[0, 1, 1], -np.sin(th) * np.cos(th))
    assert np.isclose(G_[1, 0, 1], 1 / np.tan(th)) and np.isclose(G_[1, 1, 0], 1 / np.tan(th))


def test_metrica_inducida_esfera():
    emb = lambda x: np.array([np.sin(x[0]) * np.cos(x[1]), np.sin(x[0]) * np.sin(x[1]), np.cos(x[0])])
    g = rg.metric_from_embedding(emb)
    np.testing.assert_allclose(g(np.array([0.8, 1.1])), rg.sphere_metric()(np.array([0.8, 1.1])), atol=1e-8)


def test_geodesica_esfera_circulo_maximo():
    # sale del ecuador en dirección no trivial: debe quedar en el plano por el origen y conservar rapidez
    t, x, v = rg.geodesic(rg.sphere_metric(), [np.pi / 2, 0.0], [0.6, 0.8], 3.0)
    P = np.c_[np.sin(x[:, 0]) * np.cos(x[:, 1]), np.sin(x[:, 0]) * np.sin(x[:, 1]), np.cos(x[:, 0])]
    nrm = np.cross(P[0], P[10]); nrm /= np.linalg.norm(nrm)
    assert np.max(np.abs(P @ nrm)) < 1e-6
    speed2 = v[:, 0] ** 2 + np.sin(x[:, 0]) ** 2 * v[:, 1] ** 2
    assert np.max(np.abs(speed2 - 1)) < 1e-7


def test_geodesica_hiperbolica_minimiza():
    t, x, v = rg.geodesic(rg.hyperbolic_metric(), [0.0, 1.0], [0.6, 0.8], 1.5)
    assert np.isclose(rg.hyperbolic_distance(x[0], x[-1]), 1.5, rtol=1e-6)


def test_holonomia_esfera():
    th0 = 1.0
    curve = lambda t: np.array([th0, t])
    dcurve = lambda t: np.array([0.0, 1.0])
    t, V = rg.parallel_transport(rg.sphere_metric(), curve, dcurve, [1.0, 0.0], 2 * np.pi)
    # base ortonormal (e_θ, e_φ / sin θ): ángulo de holonomía = 2π(1 − cos θ0) = área encerrada · K
    u = np.array([V[-1, 0], np.sin(th0) * V[-1, 1]])
    ang = np.arctan2(u[1], u[0])
    assert np.isclose(np.cos(ang), np.cos(2 * np.pi * (1 - np.cos(th0))), atol=1e-6)
    assert np.isclose(np.linalg.norm(u), 1, atol=1e-8)


def test_laplace_beltrami_esfera():
    f = lambda x: np.cos(x[0])  # armónico esférico de grado 1
    for x in ([0.6, 0.2], [1.9, -1.0]):
        assert np.isclose(rg.laplace_beltrami(f, rg.sphere_metric(), x), -2 * np.cos(x[0]), atol=1e-5)


def test_schwarzschild_ricci_plano():
    Ric = rg.ricci_tensor(rg.schwarzschild_metric(1.0), [0.0, 6.0, 1.1, 0.3])
    assert np.max(np.abs(Ric)) < 1e-5
    R = rg.riemann_tensor(rg.schwarzschild_metric(1.0), [0.0, 6.0, 1.1, 0.3])
    assert np.max(np.abs(R)) > 1e-3  # curvado pero Ricci-plano (vacío)
