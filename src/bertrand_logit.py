"""
Шаг 1. Среда: дуополия Бертрана с логит-спросом (как в Calvano et al., 2020).

Две фирмы одновременно назначают цены. Покупатель выбирает товар фирмы 1,
товар фирмы 2 или ничего не покупает. Чем дешевле товар, тем больше его доля.
"""

import numpy as np
from scipy.optimize import brentq, minimize_scalar

# Параметры из статьи Calvano et al. (2020)
A = np.array([2.0, 2.0])  # "качество" товаров a_i
A0 = 0.0                  # привлекательность варианта "ничего не покупать"
C = np.array([1.0, 1.0])  # себестоимость c_i
MU = 0.25                 # насколько товары взаимозаменяемы (меньше -> сильнее конкуренция)


def demand(prices):
    """Доля покупателей у каждой фирмы (логит-спрос)."""
    prices = np.asarray(prices, dtype=float)
    utilities = np.exp((A - prices) / MU)
    return utilities / (utilities.sum() + np.exp(A0 / MU))


def profit(prices):
    """Прибыль каждой фирмы: (цена - себестоимость) * спрос."""
    prices = np.asarray(prices, dtype=float)
    return (prices - C) * demand(prices)


def nash_price():
    """
    Цена конкурентного равновесия (Нэша): ни одной фирме не выгодно
    в одиночку менять цену. Для логит-спроса условие оптимума такое:
        p = c + mu / (1 - q(p)),
    ищем симметричное p, при котором оно выполняется.
    """
    def gap(p):
        q = demand([p, p])[0]
        return p - (C[0] + MU / (1.0 - q))

    return brentq(gap, C[0], C[0] + 5.0)


def monopoly_price():
    """Цена полного сговора: максимизируем суммарную прибыль двух фирм."""
    result = minimize_scalar(
        lambda p: -profit([p, p]).sum(),
        bounds=(C[0], C[0] + 5.0),
        method="bounded",
    )
    return result.x


def price_grid(m=15, xi=0.1):
    """
    Дискретная сетка цен для агентов: m точек, покрывающих отрезок
    от цены Нэша до монопольной цены с небольшим запасом xi с каждой стороны.
    """
    p_n, p_m = nash_price(), monopoly_price()
    width = p_m - p_n
    return np.linspace(p_n - xi * width, p_m + xi * width, m)


if __name__ == "__main__":
    p_n, p_m = nash_price(), monopoly_price()
    print(f"Цена Нэша:          {p_n:.4f}, прибыль одной фирмы {profit([p_n, p_n])[0]:.4f}")
    print(f"Монопольная цена:   {p_m:.4f}, прибыль одной фирмы {profit([p_m, p_m])[0]:.4f}")
    print("Сетка цен:", np.round(price_grid(), 3))
