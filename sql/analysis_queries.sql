-- Japan Inbound Tourism Recovery (2015-2025)
-- Analysis queries against data/tourism.db (SQLite)
--
-- Table: arrivals(country, region, year, purpose, visitors)
--   six markets x three purposes (Business, Tourism, Others) x 2015-2025, 198 rows
--
-- Run them in DB Browser for SQLite (sql/tourism.sqbpro opens the database)
-- or from the command line:  sqlite3 data/tourism.db < sql/analysis_queries.sql


-- ---------------------------------------------------------------------------
-- 1. Country ranking, 2025
--    Which markets sent the most visitors last year?
-- ---------------------------------------------------------------------------
SELECT country,
       SUM(visitors) AS total_visitors
FROM arrivals
WHERE year = 2025
GROUP BY country
ORDER BY total_visitors DESC;


-- ---------------------------------------------------------------------------
-- 2. Market position by year (RANK window function)
--    Shows South Korea overtaking China as the #1 market after 2020.
-- ---------------------------------------------------------------------------
SELECT year,
       country,
       SUM(visitors) AS total,
       RANK() OVER (PARTITION BY year ORDER BY SUM(visitors) DESC) AS country_rank
FROM arrivals
WHERE year >= 2019
GROUP BY year, country
ORDER BY year DESC, country_rank;


-- ---------------------------------------------------------------------------
-- 3. Year-over-year growth by country (CTE + LAG)
-- ---------------------------------------------------------------------------
WITH yearly AS (
    SELECT country, year, SUM(visitors) AS total
    FROM arrivals
    GROUP BY country, year
)
SELECT country,
       year,
       total,
       LAG(total) OVER (PARTITION BY country ORDER BY year) AS prev_year,
       ROUND(100.0 * (total - LAG(total) OVER (PARTITION BY country ORDER BY year))
             / LAG(total) OVER (PARTITION BY country ORDER BY year), 1) AS yoy_pct
FROM yearly
ORDER BY country, year;


-- ---------------------------------------------------------------------------
-- 4. Recovery: 2025 as a share of 2019, by country (MAX(CASE WHEN) pivot)
-- ---------------------------------------------------------------------------
WITH yearly AS (
    SELECT country, year, SUM(visitors) AS total
    FROM arrivals
    WHERE year IN (2019, 2025)
    GROUP BY country, year
)
SELECT country,
       MAX(CASE WHEN year = 2019 THEN total END) AS visitors_2019,
       MAX(CASE WHEN year = 2025 THEN total END) AS visitors_2025,
       ROUND(100.0 * MAX(CASE WHEN year = 2025 THEN total END)
             / MAX(CASE WHEN year = 2019 THEN total END), 1) AS recovery_pct
FROM yearly
GROUP BY country
ORDER BY recovery_pct DESC;


-- ---------------------------------------------------------------------------
-- 5. Recovery by purpose of visit, all six markets combined
--    Leisure overshot 2019, business travel is still at two-thirds.
-- ---------------------------------------------------------------------------
WITH yearly AS (
    SELECT purpose, year, SUM(visitors) AS total
    FROM arrivals
    WHERE year IN (2019, 2025)
    GROUP BY purpose, year
)
SELECT purpose,
       MAX(CASE WHEN year = 2019 THEN total END) AS visitors_2019,
       MAX(CASE WHEN year = 2025 THEN total END) AS visitors_2025,
       ROUND(100.0 * MAX(CASE WHEN year = 2025 THEN total END)
             / MAX(CASE WHEN year = 2019 THEN total END), 1) AS recovery_pct
FROM yearly
GROUP BY purpose
ORDER BY recovery_pct DESC;


-- ===========================================================================
-- Deep dive: China's late recovery
-- ===========================================================================

-- ---------------------------------------------------------------------------
-- 6. Recovery curve: each country indexed to its own 2019 level (2019 = 100)
--    Puts markets of very different sizes on one scale.
-- ---------------------------------------------------------------------------
WITH yearly AS (
    SELECT country, year, SUM(visitors) AS total
    FROM arrivals
    GROUP BY country, year
),
base AS (
    SELECT country, total AS total_2019
    FROM yearly
    WHERE year = 2019
)
SELECT y.country,
       y.year,
       y.total,
       ROUND(100.0 * y.total / b.total_2019, 1) AS index_2019_100
FROM yearly y
JOIN base b USING (country)
WHERE y.year >= 2019
ORDER BY y.country, y.year;


-- ---------------------------------------------------------------------------
-- 7. China's share of six-market arrivals by year
-- ---------------------------------------------------------------------------
WITH yearly AS (
    SELECT year,
           SUM(visitors) AS all_six,
           SUM(CASE WHEN country = 'China' THEN visitors END) AS china
    FROM arrivals
    GROUP BY year
)
SELECT year,
       china,
       all_six,
       ROUND(100.0 * china / all_six, 1) AS china_share_pct
FROM yearly
ORDER BY year;


-- ---------------------------------------------------------------------------
-- 8. China vs the rest, recovery by purpose
--    Is China's gap a leisure problem or a business problem?
-- ---------------------------------------------------------------------------
WITH yearly AS (
    SELECT CASE WHEN country = 'China' THEN 'China' ELSE 'Other five' END AS market,
           purpose,
           year,
           SUM(visitors) AS total
    FROM arrivals
    WHERE year IN (2019, 2025)
    GROUP BY market, purpose, year
)
SELECT market,
       purpose,
       MAX(CASE WHEN year = 2019 THEN total END) AS visitors_2019,
       MAX(CASE WHEN year = 2025 THEN total END) AS visitors_2025,
       ROUND(100.0 * MAX(CASE WHEN year = 2025 THEN total END)
             / MAX(CASE WHEN year = 2019 THEN total END), 1) AS recovery_pct
FROM yearly
GROUP BY market, purpose
ORDER BY market, purpose;
