# Алгоритмический сговор ценовых ИИ-агентов

*Algorithmic collusion of pricing AI agents: a review of 10 papers, an analytical duopoly model and a pricing-strategy tournament in Python. The report is in Russian.*

Могут ли самообучающиеся алгоритмы сами, без всякой договорённости, прийти к завышенным ценам? Calvano и соавторы (AER, 2020) показали, что два независимых Q-learning-агента выучивают стратегии с наказанием за отклонение, то есть ведут себя как картель. В этом репозитории — обзор литературы вокруг этого результата, простая модель, объясняющая механизм, и симуляция, которая его воспроизводит.

## Что внутри

| Часть | Файл | Что сделано |
|---|---|---|
| Обзор литературы | [`report/algorithmic_collusion_review_ru.pdf`](report/algorithmic_collusion_review_ru.pdf) | 10 работ: предшественник, развитие результата, критика, эмпирика, политика, LLM-агенты; моя позиция и открытый вопрос; сводная таблица |
| Модель на бумаге | [`src/linear_duopoly.py`](src/linear_duopoly.py) | цена Нэша, цена сговора и условие устойчивости сговора в дуополии с линейным спросом |
| Турнир стратегий | [`src/tournament.py`](src/tournament.py) | 5 ценовых стратегий, каждая против каждой, по 100 раундов |
| Среда Calvano | [`src/bertrand_logit.py`](src/bertrand_logit.py) | дуополия Бертрана с logit-спросом, цены Нэша и монополии, сетка из 15 цен для Q-learning-агентов |

## Главные результаты

- **Сговор выгоден, но в одноразовой игре неустойчив.** В модели цена сговора 5,5 выше цены Нэша 4, но подрезать соперника выгодно: 22,78 против 20,25.
- **В повторяющейся игре сговор держится, если будущее важно.** С наказанием grim trigger он устойчив при коэффициенте дисконтирования не ниже 0,53. При 0,4 отклониться выгоднее.
- **В турнире побеждают стратегии, которые наказывают:** tit-for-tat и grim trigger (19,34 за раунд). Последнее место у «всегда сговор» (17,90): его подрезают все.
- **Это тот же механизм, что у Calvano:** высокие цены держатся на угрозе наказания. Без памяти или при нетерпеливых агентах сговор у них разваливается.

## Модель

Спрос фирмы $i$ и прибыль:

$$q_i = a - b\,p_i + d\,p_j, \qquad \pi_i = (p_i - c)\,q_i, \qquad 0 < d < b$$

**Нэш:** каждая фирма максимизирует свою прибыль при фиксированной цене соперника, потом подставляется симметрия.

$$\frac{\partial \pi_i}{\partial p_i} = 0 \;\Rightarrow\; p^N = \frac{a + bc}{2b - d}$$

**Сговор:** фирмы назначают общую цену и максимизируют совместную прибыль.

$$p^M = \frac{a + (b - d)\,c}{2(b - d)}$$

**Устойчивость** при наказании «Нэш навсегда»:

$$\frac{\pi^M}{1-\delta} \ge \pi^D + \frac{\delta\,\pi^N}{1-\delta} \iff \delta \ge \frac{\pi^D - \pi^M}{\pi^D - \pi^N}$$

Числовой пример ($a = 10$, $b = 2$, $d = 1$, $c = 1$):

| Ситуация | Цена | Прибыль фирмы |
|---|---|---|
| Равновесие Нэша | 4 | 18 |
| Сговор | 5,5 | 20,25 |
| Отклонился (лучший ответ на 5,5) | 4,375 | 22,78 |
| Тот, кого подрезали | 5,5 | 15,19 |

## Турнир

Средняя прибыль за раунд, строка против столбца ([`results/tournament.txt`](results/tournament.txt)):

| | Нэш | Сговор | Grim | TFT | Жадный | Среднее |
|---|---|---|---|---|---|---|
| Tit-for-tat | 17,95 | 20,25 | 20,25 | 20,25 | 18,01 | **19,34** |
| Grim trigger | 17,95 | 20,25 | 20,25 | 20,25 | 18,01 | **19,34** |
| Жадный лучший ответ | 17,95 | 22,76 | 18,07 | 18,10 | 18,04 | 18,98 |
| Всегда Нэш | 18,00 | 22,50 | 18,05 | 18,05 | 18,05 | 18,93 |
| Всегда сговор | 13,50 | 20,25 | 20,25 | 20,25 | 15,24 | 17,90 |

Tit-for-tat и grim trigger совпали, потому что различаются только тем, прощают ли соперника, который подрезал и вернулся. Таких соперников и шума в турнире не было.

**Ограничения:** стратегии заданы заранее, а не выучены; нет шума; одна модель спроса; итог зависит от состава участников.

## Открытый вопрос

У Q-learning-агентов высокие цены держатся на выученной стратегии наказания. На чём они держатся у агентов на основе LLM (Fish и др., 2025): на такой же стратегии или на формулировке промпта и знаниях из предобучения? Проверка: тест принудительного отклонения с подсчётом наказаний в каждом запуске и промпты, где меняется только упоминание реакции конкурента.

## Запуск

```bash
pip install -r requirements.txt   # numpy и scipy нужны только для bertrand_logit.py
python3 src/linear_duopoly.py     # модель: цены, прибыли, порог устойчивости
python3 src/tournament.py         # турнир стратегий
python3 src/bertrand_logit.py     # среда Calvano: цены Нэша и монополии, сетка цен
```

Выводы всех трёх скриптов сохранены в [`results/`](results/).

## Что дальше

- Q-learning-агенты в среде с logit-спросом: репликация Calvano и тест принудительного отклонения.
- Тот же дизайн с LLM-агентами на открытых моделях.
- Перебор условий среды: частота смены цен, наблюдаемость, асимметрия издержек.

## Литература

1. Abada I., Lambin X. (2023). Artificial Intelligence: Can Seemingly Collusive Outcomes Be Avoided? *Management Science*, 69(9), 5042–5065. [doi:10.1287/mnsc.2022.4623](https://doi.org/10.1287/mnsc.2022.4623)
2. Asker J., Fershtman C., Pakes A. (2022). Artificial Intelligence, Algorithm Design, and Pricing. *AEA Papers and Proceedings*, 112, 452–456. [doi:10.1257/pandp.20221059](https://doi.org/10.1257/pandp.20221059)
3. Assad S., Clark R., Ershov D., Xu L. (2024). Algorithmic Pricing and Competition: Empirical Evidence from the German Retail Gasoline Market. *Journal of Political Economy*, 132(3), 723–771. [doi:10.1086/726906](https://doi.org/10.1086/726906)
4. Calvano E., Calzolari G., Denicolò V., Pastorello S. (2020). Artificial Intelligence, Algorithmic Pricing, and Collusion. *American Economic Review*, 110(10), 3267–3297. [doi:10.1257/aer.20190623](https://doi.org/10.1257/aer.20190623)
5. Calvano E., Calzolari G., Denicolò V., Pastorello S. (2021). Algorithmic collusion with imperfect monitoring. *International Journal of Industrial Organization*, 79, 102712. [doi:10.1016/j.ijindorg.2021.102712](https://doi.org/10.1016/j.ijindorg.2021.102712)
6. den Boer A., Meylahn J. M., Schinkel M. P. (2026). Artificial Collusion: Examining Supracompetitive Pricing by Q-Learning Algorithms. *Management Science*, published online. [doi:10.1287/mnsc.2024.08557](https://doi.org/10.1287/mnsc.2024.08557)
7. Fish S., Gonczarowski Y. A., Shorrer R. I. (2025). Algorithmic Collusion by Large Language Models. [arXiv:2404.00806v3](https://arxiv.org/abs/2404.00806v3)
8. Johnson J. P., Rhodes A., Wildenbeest M. (2023). Platform Design When Sellers Use Pricing Algorithms. *Econometrica*, 91(5), 1841–1879. [doi:10.3982/ECTA19978](https://doi.org/10.3982/ECTA19978)
9. Klein T. (2021). Autonomous algorithmic collusion: Q-learning under sequential pricing. *RAND Journal of Economics*, 52(3), 538–558. [doi:10.1111/1756-2171.12383](https://doi.org/10.1111/1756-2171.12383)
10. Waltman L., Kaymak U. (2008). Q-learning agents in a Cournot oligopoly model. *Journal of Economic Dynamics and Control*, 32(10), 3275–3293. [repub.eur.nl/pub/15935](https://repub.eur.nl/pub/15935)

## Автор

Василий Снижко, 2 курс ФКН НИУ ВШЭ. Работа выросла из тестового задания к исследовательскому проекту на ФКН. GitHub: [@datniceb](https://github.com/datniceb)

Лицензия MIT.
