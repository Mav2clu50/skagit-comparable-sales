# Changelog

## 0.10 (December 24, 2026), first version on GitHub

- Properties with 5 or more units show no comparables and point to the office.
- The value is labeled market value, which is what sale prices are compared with.
- Duplexes to fourplexes are matched on the number of units first. Second units on single family property are counted.
- Every sale shows its distance. Sales over 10 miles away are used last.
- Settings can differ by inspection cycle.
- County photos show on the sales, in Compare, and in the report.

**Learned in review**

- Apartments looked like small homes because the download often describes one building of several.
- Similarity alone does not tell a reader which way a sale leans, so direction was added.
- Different similarity weights for each cycle did not beat one county set on sales held back from the tuning. Wider limits where few homes sell did help.
- A long list of odd records usually meant the data was being misread, not that the records were wrong.
