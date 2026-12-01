"""
Модель на бумаге: ценовая дуополия с линейным спросом.

Считает всё, что выведено в отчёте (report/, раздел «Модель»):
    спрос фирмы i:  q_i = a - b*p_i + d*p_j,  0 < d < b
    прибыль:        pi_i = (p_i - c) * q_i

    цена Нэша:      p_N = (a + b*c) / (2b - d)
    цена сговора:   p_M = (a + (b - d)*c) / (2(b - d))
    лучший ответ:   p_i = (a + b*c + d*p_j) / (2b)
    порог устойчивости сговора при grim trigger:
                    delta >= (pi_D - pi_M) / (pi_D - pi_N)

Запуск: python3 src/linear_duopoly.py
"""

A, B, D, C = 10.0, 2.0, 1.0, 1.0  # числовой пример из отчёта


def demand(p_i, p_j):
    return A - B * p_i + D * p_j


def profit(p_i, p_j):
    return (p_i - C) * demand(p_i, p_j)


def best_response(p_j):
    """Цена, максимизирующая прибыль при фиксированной цене соперника."""
    return (A + B * C + D * p_j) / (2 * B)


def nash_price():
    """Сначала производная по своей цене, потом симметрия p_i = p_j."""
    return (A + B * C) / (2 * B - D)


def collusive_price():
    """Сначала общая цена, потом максимум совместной прибыли."""
    return (A + (B - D) * C) / (2 * (B - D))


def delta_threshold():
    """Минимальный коэффициент дисконтирования, при котором сговор устойчив."""
    p_n, p_m = nash_price(), collusive_price()
    pi_n = profit(p_n, p_n)
    pi_m = profit(p_m, p_m)
    pi_d = profit(best_response(p_m), p_m)
    return (pi_d - pi_m) / (pi_d - pi_n)


if __name__ == "__main__":
    p_n, p_m = nash_price(), collusive_price()
    p_d = best_response(p_m)

    # проверка: цена Нэша — неподвижная точка лучшего ответа
    assert abs(best_response(p_n) - p_n) < 1e-12

    print(f"{'Ситуация':<38}{'Цена':>8}{'Спрос':>8}{'Прибыль':>10}")
    rows = [
        ("Равновесие Нэша", p_n, p_n),
        ("Сговор", p_m, p_m),
        ("Отклонился (лучший ответ на сговор)", p_d, p_m),
        ("Тот, кого подрезали", p_m, p_d),
    ]
    for name, p, rival in rows:
        print(f"{name:<38}{p:>8.3f}{demand(p, rival):>8.3f}{profit(p, rival):>10.3f}")

    d = delta_threshold()
    print(f"\nСговор с grim trigger устойчив при delta >= {d:.3f}")
    for delta in (0.4, 0.95):
        v_collude = profit(p_m, p_m) / (1 - delta)
        v_deviate = profit(p_d, p_m) + delta * profit(p_n, p_n) / (1 - delta)
        verdict = "сговор держится" if v_collude >= v_deviate else "выгоднее отклониться"
        print(f"delta = {delta}: сговор {v_collude:.2f}, отклонение {v_deviate:.2f} -> {verdict}")
