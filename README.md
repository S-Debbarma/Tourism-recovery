# Japan Inbound Tourism Recovery (2015–2025)

An end-to-end analysis of foreign visitor arrivals to Japan, tracing the collapse and recovery of inbound tourism around COVID-19. Raw data cleaned in Python, analysed in SQL, presented in Excel and Power BI.

The short version: Japan's inbound tourism didn't just recover, it overshot — 2025 was the highest year on record. But the recovery is lopsided in two ways the headline number hides.

![Power BI dashboard](images/dashboard.png)

*The Power BI dashboard (`reports/tourism.pbix`). The charts further down are rebuilt from the same data in Python.*

![Foreign visitor arrivals to Japan, 2000–2025](images/national_trend.png)

## Data

Japan National Tourism Organization (JNTO) public visitor arrival statistics.

- Country-level arrivals for six major markets — China, South Korea, Taiwan, Hong Kong, United States, United Kingdom — broken out by purpose of visit
- National annual totals, 2000–2026

Figures through 2024 are definitive; 2025 onward are provisional. I dropped 2026 entirely because only partial-year data (Jan–Apr) exists and including it would wreck any year-over-year comparison.

## Tools

| Stage | Tool |
| :---- | :---- |
| Cleaning | Python (Pandas) |
| Storage + analysis | SQLite |
| Exploration | Excel pivot tables |
| Presentation | Power BI + DAX |
| README charts | Python (Matplotlib) |

## Pipeline

**Clean** — Loaded the raw JNTO export in Pandas, renamed the columns (the export ships things like `SUM(Visitor Arrivals)`), dropped the Transit and Unknown purpose categories, filtered to 2015–2025, and mapped each country to a region.

Transit and Unknown went because they were mostly empty — 90 and 12 non-null values against 210 each for Business, Tourism and Others. Keeping them would have meant a sparse column no chart could use. That, plus dropping null visitor counts, takes the table down to 198 clean rows.

**Store** — Wrote the cleaned frame to `data/tourism.db` (SQLite) so it could be queried with real SQL instead of more Pandas.

**Analyze** — SQL covering country rankings, a `RANK()` window function for market position within each year, and a CTE with `LAG()` for year-over-year growth. Recovery percentages came from a `MAX(CASE WHEN ...)` pivot. Everything is in [`sql/analysis_queries.sql`](sql/analysis_queries.sql).

**Visualize** — Rebuilt the key metrics in Excel (pivot tables, YoY via Show Values As) and Power BI (line chart, 2025 country bar, KPI card, YoY table, with `Total Visitors` and `YoY %` as DAX measures). The charts in this README are generated straight from the database by [`scripts/make_charts.py`](scripts/make_charts.py).

## What the data says

### 1. The collapse was near-total, and the rebound overshot

National arrivals, all countries:

| Year | Arrivals |
| :---- | :---- |
| 2019 | 31.9M |
| 2020 | 4.1M |
| 2021 | 0.25M |
| 2023 | 25.1M |
| 2024 | 36.9M |
| 2025 | 42.7M |

2021 came in at 0.8% of 2019. Not a downturn — a stop. And 2025 finished 34% *above* 2019, an all-time high.

### 2. Recovery by market is very uneven

Six-market comparison, 2025 arrivals as a share of 2019:

![2025 arrivals as a share of 2019, by market](images/recovery_by_country.png)

| Country | 2019 | 2025 | Recovery |
| :---- | :---- | :---- | :---- |
| United States | 1.72M | 3.31M | 191.8% |
| South Korea | 5.58M | 9.46M | 169.4% |
| Taiwan | 4.89M | 6.76M | 138.3% |
| United Kingdom | 424K | 535K | 126.1% |
| Hong Kong | 2.29M | 2.52M | 109.9% |
| China | 9.59M | 9.10M | 94.8% |

China is the only market still below its pre-COVID level, and it lost the top spot: South Korea overtook it as Japan's largest source market, a reversal that only happened after 2020. The weak yen shows up clearly in the US figure — nearly double 2019.

One caveat on Korea: 2019 was already a down year for Korean arrivals (5.58M, from 7.54M in 2018), so measuring against 2019 flatters it. Against 2018 it's 125% — still strong, just less dramatic.

### 3. Leisure came back, business didn't

The same six markets, split by purpose of visit:

![2025 arrivals as a share of 2019, by purpose of visit](images/recovery_by_purpose.png)

| Purpose | 2019 | 2025 | Recovery |
| :---- | :---- | :---- | :---- |
| Tourism | 22.3M | 29.7M | 133% |
| Others | 1.09M | 1.21M | 111% |
| Business | 1.12M | 0.74M | 66% |

Business travel sits at two-thirds of its 2019 level while leisure runs a third above it. The aggregate recovery number hides this completely — which matters if you're a hotel chain or an airline deciding which segment to chase.

## Deep dive: China came back late, and it's a leisure problem

China was Japan's biggest and fastest-growing market before COVID — arrivals nearly doubled from 5.0M in 2015 to 9.6M in 2019. So the obvious question is whether China is structurally weaker now, or just behind.

Indexing every market to its own 2019 level puts them on one scale:

![Arrivals indexed to 2019 = 100](images/china_recovery_curve.png)

| Year | China | Other five (range) |
| :---- | :---- | :---- |
| 2023 | 25 | 76–125 |
| 2024 | 73 | 103–158 |
| 2025 | 95 | 110–192 |

Every other market was back near or above 2019 by 2023. China was at a quarter. It's running roughly two years behind everyone else — but it's also closing fastest: +30% in 2025, the biggest jump of the six (the UK was next at +22%). China's share of six-market arrivals fell from 39% in 2019 to 25% in 2024, and is back up to 29%.

Splitting by purpose shows where the gap actually is:

![China vs other five markets, recovery by purpose](images/china_purpose_mix.png)

| Purpose | China | Other five |
| :---- | :---- | :---- |
| Tourism | 93% | 158% |
| Business | 81% | 59% |
| Others | 123% | 94% |

The gap is entirely leisure. Chinese *business* travel has recovered better than business travel from the other five markets, and the "Others" category (things like study, training and visiting family) is above 2019. It's the tourist — historically the group-tour traveller — who hasn't fully come back. The data can't say why on its own, but it lines up with China's outbound group tours to Japan only resuming in August 2023, years after the other markets reopened.

Queries 6–8 in [`sql/analysis_queries.sql`](sql/analysis_queries.sql) produce these numbers.

## So what

Three findings, and who should act on them:

**Japan's tourism board (JNTO) and regional tourism bodies**
- *Don't treat China as lost.* It's the slowest to recover but the fastest-growing in 2025. At that pace it passes its 2019 level in 2026. Marketing budgets pulled from China during COVID should be going back in, with the focus on leisure travellers.
- *Reduce single-market exposure.* Korea, Taiwan and the US have all grown well past 2019. A portfolio less dependent on one country (China was 39% of these six markets in 2019) is less fragile the next time one market shuts — and that's exactly what happened in 2020–2023.
- *Watch the US closely.* The near-doubling lines up with the weak yen. If the yen strengthens, that market is the most exposed to falling back.

**Hotel chains and airlines**
- *Lean into leisure, not business.* Leisure is a third above 2019; business is at two-thirds. Pricing, room mix and loyalty offers built around corporate travel are chasing a shrinking segment. Long-haul leisure from the US and UK is where growth is.
- *Plan for Korea and Taiwan as core demand.* Korea is now the #1 source market, and short-haul East Asian leisure is the bulk of volume. Shorter, more frequent stays point to flexible booking and regional-airport capacity.
- *Prepare for the Chinese leisure return.* If China's tourism segment closes the remaining gap, that's another ~0.6M visitors a year on top of today's numbers — capacity planning for peak periods should assume it.

These come from six markets, not the whole country, and 2025 figures are provisional — but the six markets cover roughly three-quarters of all arrivals, so the direction is solid.

## Project structure

```
├── README.md
├── requirements.txt
├── data/
│   ├── raw/
│   │   ├── jnto_arrivals_by_country_purpose.csv   JNTO export, country x purpose x year
│   │   └── jnto_national_totals_1964_2026.csv     JNTO export, national annual totals
│   ├── clean/
│   │   ├── arrivals_clean.csv                     cleaned country-level data (198 rows)
│   │   └── japan_totals.csv                       national annual totals, 2000–2026
│   └── tourism.db                                 SQLite database (table: arrivals)
├── notebooks/
│   └── arrivals_clean.ipynb                       Pandas cleaning notebook
├── sql/
│   ├── analysis_queries.sql                       all SQL queries, commented
│   └── tourism.sqbpro                             DB Browser for SQLite project
├── scripts/
│   └── make_charts.py                             generates the charts in images/
├── images/                                        README charts + dashboard screenshot
└── reports/
    ├── tourism_excel.xlsx                         Excel pivot analysis
    └── tourism.pbix                               Power BI dashboard
```

The `.pbix` needs Power BI Desktop to open, so the screenshot at the top is there for anyone who just wants to look. The report has a KPI card for total arrivals, a line chart of arrivals by year, a clustered bar of 2025 arrivals by country, a donut for arrivals by region, a YoY growth table, and a country slicer. `Total Visitors` and `YoY %` are DAX measures.

## Reproduce it

```bash
pip install -r requirements.txt

# 1. clean the raw data -> data/clean/*.csv and data/tourism.db
cd notebooks && jupyter nbconvert --to notebook --execute --inplace arrivals_clean.ipynb && cd ..

# 2. run the analysis
sqlite3 data/tourism.db < sql/analysis_queries.sql

# 3. rebuild the charts
python scripts/make_charts.py
```
