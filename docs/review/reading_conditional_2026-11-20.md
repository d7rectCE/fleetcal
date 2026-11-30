# Неопределённость опоры и вероятность тревоги за период

Свидетельства к вопросам о калибровке при зависимости и сравнении с аналогами. Дата поиска 20.11.2026. Ключи `gandy2013` и `timans2025` уже есть в обзоре. Локаторы для arXiv относятся к PDF с нумерацией от 1. Для журнальных HTML используются номера разделов и формул.

## Gandy и Kvaløy 2013

Axel Gandy, Jan Terje Kvaløy. Guaranteed Conditional Performance of Control Charts via Bootstrap Methods. Scandinavian Journal of Statistics, 40(4), 647–668. DOI 10.1002/sjos.12006. [Журнальная карточка](https://doi.org/10.1002/sjos.12006) · [Полный авторский текст arXiv:1111.4180](https://arxiv.org/pdf/1111.4180).

Доступен полный авторский текст. Проверены §2.1, алгоритм 1, §3.1–3.2.2 и §6. Для этих свидетельств отметка `partial`.

| ID | Локатор | Короткая дословная опора | Утверждение для обзора |
|---|---|---|---|
| refcond-1 | §2.1, PDF с. 4 | “This is the false alarm probability in T time units.” | Авторы различают среднее время до тревоги ARL и вероятность тревоги за конечный горизонт T. Их базовая постановка однородных наблюдений предполагает независимость. |
| refcond-2 | §2.1, Algorithm 1, PDF с. 5 | “Compute the corresponding estimate” | Авторы бутстрепят опорные данные, повторно оценивают параметры и строят приближённую одностороннюю границу для показателя работы карты при полученной опоре. Теорема 1 в §3.1 формулирует асимптотическое покрытие при своих условиях. |
| refcond-3 | §3.2.1, PDF с. 8, определение hit | “the maximum value of the chart up to time T” | Для одностороннего CUSUM вероятность пересечения постоянной границы до T вычисляется через распределение максимума траектории. Доказательство в этом примере относится к независимым наблюдениям. Обсуждение зависимых рядов в §6 формулируется как предположение о возможности расширения. |

Указание на предшественника: калибровка максимума траектории к конечному горизонту в сочетании с учётом оценки опоры описана прямо. Это исключает притязание на новизну соответствующего принципа для fleetcal. Работа оставляет открытым перенос её условий на весь конвейер fleetcal с тяжёлыми хвостами, зависимостью и целевым уровнем 0,0005 на модель.

## Gandy и Kvaløy 2017

Ключ `spcadjust2017`. Axel Gandy, Jan Terje Kvaløy. spcadjust: An R Package for Adjusting for Estimation Error in Control Charts. The R Journal, 9(1), 458–476. DOI 10.32614/RJ-2017-014. [Полный журнальный текст](https://journal.r-project.org/articles/RJ-2017-014/).

Проверены §2.2–2.3, §3 и §4.4 полного HTML. Для свидетельств отметка `partial`.

| ID | Локатор | Короткая дословная опора | Утверждение для обзора |
|---|---|---|---|
| refcond-4 | §2.2 Homogeneous observations | “The probability of signaling within \(m\) time steps” | Пакет адресует оценённое внутриконтрольное состояние. В базовом описании для независимых однородных наблюдений явно задана конечная вероятность тревоги и соответствующий порог. |
| refcond-5 | §3 Using the package | “chart types and data models are implemented in separate objects” | Интерфейс уже разделяет схему контроля и модель данных, поддерживает Shewhart, CUSUM и EWMA и режим `calhitprob` для порога на конечном горизонте. В §4.4 показано, как добавить новый тип карты через метод вычисления её свойств. |

Близкий программный предшественник для идеи повторно используемой надстройки. Представленные гарантии и примеры сами по себе не подтверждают управление E[V] на парке зависимых прогнозных моделей.

## Weiß, Steuer, Jentsch и Testik 2018

Ключ `weiss2018`. Christian H. Weiß, Detlef Steuer, Carsten Jentsch, Murat Caner Testik. Guaranteed conditional ARL performance in the presence of autocorrelation. Computational Statistics & Data Analysis, 128, 367–379. DOI 10.1016/j.csda.2018.07.013. [Публичная страница статьи](https://doi.org/10.1016/j.csda.2018.07.013) · [Доклад авторов](https://www.hsu-hh.de/mathstat/wp-content/uploads/sites/781/2017/10/Folien_09_17_2.pdf).

Страница издателя отдала аннотацию и отдельные именованные фрагменты секций в поисковой выдаче. Полный рецензированный текст через открытый репозиторий не обнаружен. OpenAlex для DOI показывает `oa_status=closed`; TU Dortmund и HSU ведут к DOI. Дополнительно прочитаны открытые предшествующие слайды авторов. Для указанных строк рекомендую `abstract` и ограничение утверждений постановкой, которую авторы явно заявили в аннотации.

| ID | Локатор | Короткая дословная опора | Утверждение для обзора |
|---|---|---|---|
| refcond-6 | Аннотация статьи | “greater than or equal to a specified in-control ARL with a certain probability” | Авторы проектируют процедуру с заданной вероятностью получить по оценённой опоре условный ARL, не меньший целевого. |
| refcond-7 | Аннотация статьи | “exemplified by considering an AutoRegressive dependence structure of order 1” | Предложены авторегрессионные бутстреп-схемы для автокоррелированных данных с неизвестными параметрами, пример относится к карте индивидуальных наблюдений и AR(1). Авторское расширение бутстреп-схемы на AR(p) не устанавливает контроль редкой вероятности тревоги за фиксированный горизонт. |

Слайды авторов описывают подгонку AR(1) с переоцениванием, варианты с эмпирическими и нормальными инновациями и численное вычисление ARL. Эти сведения можно использовать для поиска исходной схемы. Не выдавать детали слайдов за верифицированные пункты журнальной статьи.

## Knoth 2021

Ключ `knoth2021ewma`. Sven Knoth. Controlling the exponentially weighted moving average S² control chart false alarm behavior when the in-control variance level must be estimated. Applied Stochastic Models in Business and Industry, 37(4), 725–743. DOI 10.1002/asmb.2613. [Журнальный текст](https://doi.org/10.1002/asmb.2613) · [Полный авторский текст arXiv:2101.04011](https://arxiv.org/pdf/2101.04011).

Проверены §2 (модель) и §3 (численная настройка), обсуждение. Для этих строк `partial`.

| ID | Локатор | Короткая дословная опора | Утверждение для обзора |
|---|---|---|---|
| refcond-8 | §2, первое определение данных, авторский PDF с. 3 | “subgroups of independent and normally distributed data” | Объект исследования — EWMA выборочных дисперсий при независимых нормальных наблюдениях, когда внутриконтрольная дисперсия оценена по опоре. |
| refcond-9 | §3, формулы (2)–(3) в журнале | “the unconditional IC CDF of the RL” | Пороги настраиваются по безусловной вероятности тревоги до заданного горизонта с интегрированием по распределению оценки внутриконтрольной дисперсии. Это пример, где целевой риск усреднён по опорам. Численное решение использует конкретную параметрическую модель, не бутстреп произвольного детектора. |

## Bustamante и соавторы 2026

Ключ `bustamante2026finite`. Guillermo Bustamante, Cristóbal Villouta, Claudio Correa, Eduardo Núñez, Ramón Mata, Frank Sanhueza, Edwin Behrens. Reference-Data Integrity and Statistical Monitoring for Digital Ready-Mixed Concrete Quantity Control. Buildings, 16(21), 4440, опубликовано 06.11.2026. DOI 10.3390/buildings16214440. [Открытая статья](https://doi.org/10.3390/buildings16214440).

В полнотекстовой версии страницы издателя проверены §2.6.3, §3.5 и §4–5. Crossref подтвердил дату и DOI. Для этих строк `partial` (проверены существенные разделы). В сокращённой версии страницы видна лишь аннотация; при проверке чисел нужно открывать полнотекстовый HTML.

| ID | Локатор | Короткая дословная опора | Утверждение для обзора |
|---|---|---|---|
| refcond-10 | §2.6.3, Statistical Monitoring Design | “the 90th percentile of the path maximum” | Для верхнего CUSUM в конечном горизонте порог калибруют по максимуму пути, совместно моделируя ошибку оценивания по опоре и новые наблюдения. Достигнутый уровень проверяют на другом наборе траекторий. Агрегирование по случайным опорам заявлено прямо. |
| refcond-11 | §3.5, Finite Horizon Calibration and Sensitivity, абзац перед Table 5 | “Bonferroni allocation of 0.025” | Четыре локальных CUSUM получают порог риска 0,025 для ограничения проектной вероятности хотя бы одной ложной тревоги до 0,10. При горизонте 52 и размере опоры 19 совмещённая калибровка даёт в симуляции долю периодов с тревогой 0,024 на категорию, 200 000 оценочных траекторий. |
| refcond-12 | §2.6.3 и §5, границы симуляции | “independent, normally distributed standardized observations” | Обоснование основано на предположении о независимых нормальных стандартизованных наблюдениях. Статья моделирует расход бетона по категориям, а не потери прогноза. В отчёте авторов нет полевых измерений калиброванной тревоги и оценки E[V] в смешанном парке. |

Самый близкий из просмотренных здесь именно по сочетанию максимума, конечной оценённой опоры и поправки по нескольким объектам. При валидных маргинальных вероятностях и одной тревоге на объект их равное распределение риска даёт также математическую верхнюю оценку для E[V]. Поэтому отличие по метрике само по себе не устанавливает новизну метода. Проверяемое направление fleetcal — перенос на зависимые потери прогнозных моделей при более редком пороге, локализация при смеси режимов, интерфейс для нескольких скоров и измерение цены такого переноса.

## Timans и соавторы 2025

Уточнение существующего ключа `timans2025`. Alexander Timans, Rajeev Verma, Eric Nalisnick, Christian A. Naesseth. On Continuous Monitoring of Risk Violations under Unknown Shift. UAI 2025, PMLR 286, 4204–4226. [Материалы конференции](https://proceedings.mlr.press/v286/timans25a.html) · [PDF из материалов](https://raw.githubusercontent.com/mlresearch/v286/main/assets/timans25a/timans25a.pdf).

| ID | Локатор | Короткая дословная опора | Утверждение для обзора |
|---|---|---|---|
| refcond-13 | §2, формула (2) | “Boundedness of the loss constitutes our key restriction” | Для ставок авторы используют ограниченную потерю. |
| refcond-14 | §3 формула (3), §4 лемма 4.2 | “Lemma 4.2 (False alarm guarantee)” | При условии E[z_t | F_{t−1}] ≤ ε во все моменты гарантируется вероятность пересечения уровня 1/δ в любой момент не выше δ для фиксированного параметра ψ. В Practical considerations отдельно говорится об отсутствии гарантии адаптивного выбора ψ без дополнительной поправки. |

Условие на историю наблюдений у Timans определяет саму нулевую гипотезу о потерях. Для Gandy–Kvaløy условие на обучающую опору определяет распределение статистики и качество калибровки. Например, если R — опора, а r(R)=P(τ≤H | R), безусловная вероятность тревоги равна E_R[r(R)]. Контроль среднего r(R) оставляет возможность для большого r(R) на части опор. Обратно, условие P_R(r(R)≤q)≥1−γ даёт общую грубую границу E_R[r(R)]≤(1−γ)q+γ. Поэтому заданная доля опор с приемлемым уровнем не даёт автоматически такой же номинал на всех периодах. Это вывод из определения и закона полного ожидания, а не гарантия из перечисленных статей.

## Вхождение в обзор и журнал поиска

- Основное дополнение — в подразделе о переводе детектора в p и в таблице аналогов. Подходы сравнивать по объекту решения, горизонту, метрике, зависимости, учёту случайности опоры и множественности.
- Дополнительные кандидаты при расширении обзора — [Kirch, Bootstrapping sequential change-point tests](https://www.imst1.ovgu.de/imst1_media/Publikationen/Zeitschriften/preprint_kirch_seq_boot08.pdf) и [Gandy et al., Risk-adjusted monitoring of time to event](https://doi.org/10.1093/biomet/asq004). Обоим нужен отдельный отбор. [Kojadinovic–Verdier, arXiv:2004.12322](https://arxiv.org/pdf/2004.12322) уже в обзоре, локаторы для переносимой части — §3–4. При этом §3 даёт общую схему порога при предпосылках асимптотики статистики, §4 их верифицирует для специальных статистик на эмпирических функциях распределения.
- 20.11.2026. Веб-запросы по точным названиям и DOI: “Guaranteed Conditional Performance of Control Charts via Bootstrap Methods arxiv 1111.4180 hitting probabilities”, “Gandy Kvaloy spcadjust Journal R Project 2017 guaranteed conditional bootstrap hitprob”, “Weiss Steuer Jentsch Testik Guaranteed conditional ARL performance in the presence of autocorrelation pdf 2018 10.1016/j.csda.2018.07.013 full text”, включая варианты accepted manuscript, Jentsch publication и конференционные материалы, “Knoth controlling EWMA S2 control chart false alarm behavior in-control variance estimated 2101.04011 journal DOI”, “bootstrap conditional guaranteed control chart probability signal finite horizon autocorrelated Weiss ARL control chart early false alarm probability conditional bootstrap 2024 2025 2026”, “Bootstrap CUSUM horizon correlated data false alarm control Kirch Hušková fixed monitoring horizon residuals 2008 2010 dependent time series bootstrap monitoring horizon”, “Reference-Data Integrity and Statistical Monitoring for Digital Ready-Mixed Concrete Quantity Control Bonferroni”, “Timans Verma Nalisnick Naesseth Continuous Monitoring Risk Violations Unknown Shift full text proceedings.mlr.press”. Сверка первичных данных по arXiv, издателям, PMLR и Crossref. Исчерпывающий поиск этой запиской не заявлен.

