"""Comprobaciones numéricas de las soluciones del apéndice B."""
import numpy as np

from geodif import finance as fi
from geodif import functional as fa
from geodif import physics as ph


def test_ou_karhunen_loeve():
    th, T = 1.5, 2.0
    lam, _, _ = fa.covariance_operator_eigen(lambda s, t: np.exp(-th * np.abs(s - t)) / (2 * th), T=T, n=800)
    np.testing.assert_allclose(fa.ou_kl_eigen(th, T, 6), lam[:6], rtol=2e-3)


def test_cvar_dual_igual_rockafellar_uryasev():
    X = np.random.default_rng(9).standard_t(4, 997)
    for a in (0.01, 0.05, 0.1, 0.37):
        assert np.isclose(fa.cvar_rockafellar_uryasev(X, a), fa.cvar_dual(X, a), atol=1e-12)


def test_modelo_un_periodo_politopo():
    # S0 = 100, S1 ∈ {80, 100, 120}: medidas martingala q = (a, 1−2a, a); call K=100 vale 20a ∈ (0, 10)
    S1, call = np.array([80.0, 100, 120]), np.array([0.0, 0, 20])
    for a in (0.01, 0.25, 0.49):
        q = np.array([a, 1 - 2 * a, a])
        assert np.isclose(q @ S1, 100) and np.isclose(q @ call, 20 * a)
    # superreplicación: ½ acción − 40 en efectivo, coste 10, domina el pago
    assert np.all(0.5 * S1 - 40 >= call) and np.isclose(0.5 * 100 - 40, 10)


def test_thomas_wigner_y_doppler():
    L = ph.boost([0.6, 0, 0]) @ ph.boost([0, 0.5, 0])
    np.testing.assert_allclose(L.T @ ph.ETA @ L, ph.ETA, atol=1e-12)
    assert not np.allclose(L, L.T)  # los boosts son simétricos: el producto no es un boost
    B, R = ph.polar_boost_rotation(L)
    np.testing.assert_allclose(B @ R, L, atol=1e-12)
    np.testing.assert_allclose(R[0], [1, 0, 0, 0], atol=1e-12)
    np.testing.assert_allclose(R[1:, 1:] @ R[1:, 1:].T, np.eye(3), atol=1e-12)
    assert abs(R[1, 2]) > 1e-3  # rotación de Wigner no trivial
    # Doppler: covector de onda k_μ = (−ω, k) → k' = k Λ^{-1}
    beta, w, k = np.array([0.3, 0.2, 0.0]), 2.0, np.array([1.0, -0.5, 0.7])
    kp = np.r_[-w, k] @ np.linalg.inv(ph.boost(beta))
    g = 1 / np.sqrt(1 - beta @ beta)
    assert np.isclose(-kp[0], g * (w - beta @ k))


def test_leapfrog_simplectico_orden2():
    dV = lambda q: q
    cols = [np.array(ph.leapfrog(q, p, dV, 0.1, 50)) for q, p in ((1.0, 0.0), (0.0, 1.0))]
    assert np.isclose(np.linalg.det(np.array(cols).T), 1.0, atol=1e-12)
    errs = []
    for dt in (0.1, 0.05):
        q, p = ph.leapfrog(1.0, 0.0, dV, dt, int(round(2.0 / dt)))
        errs.append(abs(q - np.cos(2.0)))
    assert 3.5 < errs[0] / errs[1] < 4.5


def test_regla_mitad_pendiente():
    s0, beta, S0 = 0.25, 0.5, 100.0
    lv = lambda s: s0 * (s / S0) ** (beta - 1)
    h = 1e-4
    k = np.log(S0) + np.array([-h, h])
    slope_imp = np.diff(fi.bbf_implied_vol(lv, S0, np.exp(k)))[0] / (2 * h)
    slope_loc = (beta - 1) * s0  # dσ_loc/dlog S en S0
    assert np.isclose(slope_imp, slope_loc / 2, rtol=1e-6)


def test_poisson_fisher_y_sharpe():
    lam = 3.7
    x = np.arange(0, 80)
    from scipy.stats import poisson
    p = poisson.pmf(x, lam)
    assert np.isclose(np.sum(p * (x / lam - 1) ** 2), 1 / lam)           # g(λ) = 1/λ
    assert np.isclose(np.sum(p * (x - lam) ** 2), lam)                   # g(log λ) = λ
    assert np.isclose(np.sum(p * ((x / lam - 1) * np.sqrt(lam)) ** 2), 1)  # g(2√λ) = 1
    rng = np.random.default_rng(10)
    mu = rng.normal(0.05, 0.02, 3); M = rng.normal(size=(3, 3)); S = M @ M.T / 3 + 0.01 * np.eye(3)
    A = rng.normal(size=(3, 3)) + 2 * np.eye(3)
    w = fi.markowitz(mu, S)
    sharpe = lambda w, mu, S: w @ mu / np.sqrt(w @ S @ w)
    mu2, S2 = fi.repackage(mu, S, A)
    assert np.isclose(sharpe(w, mu, S), np.sqrt(mu @ np.linalg.solve(S, mu)))
    assert np.isclose(sharpe(fi.markowitz(mu2, S2), mu2, S2), sharpe(w, mu, S))
    for _ in range(20):  # Cauchy–Schwarz: ninguna cartera supera la tangente
        assert sharpe(rng.normal(size=3), mu, S) <= sharpe(w, mu, S) + 1e-12
