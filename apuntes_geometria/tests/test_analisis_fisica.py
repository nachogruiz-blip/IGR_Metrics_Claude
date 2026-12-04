"""Análisis funcional y física (apuntes, cap. 2, 4, 9, 10)."""
import numpy as np

from geodif import functional as fa
from geodif import physics as ph


def test_nystrom_browniano_y_puente():
    lam, t, phi = fa.covariance_operator_eigen(lambda s, u: np.minimum(s, u), T=2.0, n=600)
    np.testing.assert_allclose(lam[:5], fa.brownian_kl_eigen(np.arange(1, 6), 2.0), rtol=2e-3)
    # autofunción (salvo signo)
    e1 = fa.brownian_kl_basis([1], t, 2.0)[0]
    assert abs(abs(np.mean(phi[:, 0] * e1) * 2.0) - 1) < 1e-3
    lamb, _, _ = fa.covariance_operator_eigen(lambda s, u: np.minimum(s, u) - s * u, n=600)
    np.testing.assert_allclose(lamb[:5], fa.bridge_kl_eigen(np.arange(1, 6)), rtol=2e-3)


def test_traza_mercer():
    # Σ λ_k = ∫ k(t,t) dt = T²/2 (operador de clase traza)
    k = np.arange(1, 200_001)
    assert np.isclose(fa.brownian_kl_eigen(k, 1.5).sum(), 1.5**2 / 2, rtol=1e-5)


def test_karhunen_loeve_covarianza():
    t = np.array([0.3, 0.7, 1.0])
    W = fa.kl_brownian_paths(t, 200, 40_000, rng=1)
    C = np.cov(W.T)
    se = np.sqrt(2 / 40_000) * np.outer(np.sqrt(t), np.sqrt(t))
    assert np.all(np.abs(C - np.minimum.outer(t, t)) < 4 * se + 2e-3)  # + sesgo de truncamiento


def test_cameron_martin_girsanov():
    t = np.linspace(0, 1, 201)
    h = 0.8 * t**2
    assert np.isclose(fa.cameron_martin_norm2(h, t), 0.64 * 4 / 3, rtol=1e-4)
    m, se = fa.girsanov_expectation(lambda W: W[:, -1] ** 2, h, t, 100_000, rng=2)
    assert abs(m - (1 + 0.8**2)) < 4 * se


def test_riesgo_entropico_dual():
    X = np.random.default_rng(3).normal(0.05, 0.2, 5000)
    gam = 3.0
    rho = fa.entropic_risk(X, gam)
    Q = fa.entropic_optimal_measure(X, gam)
    assert np.isclose(fa.entropic_dual(X, gam, Q), rho, atol=1e-12)
    # cualquier otra medida da un valor menor (supremo)
    for s in range(5):
        q = np.random.default_rng(s).dirichlet(np.ones(X.size))
        assert fa.entropic_dual(X, gam, q) <= rho
    # normal: ρ = −m + γ s²/2
    assert np.isclose(rho, -X.mean() + gam * X.var() / 2, atol=5e-3)


def test_lorentz_metrica_y_campos():
    L = ph.boost([0.3, -0.4, 0.5])
    np.testing.assert_allclose(L.T @ ph.ETA @ L, ph.ETA, atol=1e-12)
    x = np.array([2.0, 0.3, -1.0, 0.7])
    assert np.isclose(x @ ph.ETA @ x, (L @ x) @ ph.ETA @ (L @ x))
    E, B = np.array([0.2, 1.0, -0.4]), np.array([0.5, 0.1, 0.3])
    F = ph.field_tensor(E, B)
    F2 = ph.transform_covariant2(F, L)
    np.testing.assert_allclose(ph.field_invariants(F2), ph.field_invariants(F), atol=1e-12)
    assert np.isclose(ph.field_invariants(F)[0], B @ B - E @ E)


def test_boost_campo_electrico_puro():
    beta, Ey = 0.6, 1.0
    g = 1 / np.sqrt(1 - beta**2)
    E2, B2 = ph.fields_from_tensor(ph.transform_covariant2(ph.field_tensor([0, Ey, 0], [0, 0, 0]), ph.boost([beta, 0, 0])))
    np.testing.assert_allclose(E2, [0, g * Ey, 0], atol=1e-12)
    np.testing.assert_allclose(B2, [0, 0, -g * beta * Ey], atol=1e-12)


def test_euler_simplectico_conserva_area():
    # oscilador armónico; el flujo discreto es lineal: su jacobiano se obtiene con la base canónica
    dV = lambda q: q
    def jac(step):
        cols = [np.array(step(q, p, dV, 0.1, 50)) for q, p in ((1.0, 0.0), (0.0, 1.0))]
        return np.array(cols).T
    assert np.isclose(np.linalg.det(jac(ph.symplectic_euler)), 1.0, atol=1e-12)
    assert np.linalg.det(jac(ph.explicit_euler)) > 1.5  # (1 + dt²)^n
