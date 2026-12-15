[Português](README.md)

[![CI](https://github.com/amaral-code/gastos-publicos-sql/actions/workflows/ci.yml/badge.svg)](https://github.com/amaral-code/gastos-publicos-sql/actions/workflows/ci.yml)

# Brazilian federal government payment card: risk signals in SQL

This repository covers every transaction on the Brazilian federal
government payment card (CPGF) from January 2024 to October 2026:
441 thousand rows, R$ 338.4 million, from 34 monthly files of the
Transparency Portal. The analysis runs in PostgreSQL:

- **Risk rules from the law:** purchases above the legal cap, splitting
  one purchase to stay under the cap, and amounts far off a supplier's
  usual price.
- **Robust deviation:** a z-score built on the median and the MAD.
- **Benford's law:** first digit and first two digits.
- **Recursive CTE:** links agencies through the suppliers they share.

The output is an audit queue: where to look first.

**A signal is not wrongdoing.** A purchase above the cap may be
authorized, and a Saturday purchase may be a field operation. No query
shows the cardholder's name.

## In one minute

1. **Problem.** The government spends over R$ 100 million a year on the
   card, in hundreds of thousands of small purchases. Nobody audits them
   one by one, so the real question is how to order the queue.
2. **Rules.** Each expense is capped at 5% of the art. 75, II amount of
   Law 14.133 (R$ 3,274.60 in 2026). The cap changes every year by
   decree, so it is stored as a table with validity dates.
   - Purchases above the cap are flagged.
   - Splitting is flagged when two or more purchases from the same
     supplier on the same day are each under the cap but add up to more.
   - Outliers are flagged with a robust z-score per supplier.
   - Weekend purchases are flagged as a weak signal.
3. **Statistics.** Benford's law uses Nigrini's MAD, and agencies are
   compared with each other rather than with the absolute bands. Card
   purchases have a cap and shelf prices, so the full set already
   deviates from Benford.
4. **Graph.** A recursive CTE finds connected components of agencies
   and suppliers that are linked by cap-related signals.
5. **Score.** Each agency gets the mean of the percentile ranks of its
   signal rates. The result is a top-10 queue.

## What the data shows

| | |
|---|---|
| Total spent (34 months) | R$ 338.4 million in 441,366 transactions |
| Classified (no date, cardholder or supplier) | 43.4% of the money |
| Purchases above the cap | 5,017 (1.7% of purchases), 19.5% of purchase value |
| Purchases between 95% and 100% of the cap, and between 100% and 105% | 1,526 vs 384 |
| Same-day splitting | 1,552 cases, R$ 8.1 million |
| Splitting over consecutive days (missed by the same-day rule) | 776 cases, R$ 4.3 million |
| Purchases with no identified supplier | 19,447, R$ 18.3 million |
| Benford, first digit | MAD 0.0059, close conformity |
| Benford, first two digits | MAD 0.0022, nonconformity, driven by round amounts |

**The biggest false positive.** Most of the same-day "splitting" at the
Federal Police's administration unit is airline tickets. Each ticket is
one transaction, so five officers on the same flight become five
purchases.

**The audit queue.** Eight of the top ten agencies are military units,
most of them in the Amazon. There, buying far from town, from few
suppliers and on weekends is the norm.

Details: [docs/conclusoes.md](docs/conclusoes.md) (Portuguese).

## SQL techniques

| Technique | Used for |
|---|---|
| Recursive CTE with `UNION` as the stop condition | connected components |
| Gaps and islands with `LAG` and a running sum | splitting over consecutive days |
| `percentile_cont` | median and MAD |
| `GROUPING SETS` | Benford per agency and in total in a single pass |
| `percent_rank` | the combined score |
| `width_bucket` | histogram around the cap |
| `FILTER`, `DISTINCT ON` and generated columns | various queries and tables |
| Pure-SQL CNPJ check digits | data quality check |

## Run it

These steps need PostgreSQL 14 or later and Python 3.11.

1. Install the dependencies:

   ```bash
   pip install -r requirements.txt
   ```

2. Copy `.env.example` to `.env` and set the connection.
3. Load the sample stored in the repository (10% of agencies,
   pseudonymized), then run the tests:

   ```bash
   python banco.py --amostra && pytest
   ```

4. To load the full data, download it from the CGU and load it:

   ```bash
   python extrair/cgu.py && python banco.py
   ```

The CGU server answers a burst of requests with a CAPTCHA. The download
script waits 10 seconds between files. When it gets a CAPTCHA, it stops
and resumes later from where it left off. It never bypasses the CAPTCHA.

## Source

[Portal da Transparência, CPGF](https://portaldatransparencia.gov.br/download-de-dados/cpgf)
(CGU), published 2026-12-11.
