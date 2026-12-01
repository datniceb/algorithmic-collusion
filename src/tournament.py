"""
Турнир пяти простых ценовых стратегий в повторяющейся дуополии.

Модель (та же, что в модели на бумаге):
    спрос фирмы i:   q_i = 10 - 2*p_i + p_j
    издержки:        c = 1 за единицу
    прибыль:         pi_i = (p_i - c) * q_i
    Нэш:             p = 4,   прибыль 18
    сговор:          p = 5.5, прибыль 20.25

Каждая стратегия играет с каждой (включая копию себя) T раундов.
Итог — средняя прибыль за раунд.
"""

C = 1.0
P_NASH = 4.0
P_COLL = 5.5
T = 100  # число раундов в одной встрече


def profit(p_me, p_rival):
    q = max(0.0, 10 - 2 * p_me + p_rival)
    return (p_me - C) * q


def best_response(p_rival):
    # из условия d(pi_i)/d(p_i) = 0:  p_i = (10 + 2c + p_j) / 4
    return (10 + 2 * C + p_rival) / 4


# Стратегия: функция (мои прошлые цены, прошлые цены соперника) -> цена сейчас

def always_nash(my_hist, rival_hist):
    return P_NASH


def always_collude(my_hist, rival_hist):
    return P_COLL


def grim_trigger(my_hist, rival_hist):
    # сговор, пока соперник ни разу не снизил цену; потом Нэш навсегда
    if any(p < P_COLL for p in rival_hist):
        return P_NASH
    return P_COLL


def tit_for_tat(my_hist, rival_hist):
    # начинаем со сговора, дальше повторяем прошлую цену соперника
    if not rival_hist:
        return P_COLL
    return rival_hist[-1]


def myopic_best_response(my_hist, rival_hist):
    # «жадный»: лучший ответ на прошлую цену соперника, о будущем не думает
    if not rival_hist:
        return P_COLL
    return best_response(rival_hist[-1])


STRATEGIES = {
    "Всегда Нэш": always_nash,
    "Всегда сговор": always_collude,
    "Grim trigger": grim_trigger,
    "Tit-for-tat": tit_for_tat,
    "Жадный лучший ответ": myopic_best_response,
}


def play_match(strat_a, strat_b, rounds=T):
    hist_a, hist_b = [], []
    total_a = total_b = 0.0
    for _ in range(rounds):
        pa = strat_a(hist_a, hist_b)
        pb = strat_b(hist_b, hist_a)
        total_a += profit(pa, pb)
        total_b += profit(pb, pa)
        hist_a.append(pa)
        hist_b.append(pb)
    return total_a / rounds, total_b / rounds


def run_tournament():
    names = list(STRATEGIES)
    matrix = {a: {} for a in names}  # matrix[a][b] = средняя прибыль a против b
    for a in names:
        for b in names:
            matrix[a][b], _ = play_match(STRATEGIES[a], STRATEGIES[b])

    width = 21
    print("Средняя прибыль за раунд (строка против столбца):\n")
    print(" " * width + "".join(f"{b[:12]:>13}" for b in names))
    for a in names:
        print(f"{a:<{width}}" + "".join(f"{matrix[a][b]:>13.2f}" for b in names))

    print("\nИтоговый рейтинг (средняя по всем соперникам):\n")
    scores = {a: sum(matrix[a].values()) / len(names) for a in names}
    for place, (a, s) in enumerate(sorted(scores.items(), key=lambda x: -x[1]), 1):
        print(f"{place}. {a:<{width}} {s:.2f}")


if __name__ == "__main__":
    run_tournament()
