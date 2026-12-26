# Changes to the office page

The office page, `index.html`, has its own version number, change log, and standard settings. Changes to the public page are in [public.md](public.md). The two shared one number until 0.24, so it skipped 0.22 and 0.23, which only changed the public page. Up to 0.21 the history is in [CHANGELOG.md](../CHANGELOG.md).

## 0.26 (December 25, 2026), a work sheet and a handout

Requested by Danny Hagen. The sales picked for each home did not change. The report used to be a near copy of the public one.

- **Work sheet, for staff.** Page one has each sale's price bar, similarity, and what is better and worse. Page two shows whether the sales surround this home, fact by fact, every fact side by side, and the next five sales with what held each one back.
- **Handout, for the property owner.** One page with the sales staff picked.
- **Photos of each home, on by default,** with a switch that turns them off. The choice is remembered on that device. They come from the county website. A saved report file links to them, so it needs the internet to show them. A PDF keeps them.
- **The handout prints in English or Spanish.** The work sheet is for staff and stays in English.
- **A sale has the same number on the work sheet and the handout,** from the highest price to the lowest. The search page and Excel still number by similarity.
- **No range from one or two sales.** The work sheet says there are too few. A crowded work sheet goes to a third page instead of shrinking.
- **Parcel numbers and full sale dates.** Every sale shows its parcel number beside the address, and the table of facts has the full sale date. The first draft had dropped both.
- **One plain count under the prices,** such as "4 of these 5 sold for more than the assessed value." When the value is above every sale, the report says so, the way the screen does.
- **The value has its year,** and a property with no assessed value says so in place of a blank.
- **"One above and one below" prints only when it is true.**
- **Prices that run against the rating are noted,** "Sold low for what it offers" or "Sold high for what it offers," as on the screen.
- **No type under 9 point.** Crowded pages get tighter rows first. Lines with nothing to say are left out.
- **Photos have descriptions** for people who use a screen reader, and a line says they may not show recent changes.
- **A saved report fits a phone.** Bare land is called a property, not a home.
- **Maps are cleaner.** Town names stay clear of this home and the numbered sales, and only sales in the report show.
- **No more old transfers.** A home's own sale from decades ago no longer prints at the top.
- **More than five sales go on to another sheet** instead of shrinking the type.
- Quality and condition are always named when they differ, even where a setting gives them no weight. In Concrete and Darrington condition has no weight in the direction, so a sale can be in worse condition and still say "More desirable." The setting did not change.

**Learned.** The county's photo server shows its photos to any page but does not let a page copy them, so the report cannot hold small copies. Each photo is drawn small just before printing instead, which took a test PDF with full size photos from 10 MB to under 2 MB. If Central Services turns on sharing for that folder (a CORS header), saved report files could hold the photos too.

## 0.25.1 (December 25, 2026), map colors over the street map

- Colors over the street map now match the color key. The background was dulling them.
- On a phone, the map credit moved to the bottom corner, out from under the Color by box, and **Show everything** keeps the numbered sales above the color key.

## 0.25 (December 25, 2026), map colors staff can edit

Requested by Danny Hagen. The sales picked for each home did not change.

- **Edit colors.** Staff choose which facts are in the Color by box, set their own ranges or let them fit the map, pick a family of colors, and change any one color. Bedrooms, bathrooms, garage size, finished basement, living area above ground, and effective year built can be added. Changes stay on that device and never reach the public page.
- **The ranges fit the homes on the map.** They come from what is on the screen, rounded to clean numbers, so acreage breaks at 0.12 to 0.3 acres in Mount Vernon and at 10 to 80 acres across the whole county. They change only after the map stops, and only when the ones in use no longer fit. Before, most were the same everywhere.
- **Sale price and sale date color every open market sale** in the dates chosen, with a small square on each. Before, only the sales in the list got a color, so the map looked blank.
- **Living area, year built, quality, and condition color homes only.** Stores and schools used to show as very large homes.
- **Stronger colors.** Each fact has its own family, and each step is clearly darker than the last. Numbered sales get a ring in their color.
- **Color shows when zoomed far out,** and quality and condition no longer put nearly half of all homes in one range.
- **Color by is on the phone map.** Phones did not have it.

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
