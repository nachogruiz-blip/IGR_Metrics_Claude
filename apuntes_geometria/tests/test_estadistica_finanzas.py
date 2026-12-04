"""Geometría de la información, estocástica y finanzas (apuntes, cap. 11–13)."""
import numpy as np

from geodif import finance as fi
from geodif import information as inf
from geodif import riemann as rg
from geodif import stochastic as st


def test_fisher_normal_cuadratura():
    x = np.linspace(-15, 15, 20001)
    np.testing.assert_allclose(inf.fisher_metric_1d(inf.normal_logpdf, [0.3, 1.4], x), inf.normal_fisher(0.3, 1.4), rtol=1e-6, atol=1e-9)


def test_fisher_curvatura_menos_un_medio():
    g = lambda th: inf.normal_fisher(th[0], th[1])
    assert np.isclose(rg.gaussian_curvature(g, [0.2, 1.3]), -0.5, rtol=1e-5)


def test_fisher_rao_geodesica_y_kl():
    g = lambda th: inf.normal_fisher(th[0], th[1])
    t, x, v = rg.geodesic(g, [0.0, 1.0], [1.0, 0.3] / np.sqrt(1 + 2 * 0.09), 1.2)
    assert np.isclose(inf.normal_fisher_rao(*x[0], *x[-1]), 1.2, rtol=1e-6)
    # KL ≈ ½ dθᵀ g dθ para desplazamientos pequeños
    d = np.array([1e-3, -2e-3])
    assert np.isclose(inf.kl_normal(0.1, 1.2, 0.1 + d[0], 1.2 + d[1]), 0.5 * d @ inf.normal_fisher(0.1, 1.2) @ d, rtol=1e-2)


def test_spd_fisher_es_medio_afin():
    rng = np.random.default_rng(1)
    M1, M2 = rng.normal(size=(2, 3, 3))
    S1, S2 = M1 @ M1.T + np.eye(3), M2 @ M2.T + np.eye(3)
    assert np.isclose(inf.spd_fisher_distance(S1, S2), fi.spd_distance(S1, S2) / np.sqrt(2))
    # 1D: coincide con Fisher–Rao de normales centradas
    assert np.isclose(inf.spd_fisher_distance(np.eye(1) * 1.0, np.eye(1) * 4.0), inf.normal_fisher_rao(0, 1, 0, 2))


def test_gradiente_natural_converge_mle():
    x = np.random.default_rng(4).normal(3.0, 0.5, 2000)
    nat = inf.natural_gradient_normal(x, [0.0, 2.0], lr=0.5, n_iter=60)
    np.testing.assert_allclose(nat[-1], [x.mean(), x.std()], rtol=1e-6)
    eu = inf.natural_gradient_normal(x, [0.0, 2.0], lr=0.05, n_iter=60, natural=False)
    assert np.linalg.norm(eu[-1] - [x.mean(), x.std()]) > np.linalg.norm(nat[-1] - [x.mean(), x.std()])


def test_ito_vs_stratonovich():
    WT, ito, strat = st.ito_vs_stratonovich_wdw(1.0, 2000, 2000, rng=5)
    np.testing.assert_allclose(strat, WT**2 / 2, atol=1e-12)  # identidad telescópica exacta
    err = ito - (WT**2 - 1) / 2
    assert abs(err.mean()) < 4 * err.std() / np.sqrt(err.size) + 1e-12 and err.std() < 0.05
    assert np.isclose(st.stratonovich_drift(0.1, 0.2 * 2.0, 0.2), 0.1 - 0.5 * 0.4 * 0.2)


def test_browniano_esfera():
    for d in (3, 4):
        X = st.sphere_brownian(np.eye(d)[0], 0.8, 800, 20_000, rng=6)
        np.testing.assert_allclose(np.linalg.norm(X, axis=1), 1)
        c = X[:, 0]
        assert abs(c.mean() - st.sphere_mean_cosine(0.8, d)) < 4 * c.std() / np.sqrt(c.size) + 3e-3


def test_metrica_difusion_y_varadhan():
    s = np.array([[0.3, 0.0], [0.1, 0.2]])
    np.testing.assert_allclose(st.diffusion_metric(s) @ (s @ s.T), np.eye(2), atol=1e-12)
    assert np.isclose(st.heat_kernel_1d_logratio(0.0, 1.5, 1e-6, 0.5), 1.5**2 / 0.25, rtol=1e-3)


def test_markowitz_covariante():
    rng = np.random.default_rng(7)
    mu = rng.normal(0.05, 0.03, 4)
    M = rng.normal(size=(4, 4)); S = 0.04 * (M @ M.T / 4 + np.eye(4))
    A = rng.normal(size=(4, 4)) + 2 * np.eye(4)  # ETFs / factores = carteras de los activos
    w = fi.markowitz(mu, S, 3.0)
    mu2, S2 = fi.repackage(mu, S, A)
    w2 = fi.markowitz(mu2, S2, 3.0)
    np.testing.assert_allclose(A @ w2, w)  # w' = A⁻¹ w: misma cartera física
    assert np.isclose(w2 @ mu2, w @ mu) and np.isclose(w2 @ S2 @ w2, w @ S @ w)
    # el paso de gradiente euclídeo no es covariante; el natural sí
    w0 = np.ones(4) / 4
    w0p = np.linalg.solve(A, w0)
    assert not np.allclose(A @ fi.naive_gradient_step(w0p, mu2, 0.1), fi.naive_gradient_step(w0, mu, 0.1))
    np.testing.assert_allclose(A @ fi.natural_gradient_step(w0p, mu2, S2, 0.1), fi.natural_gradient_step(w0, mu, S, 0.1))


def test_spd_invariancia_y_geodesica():
    rng = np.random.default_rng(8)
    M1, M2, P = rng.normal(size=(3, 3, 3))
    A, B = M1 @ M1.T + np.eye(3), M2 @ M2.T + np.eye(3)
    assert np.isclose(fi.spd_distance(P @ A @ P.T, P @ B @ P.T), fi.spd_distance(A, B))
    mid = fi.spd_geodesic(A, B, 0.5)
    assert np.isclose(np.linalg.det(mid), np.sqrt(np.linalg.det(A) * np.linalg.det(B)))
    assert np.isclose(fi.spd_distance(A, mid), 0.5 * fi.spd_distance(A, B))
    # Karcher de dos puntos = punto medio geodésico
    np.testing.assert_allclose(fi.spd_karcher_mean(np.array([A, B])), mid, rtol=1e-8)


def test_bbf_cev_y_constante():
    K = np.array([70.0, 90.0, 100.0, 115.0, 140.0])
    np.testing.assert_allclose(fi.bbf_implied_vol(lambda s: 0.2 + 0 * s, 100.0, K), 0.2)
    lv = lambda s: 0.25 * (s / 100.0) ** (0.5 - 1)
    got = fi.bbf_implied_vol(lv, 100.0, K)
    exp = np.where(K == 100, 0.25, fi.cev_bbf_closed(100.0, np.where(K == 100, 101, K), 0.25, 0.5))
    np.testing.assert_allclose(got, exp, rtol=1e-10)
    assert got[0] > got[2] > got[-1]  # sesgo negativo para β < 1


def test_sabr_geodesica_igual_hagan():
    K = np.linspace(0.5, 1.5, 9)
    np.testing.assert_allclose(fi.sabr_normal_vol_geodesic(1.0, K, 0.2, 0.6), fi.hagan_normal_vol_b0r0(1.0, K, 0.2, 0.6), rtol=1e-7)
