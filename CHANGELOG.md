# Changelog

## 0.12 (December 24, 2026), a smarter search

- A switch on the search box picks **Address** or **Parcel**. It stays where it was left in that browser.
- An address search reads the house number, street, unit and town separately. Typing 3300 lists homes at 3300, not parcel numbers near P33000.
- Small spelling mistakes, missing directions, wrong endings such as Ave for St, words run together, and other names for state highways all still find the address.
- A street name alone lists the street in each town, then its homes in order.
- An address shared by many properties, such as a park, is one line that opens to all of them with size and year.
- Results show the town, size and parcel number instead of the assessment neighborhood.
- No scores, limits, or picks changed.

**Learned in review**

- Search had been tested by typing whole addresses that were known to exist. Nobody types that way. The test now covers partial numbers, typos and shared addresses.

## 0.11 (December 24, 2026), fixes from the check of the live site

- The sentence about land now says it may explain part of the difference only when it runs the same way as the prices. Otherwise it only states whether most of these homes have more or less land. The report follows the same rule.
- The map has a legend when homes are colored by year built or quality.
- Filters say market value, not assessed.
- When an area is drawn, or the search is held to what is on the map, a short list says so and offers to clear it.
- A home sold together with a parcel that is not next door now shows that sale and why it is not used.
- Spanish: homes sold with other parcels read fully in Spanish in Compare and the report.
- Reports no longer leave a blank where a parcel has no acreage on record.
- No scores, limits, or picks changed.

**Learned in review**

- The land sentence was checked for whether it appeared, not for whether it was true. On 1,468 homes it appeared 256 times and pointed the wrong way 124 times. The test now checks the direction.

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
