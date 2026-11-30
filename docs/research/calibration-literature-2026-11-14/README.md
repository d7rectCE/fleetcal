# Карта литературы: калибровка, парк, неопределённость опоры

14.11.2026. Рабочая карта поиска и методов. Не новый научный отчёт, не исчерпывающий поиск и не доказательство новизны.

Сохранено 38 библиографических карточек. В снимке OpenAlex — 22 записей, 1 повтор версии; индексный список не равен числу всех цитирований.

## Навигация

- [Разнообразие методик, детекторов и реестр нюансов](OPTIONS_AND_COVERAGE.md) — уточнение пользователя: тема фиксирована, методики свободны; сначала широта гипотез, затем точность.
- [Сравнение полного метода и продукта](METHOD_COMPARISON.md).
- [Кандидаты на вклад и решение после E–H](RESEARCH_DIRECTIONS.md).
- [Машиночитаемый каталог](catalogue.json): методы, ограничения, роль, глубина чтения.
- [Снимок OpenAlex](openalex_citations.json): URL запроса, фактическое время получения, полные метаданные.
- [Исходные содержательные карточки](curated_works.json).
- [Пять дополнительных источников для альтернативных методик](options_sources.json): сезонность, GLR и MOSUM; ограничения чтения указаны отдельно, в число 38 основной карты не включены.

## Границы этой фиксации

Карточки primary_sections означают чтение выбранных разделов, а не всей работы. Для metadata_only метод сознательно не приписан по одному названию. DOI и ссылки позволяют продолжить чтение. Ни одна новая запись отсюда автоматически не переносится в официальный обзор: для этого нужен paper-reader с evidence.csv/refs.csv и проверкой источников. Старые read_depth основного обзора не повышены.

Эта карта не меняет гипотезы/пороги активной очереди и не запускает расчёты. E03 и продукт остаются последующими этапами.

## Карточки методов

### capizzi2009: Bootstrap-based design of residual control charts

Giovanna Capizzi; Guido Masarotto. Год: 2009. [Источник](https://www.research.unipd.it/handle/11577/2450625). Чтение: `primary_abstract`.

**Метод:** AR-sieve; бутстреп распределения времени до тревоги с учётом оценённых параметров; стохастическая аппроксимация порогов для GLR/CUSUM/EWMA.

**Условия:** AR(infinity) представление процесса; детали алгоритма и предположений полного текста ещё не проверены.

**Проверенное место и ограничения:** Не только ARL: использование квантилей RL подтверждено цитирующими Zago2024 (§3.3 / PDF p.17) и Zago2025jss (PDF p.13). Это косвенное свидетельство о статье 2009, не чтение её алгоритма.

**Для fleetcal:** Главный предшественник. Получить законно доступный полный текст; воспроизвести процедуру до заявления отличий.

### mancenido2012: An AR-Sieve Bootstrap Control Chart for Autocorrelated Process Data

Michelle Mancenido; Erniel Barrios. Год: 2012. [Источник](https://onlinelibrary.wiley.com/doi/abs/10.1002/qre.1253). Чтение: `primary_abstract`.

**Метод:** AR-sieve карта для исходных наблюдений, а не только модельных остатков; сравнение RL и false alarm rate.

**Условия:** Distribution-free заявлено для определённого класса линейных моделей, не произвольной зависимости; near-nonstationarity — исследованные авторами условия.

**Проверенное место и ограничения:** Не проверены точные параметры экспериментов, редкие уровни и соответствие slow-null fleetcal.

**Для fleetcal:** Приоритетное чтение для E01D/E; online 2011, выпуск 2012.

### gandy2013: Guaranteed Conditional Performance of Control Charts via Bootstrap Methods

Axel Gandy; Jan Terje Kvaløy. Год: 2013. [Источник](https://arxiv.org/pdf/1111.4180). Чтение: `primary_sections`.

**Метод:** Перевыборка Phase I с переоценкой параметров; односторонняя корректировка порога для условного качества с высокой вероятностью; критерии ARL и hitting probability.

**Условия:** Базовая постановка — независимые наблюдения; асимптотические условия. Вероятность плохой опоры не равна целевому E[V].

**Проверенное место и ограничения:** PDF pp.2–3: среднее по опорам не защищает отдельную опору; Algorithm 1: учёт оценивания. Не установлена валидность при нашей зависимости и q=.0005.

**Для fleetcal:** Сильная базовая линия для E/G; уже есть в основном обзоре, требуется углубить чтение.

### spcadjust2017: spcadjust: An R Package for Adjusting for Estimation Error in Control Charts

Axel Gandy; Jan Terje Kvaløy. Год: 2017. [Источник](https://journal.r-project.org/articles/RJ-2017-014/). Чтение: `primary_sections`.

**Метод:** Реализация условной bootstrap-коррекции: Shewhart/CUSUM/EWMA, линейная и логистическая регрессия, параметрическая и непараметрическая перевыборка.

**Условия:** Применимость наследует предположения выбранной карты и схемы перевыборки.

**Проверенное место и ограничения:** Наличие пакета не означает поддержку зависимых ошибок или гарантию E[V] fleetcal.

**Для fleetcal:** Использовать как воспроизводимый baseline, не переизобретать общую коррекцию.

### weiss2018: Guaranteed conditional ARL performance in the presence of autocorrelation

Christian H. Weiß; Detlef Steuer; Carsten Jentsch; Murat Caner Testik. Год: 2018. [Источник](https://www.sciencedirect.com/science/article/abs/pii/S0167947318301798). Чтение: `primary_abstract`.

**Метод:** Bootstrap-коррекция условного ARL при оценивании параметров автокоррелированного процесса; пример AR(1), карта индивидуальных наблюдений; обсуждается AR(p).

**Условия:** Критерий conditional ARL, не непосредственно вероятность максимума CUSUM за 720 ч.

**Проверенное место и ограничения:** Проверены аннотация и авторские слайды; полный журнальный алгоритм не разобран.

**Для fleetcal:** Обязательный baseline по неопределённости зависимой опоры.

### capizzi2016: Efficient control chart calibration by simulated stochastic approximation

Giovanna Capizzi; Guido Masarotto. Год: 2016. [Источник](https://www.tandfonline.com/doi/full/10.1080/0740817X.2015.1055392). Чтение: `primary_abstract`.

**Метод:** Стохастическая аппроксимация порогов; инициализация, адаптивный шаг, остановка, несколько карт, параллельные вычисления; R-код.

**Условия:** Нужен механизм симуляции нулевого процесса; оптимизация сама не исправляет неверный генератор.

**Проверенное место и ограничения:** Не подтверждены применимость к q=.0005 при оценённой опоре и стоимость такого режима.

**Для fleetcal:** Вычислительный baseline; online 2015, выпуск 2016.

### zago2024: Optimal constrained design of control charts using stochastic approximations

Daniele Zago; Giovanna Capizzi; Peihua Qiu. Год: 2024. [Источник](https://users.phhp.ufl.edu/pqiu/research/ZagoCQ24.pdf). Чтение: `primary_sections`.

**Метод:** Двухэтапная стохастическая оптимизация настройки и порога под целевой сдвиг с ограничением на нулевой RL; SPSA и SA; Julia.

**Условия:** Цель задаётся сценарием изменения и распределением симулируемых данных.

**Проверенное место и ограничения:** PDF p.17: квантили RL у Capizzi2009; p.34: несколько карт не рассмотрены, оставлены на будущее. Не приписывать статье joint fleet design.

**Для fleetcal:** Baseline выбора k при одинаковом фактическом уровне, не готовая fleet-гарантия.

### zago2025_bisection: An improved bisection-type algorithm for control chart calibration

Daniele Zago; Giovanna Capizzi; Peihua Qiu. Год: 2025. [Источник](https://users.phhp.ufl.edu/pqiu/research/ZagoCQ25.pdf). Чтение: `primary_sections`.

**Метод:** Модифицированный поиск бисекцией без заранее заданного интервала; расширение на несколько карт; сравнение с SA; Julia.

**Условия:** Ускорение расчёта характеристик RL при доступном генераторе; не доказательство корректности неизвестной модели ошибок.

**Проверенное место и ограничения:** Введение и экспериментальные разделы: алгоритмическая калибровка, не подтверждение редких хвостов fleetcal.

**Для fleetcal:** Baseline вычислительной стоимости, если выберем ускорение.

### zago2025_jss: StatisticalProcessMonitoring.jl: A General Framework for Statistical Process Monitoring in Julia

Daniele Zago. Год: 2025. [Источник](https://www.jstatsoft.org/article/download/v113i07/4706). Чтение: `primary_sections`.

**Метод:** Расширяемый пакет карт, автоматическая настройка порогов и гиперпараметров, joint design, разные характеристики RL.

**Условия:** Генератор и критерий должны соответствовать задаче; наличие кода не даёт универсальной гарантии на неизвестном DGP.

**Проверенное место и ограничения:** PDF pp.5–7 и 13: критерии и joint design; p.13 ссылается на Capizzi2009 для квантилей RL.

**Для fleetcal:** Программный предшественник; 28.07.2025 по странице издателя (индекс хранит 01.01).

### zago2025_mixed: A general framework for monitoring mixed data

Daniele Zago; Zibo Tian; Giovanna Capizzi; Peihua Qiu. Год: 2025. [Источник](https://users.phhp.ufl.edu/pqiu/research/ZagoTCQ25.pdf). Чтение: `primary_sections`.

**Метод:** Преобразование категориальных и порядковых признаков в числовые, преобразование распределения и декорреляция; мониторинг смешанных данных.

**Условия:** Иная целевая постановка: смешанные многомерные наблюдения.

**Проверенное место и ограничения:** Просмотрены аннотация/введение и ссылка на Capizzi2009 как свидетельство проблем нарушенных предположений.

**Для fleetcal:** Контекст, не первоочередной baseline для абсолютной ошибки.

### kreiss2011: On the range of validity of the autoregressive sieve bootstrap

Jens-Peter Kreiss; Efstathios Paparoditis; Dimitris N. Politis. Год: 2011. [Источник](https://arxiv.org/abs/1201.6211). Чтение: `primary_abstract`.

**Метод:** Теория границ валидности AR-sieve; зависимость применимости от статистики и моментов процесса.

**Условия:** Не универсальная валидность для любой статистики стационарного ряда.

**Проверенное место и ограничения:** Не выводить из невалидности отдельных статистик доказательство провала именно нашего конечногоризонтного максимума.

**Для fleetcal:** Обосновывает необходимость отдельных проверок abs/GARCH; журнальный 2011, arXiv 2012.

### volterra2020: Volterra bootstrap: Resampling higher-order statistics for strictly stationary univariate time series

Natalia Sirotko-Sibirskaya; Matthias O. Franz; Thorsten Dickhaus. Год: 2020. [Источник](https://arxiv.org/html/2010.10071). Чтение: `primary_sections`.

**Метод:** Нелинейное Volterra-представление и оценивание через полиномиальные ядра для воспроизведения зависимостей высших порядков.

**Условия:** Предположения о представимости процесса; одной стационарности недостаточно.

**Проверенное место и ограничения:** В рассмотренных симуляциях n=100, R=200, B=250; не валидация уровня .0005. Не обещает автоматически исправить GARCH.

**Для fleetcal:** Запасное направление после F, слишком широкий новый метод для текущего закрытия этапа.

### cavaliere2024: Bootstrap Inference in the Presence of Bias

Giuseppe Cavaliere; Sílvia Gonçalves; Morten Ørregaard Nielsen; Edoardo Zanelli. Год: 2024. [Источник](https://arxiv.org/html/2208.02028). Чтение: `primary_sections`.

**Метод:** Prepivoting: оценивание распределения bootstrap p и повторная калибровка, включая двойной bootstrap.

**Условия:** Теоремы требуют конкретных предположений на предельные распределения и совместную ошибку смещения.

**Проверенное место и ограничения:** §3, Assumptions 1–2, Theorems 3.1–3.2. Не доказано, что предположения выполнены для fleetcal; асимптотика не равна точности редкого хвоста.

**Для fleetcal:** Теоретический родственник E01G, не гарантия его успеха.

### berkes2006: On discriminating between long-range dependence and changes in mean

István Berkes; Lajos Horváth; Piotr Kokoszka; Qi-Man Shao. Год: 2006. [Источник](https://arxiv.org/abs/math/0607803). Чтение: `primary_sections`.

**Метод:** Оценка точки изменения CUSUM, разделение ряда и анализ статистик частей для различения сдвига и long-range dependence.

**Условия:** Ретроспективная процедура и специальные предположения.

**Проверенное место и ограничения:** Наша медленная AR-компонента short-memory при фиксированном phi<1; не называть её LRD.

**Для fleetcal:** Ориентир диагностики; не объявлять slow и drift принципиально неразличимыми.

### chatterjee2009: Distribution-free cumulative sum control charts using bootstrap-based control limits

Snigdhansu Chatterjee; Peihua Qiu. Год: 2009. [Источник](https://users.phhp.ufl.edu/pqiu/research/bootstrap.pdf). Чтение: `primary_sections`.

**Метод:** Последовательность CUSUM-порогов, зависящих от времени с последнего обнуления; bootstrap для неизвестного распределения.

**Условия:** Независимые наблюдения; distribution-free не означает устойчивость к автокорреляции.

**Проверенное место и ограничения:** Просмотрены аннотация и постановка; уже есть в основном обзоре.

**Для fleetcal:** Предшественник общей bootstrap-калибровки CUSUM, не решение зависимого fleet-хвоста.

### bastian2025: Monitoring Time Series for Relevant Changes

Patrick Bastian; Tim Kutta; Rupsa Basu; Holger Dette. Год: 2025. [Источник](https://arxiv.org/html/2509.01756v1). Чтение: `primary_sections`.

**Метод:** Гипотеза о среднем внутри коридора ±Delta относительно опоры; последовательный Hölder-type мониторинг с локализацией изменений и bootstrap-границами.

**Условия:** Assumption 2.1: стационарный центрированный шум, конечная long-run variance и сильная аппроксимация; асимптотика по опоре.

**Проверенное место и ограничения:** §2: составной H0(Delta); §3: alpha=.05, 600 выборок, 100 bootstrap-повторов. Это не проверка .0005.

**Для fleetcal:** Формализация допуска; обещание <=10 п.п. потери мощности отсюда не следует.

### does2020: On the design of control charts with guaranteed conditional performance under estimated parameters

Ronald J. M. M. Does; Rob Goedhart; William H. Woodall. Год: 2020. [Источник](https://onlinelibrary.wiley.com/doi/full/10.1002/qre.2658). Чтение: `primary_sections`.

**Метод:** Обзор bias/exceedance probability критериев, параметрических и непараметрических коррекций conditional performance.

**Условия:** Разделяет ошибки модели и оценки параметров; преимущественно Shewhart/EWMA/CUSUM.

**Проверенное место и ограничения:** §1: practitioner-to-practitioner variability; §6: зависимость и обновление опоры. Обзорная работа, не первичное доказательство методов других авторов.

**Для fleetcal:** Навигация по предшественникам для направления неопределённости.

### berger1994: P Values Maximized Over a Confidence Set for the Nuisance Parameter

Roger L. Berger; Dennis D. Boos. Год: 1994. [Источник](https://www.tandfonline.com/doi/abs/10.1080/01621459.1994.10476836). Чтение: `primary_abstract`.

**Метод:** Максимизация p по доверительному множеству мешающих параметров с поправкой на непокрытие.

**Условия:** Нужны валидное доверительное множество и p при фиксированном параметре; полный текст в этом поиске недоступен.

**Проверенное место и ограничения:** Предшественник общей идеи защиты от неопределённости; точные условия переноса на нашу процедуру ещё не установлены.

**Для fleetcal:** Не объявлять max-over-parameters новой идеей; до реализации прочитать полный текст.

### goedhart2019: Nonparametric control of the conditional performance in statistical process monitoring

Авторский список требует сверки. Год: 2019. [Источник](https://www.tandfonline.com/doi/full/10.1080/00224065.2019.1611352). Чтение: `primary_excerpt`.

**Метод:** Непараметрический контроль условного качества; рассмотрение необходимой опоры и ошибки оценки распределения.

**Условия:** Полная постановка и авторский список ещё не сверены.

**Проверенное место и ограничения:** Доступен индексированный издательский фрагмент; не использовать для точных гарантий.

**Для fleetcal:** Проверить прежде заявления новизны диагностики достаточности опоры.

### dandapanthula2025: Multiple testing in multi-stream sequential change detection

Sanjit Dandapanthula; Aaditya Ramdas. Год: 2025. [Источник](https://arxiv.org/html/2501.04130v1). Чтение: `primary_sections`.

**Метод:** e-detectors + e-d-Bonferroni/e-d-BH/e-d-Holm, меры EOP и отдельные режимы Type-I контроля.

**Условия:** См. ограничение чтения и первичный источник.

**Проверенное место и ограничения:** §7 и §9: EOP требует e-detector относительно общей фильтрации; не заменяет наш E[V] за календарный период.

**Для fleetcal:** Предшественник из уже существующего обзора; добавлен для сравнения всей системы.

### hu2025: MLOps Monitoring at Scale for Digital Platforms

Yu Jeffrey Hu; Jeroen Rombouts; Ines Wilms. Год: 2025. [Источник](https://arxiv.org/html/2504.16789v1). Чтение: `primary_sections`.

**Метод:** MLMA: тест потерь, адаптивная опорная пачка, автоматизированное переобучение и инженер в цикле.

**Условия:** См. ограничение чтения и первичный источник.

**Проверенное место и ограничения:** Просмотрены постановка/описание framework. Бюджет E[V] по парку в просмотренных разделах не установлен; не объявлять доказанным отсутствие всех форм коррекции.

**Для fleetcal:** Предшественник из уже существующего обзора; добавлен для сравнения всей системы.

### kojadinovic2020: Nonparametric sequential change-point detection for multivariate time series based on empirical distribution functions

Ivan Kojadinovic; Ghislain Verdier. Год: 2020. [Источник](https://arxiv.org/abs/2004.12322). Чтение: `existing_project_evidence`.

**Метод:** Последовательная непараметрическая статистика для многомерных временных рядов на основе эмпирических функций распределения; зависимый bootstrap.

**Условия:** См. ограничение чтения и первичный источник.

**Проверенное место и ограничения:** В основном реестре partial; не универсальная теорема для произвольного готового детектора. Алгоритм заново не прочитан.

**Для fleetcal:** Предшественник из уже существующего обзора; добавлен для сравнения всей системы.

### mathieu2020panel: Nonparametric robust monitoring of time series panel data

Sophie Mathieu; Rainer von Sachs; Véronique Delouille; Laure Lefèvre; Christian Ritter. Год: 2020. [Источник](https://arxiv.org/pdf/2010.11826). Чтение: `primary_sections`.

**Метод:** Панель зависимых рядов; медиана общего сигнала, IC-pool, оценка регулярных компонент; блочный bootstrap и CUSUM.

**Условия:** См. ограничение чтения и первичный источник.

**Проверенное место и ограничения:** PDF pp.7–10: общая компонента; Appendix A / Algorithm 1: калибровка под ARL. Прямой технический предшественник панели, не исключать из сравнения из-за иной предметной области.

**Для fleetcal:** Предшественник из уже существующего обзора; добавлен для сравнения всей системы.

### podkopaev2022: Tracking the risk of a deployed model and detecting harmful distribution shifts

Aleksandr Podkopaev; Aaditya Ramdas. Год: 2022. [Источник](https://arxiv.org/abs/2110.06177). Чтение: `existing_project_evidence`.

**Метод:** Мониторинг риска модели и существенного ухудшения через последовательные границы для ограниченных потерь.

**Условия:** См. ограничение чтения и первичный источник.

**Проверенное место и ограничения:** Карточка и evidence основного обзора; полный текст в этом проходе не перечитан. Проверить условия и детали перед новым сравнением.

**Для fleetcal:** Предшественник из уже существующего обзора; добавлен для сравнения всей системы.

### rombouts2024: Monitoring Machine Learning Forecasts for Platform Data Streams

Jeroen Rombouts; Ines Wilms. Год: 2024. [Источник](https://arxiv.org/abs/2401.09144). Чтение: `existing_project_evidence`.

**Метод:** Тест потерь прогнозов на потоках платформы; мониторинг относительно опорного режима.

**Условия:** См. ограничение чтения и первичный источник.

**Проверенное место и ограничения:** Перенесено из существующего обзора; числовые результаты и отсутствие fleet-коррекции в этом проходе заново не проверены.

**Для fleetcal:** Предшественник из уже существующего обзора; добавлен для сравнения всей системы.

### timans2025: On Continuous Monitoring of Risk Violations under Unknown Shift

Alexander Timans; Rajeev Verma; Eric Nalisnick; Christian A. Naesseth. Год: 2025. [Источник](https://arxiv.org/html/2506.16416v1). Чтение: `primary_sections`.

**Метод:** Betting/test-supermartingale для условного риска ограниченной потери, вероятность когда-либо поднять ложную тревогу.

**Условия:** См. ограничение чтения и первичный источник.

**Проверенное место и ограничения:** Eq.3 и Lemma 4.2; условие на риск дано относительно истории. Наша безусловная гипотеза и конечный период отличаются.

**Для fleetcal:** Предшественник из уже существующего обзора; добавлен для сравнения всей системы.

## Остальные записи цитирований: первичные методы ещё не разобраны

Эти позиции сохранены, чтобы не потерять след поиска. Сведения из индексной аннотации не используются для научных выводов. Годы ниже — из OpenAlex, требуют сверки с выпуском.

| ID | Работа | Год | Статус |
|---|---|---:|---|
| oa_w1897511241 | [Some Recent Developments on the Effects of Parameter Estimation on Control Charts](https://doi.org/10.1002/qre.1556) | 2013 | Только метаданные; прочитать первичный текст |
| oa_w2089265596 | [Recent Advances in Process Monitoring: Nonparametric and Variable-Selection Methods for Phase I and Phase II](https://doi.org/10.1080/08982112.2015.968046) | 2014 | Только метаданные; прочитать первичный текст |
| oa_w3011642118 | [Recent Advances on Univariate Distribution-Free Shewhart-Type Control Charts](https://doi.org/10.1007/978-3-030-25081-2_1) | 2020 | Только метаданные; прочитать первичный текст |
| oa_w2341935953 | [Optimal design of a distribution-free quality control scheme for cost-efficient monitoring of unknown location](https://doi.org/10.1080/00207543.2016.1173254) | 2016 | Только метаданные; прочитать первичный текст |
| oa_w4407213208 | [A parametric bootstrap control chart for Lindley Geometric percentiles](https://doi.org/10.1371/journal.pone.0316449) | 2025 | Только метаданные; прочитать первичный текст |
| oa_w2052808095 | [An Empirical-Likelihood-Based Multivariate EWMA Control Scheme](https://doi.org/10.1080/03610926.2011.579381) | 2012 | Только метаданные; прочитать первичный текст |
| oa_w4414773532 | [Developing Average Run Length for EWMA Control Chart for Stationary Auto-regressive Moving Average Model with Factor Model](https://doi.org/10.37394/23206.2025.24.60) | 2025 | Только метаданные; прочитать первичный текст |
| oa_w2067868278 | [Control Chart for Monitoring Autocorrelated Process with Multiple Exogenous Inputs](https://doi.org/10.1080/03610918.2014.944656) | 2014 | Только метаданные; прочитать первичный текст |
| oa_w2583659722 | [A control chart based on weighted bootstrap with strata](https://doi.org/10.1080/03610918.2017.1288243) | 2017 | Только метаданные; прочитать первичный текст |
| oa_w2003079696 | [An enhanced residual MEWMA control chart for monitoring autocorrelated data](https://doi.org/10.1109/ieem.2009.5373310) | 2009 | Только метаданные; прочитать первичный текст |
| oa_w2244513428 | [ON THE APPLICATION OF NON-ZERO-SLOPING ANALYSIS TO COMPLEX SYSTEMS: A CASE STUDY INVOLVING MUTUAL FUNDS](https://ttu-ir.tdl.org/bitstreams/b01ca0d2-afdb-45ad-8dc1-79c23cca43cc/download) | 2009 | Только метаданные; прочитать первичный текст |
| oa_w7160845027 | [Bootstrap EWMA and CUSUM Charts for Monitoring Mean Shifts in Poisson INAR Processes](https://doi.org/10.28924/2291-8639-24-2026-145) | 2026 | Только метаданные; прочитать первичный текст |

## Проверка и продолжение

[Независимое ревью и технические проверки](REVIEW.md): существенных замечаний к карте и сравнению метода не выявлено; новизна этим не подтверждается.

Приоритет полного чтения: Capizzi2009, Weiß2018, Mancenido2012; затем сопоставление Gandy/spcadjust, Mathieu и Zago с точными экспериментальными условиями. Особое внимание: finite-horizon вероятность, переоценка всех параметров, класс нулевых процессов, составной допуск, смысл обработки общего фактора.

Наличие нескольких карт в статье не равно контролю E[V]; наличие квантилей RL не равно валидации уровня .0005; отсутствие признака в прочитанной части не доказывает отсутствия во всей работе.
