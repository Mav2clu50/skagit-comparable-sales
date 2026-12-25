# Changelog

## 0.24 (December 25, 2026), fixes from the staff audit

**Appeal packets**

- **Packet ratings now match the search page.** The packet kept a copy of each property that left out the recorded home site value, so its ratings ignored land. In a check of 652 ratings, 90 did not match. Now all do, and `tests/check_packet.py` checks it. A packet saved before this version, and not locked, gets the missing value when it is opened, and says to check its ratings again.
- **A packet no longer picks a sale just to sit on the other side of the assessed value.** The conclusion says where the value falls among the sales, so the sales should not be chosen to make that come out. It still tries for one superior and one inferior sale. Settings, **Appeal packets**, turns the old rule back on. The search page and the public page still use it.
- **A warning when the value is above every sale,** in the Sales step as well as the last step, and a note when a sale rated superior sold for less than one rated inferior.
- **Both sides of every rating.** The reasons list what is superior and what is inferior. Before, they listed only what agreed with the rating.
- **Respond or stipulate waits for the appraiser's own opinion of value.** On 1,404 homes that sold, the middle price of the sales gave the right answer 56% of the time.
- **Drafted answers to the taxpayer's sales** say how the sale differs in one sentence, and end with what the office did with it and why. How far a price is from the assessed value is never given as a reason.
- **Locking the sales keeps the ratings and reasons** as they were, even if the settings change later.
- A table no longer leaves one row by itself on the next page.

**Which sales are picked**

- **New settings for three cycles.** Living area gets half its usual weight in Anacortes, Sedro Woolley, and Concrete, and quality gets more in Concrete. All three have their own direction strengths. They were tuned on 4,009 single family cases and judged on homes left out of the tuning. Concrete is a clear gain (average miss 15.1% to 14.2%). The other two are small. Burlington, La Conner/Conway, and Mount Vernon did not change. A browser with saved settings gets the new numbers once, except in a cycle where the office had set its own.
- **Property with no living area on record is compared only with other property that has none.** Before, it could be compared with full priced houses.
- **Land is compared with land,** whichever residential code it carries, the same as the public page since 0.22. One difference: the public page leaves out a lot whose price is over twice its own recorded value. The office page keeps it, because a value should not screen the sales in an appeal and staff can see when a lot sold with a home.
- **Commercial and other property that is neither a home nor residential land gets no comparables.** The page gives the office's phone number. A setting turns them back on.
- **Farm homes are compared with homes on their own land.** If that comes up short, sales PACS codes Open Space are used too, each labeled a current use sale. The sale has to have a lot size on record. In a sample of 120 farm homes, lists with a full five went from none to 52%.
- **Short lists look further back on their own** for waterfront, land, farm homes, and triplexes and larger: three years before January 1. The page says so. It happens only from the 9 month setting, and never when someone has set filters or drawn an area.
- **The public page keeps its own wider search,** and still takes the most similar sales. The new settings, the farm home rule, and the January 1 rule apply to both pages, because both read the same standard. In a sample of 855 homes and home sites, 44% of public lists changed, by one or two sales.
- **Between sales within 2 points of each other, the one closest to January 1 goes first.** On 1,403 sold houses, comparables more than six months away dropped from 33% to 28%, with no loss of accuracy. At 3 points accuracy began to slip, so 2 is the standard.

**Learned**

- A list of facts to copy has to grow when the scores start using a new fact. A test that checks the copy only against itself will not notice.
- A rule that makes a list look balanced can also make a conclusion true by design. Keep the two apart.

## 0.23 (December 25, 2026), the public page stays with the most similar sales

Requested by Danny Hagen. The office page picks the same sales as before.

- **No sale is swapped in just because it is more or less desirable.** The public page used to give up a more similar sale to show one of each. Each row still says whether that home is more or less desirable.
- **One price above and one below the assessed value stays,** when a real match exists. Tested on 1,249 properties. Without it, 32% of lists of five close matches had every price on one side of the value, up from 3%.
- **What changed in the lists:** 38% of lists differ by at least one sale, and the least similar sale on the list is now closer. For 1,177 homes with their own recent sale, the middle price of the list missed the real price by 9.6%, against 9.1% before, so this is about sales people recognize as alike, not better accuracy.


## 0.22 (December 25, 2026), the public page finds sales for nearly every home

Requested by Danny Hagen after a ten user audit of the public page. All of this is on the public page. The office page picks the same sales as before.

**Who gets comparables**

- **Nearly every home and home site gets five sales.** The page still starts with close matches. When fewer than five sold in the usual dates, it keeps those and fills the rest one step at a time: the last two years, then five years, then more difference in size, age, land, quality, and condition, then a similar kind of property. A waterfront home sees sales off the water only near the end.
- **Time goes first because it tested best.** For ordinary homes, the closest older sales missed the real price by about 17%. Recent sales of less similar homes missed by 23% to 29%.
- **Every sale from the wider search says so and why:** older sale, less alike, another kind of property, or not on the water. The page says how many are close matches.
- **Homes and home sites only.** Commercial, forest, road, and similar parcels used to get sales that made no sense. Now the page shows the record and asks people to call. The same goes for farm, open space, and timber land with no home.
- **Land is compared with land.** 1,736 parcels coded single family have no home on the roll, and the page was comparing them with house sales. Lots now match lots, whichever residential code they carry. A lot whose price is over twice its own recorded value is left out, because it most likely sold with a home not on the roll yet.

**Plainer**

- One sentence gives the range and the middle price. The list runs from the highest price to the lowest, and its numbers do too.
- The page no longer says it picked the five closest sales. It says it also tries to include a higher and a lower one, and the note on such a sale shows without opening the row.
- A sale that sold low or high for what it offers says so, with a likely reason.
- Homes that share an address, as in a park, show the parcel number, size, and year.
- "Not an appraisal, and not an official determination of value" is on the page and the reports, with links about appeals and the senior exemption.
- The page says when the county's sale list could not be reached.

**Links and reports**

- **Each home has its own link,** with the chosen sales and dates. Refresh keeps your place and the back button works. The link holds parcel numbers and dates only, after the # sign, which browsers do not send to the server.
- **The report is one page.** The full report is a second choice.

**Fixed**

- Custom dates could be chosen on the public page but not typed. They work now, on a phone too.
- Help and the tour described buttons the public page does not have. After Remove, the keyboard stays in the list.
- Spanish: "closest" said nearest, condition had the wrong gender, and one word was left in English. New wording was added and still needs a fluent reader.

**What was checked.** `tests/check_wider.py` is new. Across about 1,000 sampled properties, five sales came back for all but one of the homes and home sites. With a made up county list that drops about one in five recent sales, 99% to 100% of each kind still got five. The picks check matched on 797 properties. The one page report fit on one page in both languages, with up to ten sales.

**Learned.** A full list is not the same as a good one. For vacant land, about half of the lists lean on weak matches, so the page has to say that out loud.

## 0.21 (December 25, 2026), two separate pages

- **The public page is its own file.** Before, the public view was a button on the office page. The appeal packets, the petition reader, settings, and the county data loader were hidden there but still inside the page. Now `public.html` is built without them, so there is nothing to find.
- **The link goes one way.** The office page has a Public page link at the top, and in the menu on a phone. The public page has no link back.
- **The office's respond or stipulate lines are no longer in the source.** This repository is public. They start empty, and the tool gives no suggestion until someone types them in under Settings or loads a settings file that has them. They stay in that browser. A browser that already saved its settings keeps the lines it had.
- **The build checks itself.** It takes those lines out of `src/house.json` if they are there, and stops if any office text is left in the public page.
- No scores, limits, or picks changed.

**What was checked.** `tests/check_views.py` is new: both pages pick the same sales for 150 homes, and the public page ran from search to report in English and Spanish, on a computer and a phone, with no errors. The checks for picks (797 homes), sale types (38,804 sales), appeal packets (132), and petitions all passed again.

**Learned.** Hiding a button does not take the feature out of a web page. Anything in the file can be read by anyone who has the address.

## 0.20 (December 24, 2026), PACS sale types, a street map, and choosing your own sales

**Which sales count**

- **Sale types come from PACS.** The page asks the county's map server for its list of coded sales and matches them by parcel, price, and date. A Valid Sale counts as reviewed. Estate, Open Space, New Building, and Lease, Leasehold do not count. The office filter uses the same words PACS does. The public view has no filter for it.
- **A sale PACS does not list does not count,** for the years the list covers (2023 on). Homes on leased land are the exception, because PACS does not list them. Those, older sales, and any time the server cannot be reached still go by the deed and price rules.
- **Two homes that sold on the same day at the same price** now count when PACS has a separate sale for each one.
- **Sale dates start at 9 months on each side of January 1.** For 2026 that is April 1, 2025 to September 30, 2026. The other choices are 12 months, 2 years, and custom dates.
- **Distance replaces region:** closest first, same neighborhood, 1, 3, 5, or 10 miles, or the whole county. Closest first now widens by miles, not by region.

**Land**

- **Every value is the county's own.** The assessed value, the building value, and the home site value come straight from the county download. The page never works out a value of its own.
- **Home sites are compared by the value on the roll, not the land table price.** Land table prices come before the neighborhood and plat modifiers, so comparing them across neighborhoods could point the wrong way. On 2,075 sales, a table price from another neighborhood explained price differences no better than leaving it out. The recorded home site value did explain them. It counts for 3.6% per 10% inside a neighborhood and 2% outside it, fitted on the same sales.
- **View levels and bank heights count across neighborhoods.** Views run from fair to prime, and banks from none to high, from the office's land tables. The home site value already holds both, so neither is added a second time.
- **How the land value was built** is in Details for the home being valued, office view only: home site price, adjustments, utilities, and this year's modifiers, down to the value on the roll. For other homes it lists the land and building values only. The page has no cost tables, so it does not explain building values.
- **Subsets are land tables.** The tables, view levels, banks, modifiers, and cycles come from the office's reval library through `src/make_tables.py`. Retired tables and draft years are left out. Burlington is in.
- **Which table a home is on is worked out, not given.** The match uses the neighborhood, the plat, how the site is priced, and the order of the prices. 41,608 of 49,560 homes have a table, up from 31,430. Each match is one of three: the library's amount agrees, worked out (confirm in PACS), or needs appraiser judgment.
- **Two table matches were wrong in the earlier draft and are fixed:** homes in Anacortes South at $255,000 are on the fair view table, not Parkside, and Saratoga Passage has its own.
- **North and South Skagit follow the Concrete cycle,** as the office moved them in 2026. The neighborhood now decides the cycle, not the town.
- **A view is never read from a comment.** It shows only for a view land table or a view adjustment.
- **The public page does not hold the land tables.** It is built with the answers already worked out.

**Needs appraiser judgment**

- The page says this instead of picking a side when a case is in between: a stipulation between the lines, near a line, or where two lines disagree; a packet rating within one point of the line where it would change; and a land table that is not settled.

**Condition and effective age**

- Tested for counting the same upkeep twice, and left as they were. On 2,075 sales each one explains price on its own, and leaving either out made the fit worse. Lower weights did not make the picks more accurate.

**Filters**

- Property group and present use are one list, called property type. Primary use codes show their names. Building styles that mean the same thing are one choice. Neighborhoods are picked in two steps: the part of the county, then the neighborhood, grouped by kind.

**Map**

- **A street map sits under the parcels:** the county's own base map close in, Esri's topographic map farther out. One button turns it off.
- **Lot lines stay when zoomed out.** Lots too small to see at that distance are left out.
- **Color by** sale price, living area, acreage, year built, quality, condition, or sale date. Each has its own color, light to dark. Sale date runs two ways from January 1. The sale tags take the color too.

**Appeal packets**

- **A confirmed sale stays confirmed** in every packet. PACS Valid Sales start confirmed. Sales staff confirm by hand are kept in the browser and travel in packet files and the settings file.
- **The taxpayer's sales go in the grid** beside the Assessor's, marked with their petition letter. When one cannot, the response says why: not found, no sale on record, not a valid sale, more than five years old, a different kind of property, or a full grid.
- **Stipulations have no sales step.**
- **Respond or stipulate.** The petition step suggests what to do from the Assessor's lines, which are in Settings. It is for the office only and never prints.
- **Mark as mailed is now Lock the sales,** because a lock is all it ever was. It does not send, file, or track anything.

**Public view**

- **Four steps:** your home, choose sales, compare, report. The page picks five to start. People can remove any, add from a list, from the map, or by address, and start over. A report says when a person chose the sales.

**Other**

- A tri level's finished lower level (BMT) is added to total living area when the county's finished basement column is blank. This takes effect the next time the data is packed.

**What was checked**

- Assessed, building, and home site values against the county files: all 80,059 parcels match.
- The land steps, worked out a second way for 48,816 parcels: every one reaches the value on the roll.
- Which sales count, worked out a second way for all 38,804 sales, with and without a PACS list: no differences.
- Top five picks, worked out a second way for 2,114 properties, and 1,314 with a made up PACS list: no differences.
- The office page and the public page pick the same sales for 726 homes.
- 132 appeal packets, the made up petition, and every stipulation rule: no problems.
- With each home's own sale hidden, the middle price missed the real price by a median of 7.9% on 1,688 homes. Version 0.19 missed by 7.5%. The 95% interval for the difference runs from 0.0 points better to 1.0 worse, and most of it comes from the shorter sale window.
- 412 of the 600 properties in the standing check get a full five, against 437 in version 0.19. The shorter window is the main reason.

## 0.19 (December 24, 2026), better unit counts for 2 to 4 unit homes

- **What was wrong.** 73 properties with a 2 to 4 unit use code showed "1 units". Most are houses turned into a duplex, triplex, or fourplex that kept their one house building style. Counted as one unit, they were matched to each other or to nothing.
- **Where the count comes from now.** The building style and description first, as before. When those show fewer than 2, the page reads the count from the appraiser's note in Improvements.txt, or counts separate main areas of 300 square feet or more. With none of these, it says "2 to 4 units" and never 1.
- **What changed in the data.** 46 properties went to 2, 7 to 3, and 5 to 4. 16 have no count anywhere and now say so. No count that was already 2 or more changed, and no other fact on any of the 80,059 properties changed. Only the count is kept in the page, never the note.
- **An unknown count is not a match.** A home with no count takes sales of any count. A sale with no count ranks behind one with the same count, as it did when it showed 1.
- **Effect.** Of the 74 changed properties, those with no comparables went from 34 to 24, and those with a full five went from 6 to 16. Of 350 other 2 to 4 unit properties, the list changed for 12. Of 700 other properties, none changed.

**Learned.** A blank or a 1 in the unit count can mean nobody filled it in. Check it against the use code before trusting it.

## 0.18.1 (December 24, 2026), the office email

- Appeal packets, stipulations, withdrawals, and first letters now print **assessor@skagitcountywa.gov**. They had the county's old address. A browser or a saved packet that still holds the old one is updated when it is opened.
- No scores, limits, or picks changed.

## 0.18 (December 24, 2026), condos and manufactured homes on the map

- **Why they were missing.** The map file holds lot shapes. Condo units and manufactured homes on leased land have a parcel number but often no lot, so they had no spot on the map, in reports, or in appeal packets.
- **Fixed with a second county file,** Assessor Parcel Numbers, which has a point for each account. Homes with living area and no map spot went from 3,567 to 10. The spots for homes already on the map did not change.
- **Some picks and scores change.** When a location was unknown, the tool scored a sale in the same neighborhood as if it were next door. Now it uses the real distance. Of 2,375 homes checked, 2,230 have the same sales in the same order, 28 have the same sales in a new order, and 117 have at least one sale come or go. Most of those are manufactured homes on leased land and condos.
- **Pins no longer cover each other.** When a numbered pin would sit on this home or on another pin, it steps aside with a line to its real spot.
- **Lot lines show when zoomed farther out.**
- **Load county data** takes both map files, and picks the parcel number column even when the file also has a row number column with a similar name.

**Learned.** A missing location scored as zero distance. An unknown should not count as a perfect match, so check how a blank is scored, not only how it is shown.

## 0.17 (December 24, 2026), the Skagit look

- **New look** that grows out of the county's levy rate sheet: a blue bar with the seal hanging from it, blue section bars, ruled boxes, square corners, and gray every other row. The rules are in `src/skagit-tool-style.css`, and what belongs to this page alone is in `src/look.css`.
- **One list.** Each sale is one row with its price bar, highest price first, with this home in its place. The plus sign opens the rest right there. Before, the bars and the list showed the same sales twice.
- **Differences in words.** The compare table says 4% larger or 2 years older in place of a plus or minus number. Facts that match say Same in gray.
- **The map** looks like a parcel map. It now says which homes are not on the parcel map file, instead of leaving a pin out without a word.
- **Always light,** like paper. The dark screen and its two switches are gone.
- **On a phone,** the header slides away as you scroll and a short bar takes its place.
- The printed appeal packets, stipulations, withdrawals, and first letters did not change.
- No scores, limits, or picks changed. 400 homes were run through 0.16 and 0.17 and every pick, score, and price matched.

## 0.16 (December 24, 2026), appeal packets, stipulations, and letters

- **Appeal packets**, in the office view. Same order as the office's packets: letter, property summary with a photo, comments, ranked sales, conclusion, grid, map. The grid prints sideways and holds up to 8 sales. When the recommended value differs from the roll, both show in the ranked sales.
- **Starts from the taxpayer's petition.** The page reads the state's form or the county's online petition, as a PDF or photo, in the browser, finds the home, fills in the fields, and drafts a response to each sale and each piece of evidence.
- **Every field fills itself in and can be changed.** The agreed value on a stipulation is the exception. It stays blank until staff enter it.
- **Choosing sales.** Lock, swap, add, remove, reorder, compare first, undo, and go back to the tool's picks. Any sale can be used, and the page says why it was skipped.
- **Stipulations**, based on the office's form and the state's form 64 0078, with the date lines the state form has.
- **Withdrawal of appeal** and the **first letter** to a taxpayer who files, from the office's own wording. The first letter fills in the year, the sales dates, and the area revalued that year.
- **Links to the sales study.** The letters give the web page where every sale used in the study is listed.
- **Extra sections** with text, photos, or a table, anywhere in the packet.
- **Save and reopen** a packet as a file. Print or save as PDF. Pages say Draft until the checks are done.
- **How we picked** is now a few plain sentences. The office can open the numbers behind it.
- No scores, limits, or picks changed.

**Learned in review**

- Typing one fact in two places is how a packet gets out of step. Each fact is now written once, and the sums are checked before it prints as final.
- A long grid ran off the page for some homes. Checking hundreds of real parcels found it. Looking at one sample did not.
- A made up form did not prove much. The county's online petition is laid out differently from the state's form, and it took a test of its own.

## 0.15 (December 24, 2026), total living area

- **Total living area** is now the size used everywhere: the score, the size limit, more or less desirable, the filters, search results, cards, the report, and the files. It is above ground area plus finished basement. Before, the limit used above ground area alone, and so did most of the score.
- Above ground living area and finished basement still show in the details, the side by side grid, the report, and Excel, right under the total. Above ground is left out when it is the same as the total for every home.
- Settings has **Share given to area above ground**, set to 0. Raise it to bring above ground area back into the score.
- **Picks change.** About 4 in 10 homes have at least one different sale in their top five, and nearly every home with a finished basement does.

**Learned in review**

- Before this change, 38 percent of the sales picked for homes with a finished basement differed by more than a quarter in total living area. Now it is under 1 percent.
- On 700 sold homes, using the total alone came as close to real sale prices as any blend with above ground area (typical miss 8.1 percent, against 8.2 to 8.5), and found a full five more often.
- The totals were checked against the building records. One home counts its basement twice, because the county file lists the basement as its living area.

## 0.14 (December 24, 2026), a clearer picture

- The picture at the top is now one bar for each home, highest price first, with this home in its place among them. The sale price is written on each bar, the words say more or less desirable, and the color says how similar. Press a bar to open that home.
- The middle price line is gone from the picture. The report still gives the middle price in words.
- **Assessed value** replaces market value everywhere. Sales are the market, and an assessment is the office's opinion of it.
- Farm, open space, and timber land says **full value** instead, with a short reason, because its assessed value is reduced by law and cannot be compared with a sale price.
- No scores, limits, values, or picks changed.

**Learned in review**

- The old picture used position twice, for price and for desirability, plus color and two lines, and never said what a dot sold for. The person who asked for it could not read it.
- The county file has two values. They match on 75,627 of 83,671 records. Most of the rest are current use land or frozen values.

## 0.13 (December 24, 2026), how sales are filtered

- Settings has a new page, **Which sales count**. It shows every rule a sale must pass, how many sales each one takes out, and which ones. The count moves as a rule is changed.
- Each deed type can be turned on or off, with its middle price against market value next to it.
- Each rule names the matching sales code in WAC 458-53-080, the sales the Department of Revenue leaves out of its ratio study. One button fills in the state's rules to compare.
- The rule for one price shared by several homes is now a setting. Before, it ran without being shown.
- Sales under $1,000 now give that as the reason. Before, they were listed under deed type.
- How we picked links to the page. It is in the office view only.
- Filters has a new choice, **Kind of sale**, in the office view: open space, estate, quitclaim and gift, sheriff and trustee, manufactured home, lease, easement, and the kinds the rules set aside. Pick any mix. Market sales stay the starting point.
- A sale that is not a market sale is labeled with its kind on the card, the map, Compare, the report, and the Excel and CSV files, and the report says so at the top.
- On a phone, the office view can open Filters before a home is picked.
- The standard rules did not change, and neither did any pick.

**Learned in review**

- Writing the rules out in one place showed three differences from the state's list that nobody had decided on: which deeds count, how far a price can be from value, and a sale of exactly $1,000.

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
