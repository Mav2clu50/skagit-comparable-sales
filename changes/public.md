# Changes to the public page

The public page, `public.html`, has its own version number, change log, and standard settings. Changes to the office page are in [office.md](office.md). The two shared one number until 0.24. Up to 0.21 the history is in [CHANGELOG.md](../CHANGELOG.md).

## 0.32 (December 30, 2026), most similar first

Requested by Danny Hagen after the office's demo. The county data is newer and holds more sales, and what counts as living area and as the same style changed, so many lists changed.

- **The most similar sale is first,** on the screen and in the report. It used to be the highest price.
- **The similarity score shows on every sale,** with a legend that says what each score means.
- **Color means desirability:** green for more desirable, gray for about the same, brown for less. The words and an arrow are always there too.
- **One and a half story, two story, split entry, and tri level count as the same style.** One story stands apart, and is more desirable at the same size.
- **Finished garage area is living area.** So is a room above a garage, a cabin, or a studio when it is finished like an apartment. Decks count as porches.
- **New county data, December 30, 2026.** It includes sales that a later transfer had replaced, 3,314 since 2021 in the whole county, and sales of several parcels are matched by the county's own sale number.
- The new words are in Spanish as well. A fluent speaker has not checked them.

## 0.31 (December 30, 2026), sales the county file had lost

Requested by Danny Hagen, who looked up P59589 and did not see the April 2026 sale of P59626 for $2,250,000.

- **A valid sale stays after a later transfer.** The county file keeps one transfer for each parcel, the latest. P59626 went to an LLC for $0 in October, and that took the sale's place. PACS still lists it, so the page now adds it from there. The same goes for a home that sold twice.
- **How much was missing.** On December 30, 2026, about 980 valid sales of one parcel since 2023 were in PACS and not in the county file. About 210 of them fall in the 9 months on each side of January 1, next to the 2,531 the page already counted there. Their middle ratio of assessed value to price was 0.95.
- **Sales of several parcels are not guessed at.** PACS names one parcel for each sale. It also gives the assessed value of everything in the sale. When that is more than 2 percent off this parcel's value, the sale is set aside, because it may have sold with other parcels. That was about 55 sales since 2023.
- **It checks that the two line up.** If the assessed values in PACS and in the county file are from different years, nothing is added.
- **Sales newer than the county file show too,** once the office codes them.
- **When the county's sale list cannot be reached,** the page works as it did before, without these sales.

**What was checked.** `tests/check_added.py` is new. With nothing added, all 1,227 homes in `tests/check_split.py` show the same sales as before.

## 0.30 (December 29, 2026), phones

Requested by Danny Hagen after a deep dive into using this page on a phone. The sales picked for each home did not change. On a computer the page works as before, except that it also loads in order and can be searched sooner.

- **Search works before everything has loaded.** The homes now arrive in three parts: addresses, then sales, then lot lines. On a weak signal a person can search after about 4 seconds. It was about 24, and the screen was blank until then. If the connection drops, the page says so and offers to try again.
- **Back closes the open window or the map and keeps the home.** It used to leave the page.
- **More sales fit on the screen.** Remove moved inside the opened sale, and Add sits at the end of its row.
- **Plus and minus on the map,** and the box for a home sits at the bottom with a full size close button.
- **The four step bar is gone on phones.** Computers still have it.
- **One search box** finds an address or a parcel number on phones.
- **The report shows on the phone** in a layout that fits, with Save as PDF or print, and Share. The printed page is the same one page letter size report.
- **Compare:** the sale tabs stay in view, Next goes to the next sale, and this home's column shows its assessed value.
- **Large text and zoom** no longer cover or cut off words, at up to 200 percent.
- **Every link and button is at least 44 pixels tall.**
- **A texted link shows a title, a line, and a picture,** and the page has an icon for a home screen.
- **Use my location** finds the lot a person is standing on. The location is used once and not saved.
- **A phone held sideways** has one short bar on top.

## 0.29 (December 28, 2026), what people expect from a home site

Requested by Danny Hagen after a part by part audit against Zillow and Redfin. The sales picked for each home did not change.

- **Beds, baths, size, and sale date on every row.**
- **The home's own recent sale shows under its assessed value,** and its record shows its last recorded sale.
- **The page says how far its sales run.** Someone who bought last week used to read "No sale on record."
- **Filters for bedrooms, bathrooms, and property type.** Property type shows before a home is picked. After that, a home is compared with its own kind.
- **An offer of help when the middle price is more than 10% below the assessed value.** It used to speak up only when the value was above every sale. It now sits right under the sales.
- **Why Zillow or Redfin shows a different number,** in plain words, under Next steps, in Help, and in the full report.
- **The appeal deadline:** July 1 or 30 days after the date on the value notice, whichever is later (RCW 84.40.038), with a link to the Board of Equalization. It is under Next steps, in Help, and on the report.
- **Wording that was not true is fixed.** The page said a home's own sale comes first. The list runs by price.
- **Fixed:** the sale date choices stayed in English on the Spanish page.

## 0.28 (December 28, 2026)

- **The sale date choice shows in full on the opening screen too.** It lost its last letters there in 0.27.

## 0.27 (December 28, 2026), distance

Requested by Danny Hagen. The sales picked for some homes changed.

- **Distance is its own part of the similarity score.** It was folded into Location, where it stopped counting after one mile in the same neighborhood. The old 20 points are now 14 for distance and 6 for neighborhood. Distance scores 100 next door, 70 at a half mile, 57 at one mile, 31 at three, and 0 at ten. The same neighborhood still comes first.
- **Distance is in every grid.** The full report's side by side table had left it out.
- **Heat and fireplace are gone from every grid, report, and Excel file.** They were never part of the score.
- **The sale date choice shows in full,** with its name above it. It was cut off on most screens.
- **Reset clears the home too,** and goes back to the opening screen.

**What was checked.** Each of 1,500 sold houses was hidden and its price estimated from the middle price of its picks, before and after. The typical miss went from 9.1% to 8.9%, too small a gap to call a gain, and 95.9% got a full five, up from 95.3%. Heavier distance weights came a little closer in price but left more homes with a short list. `tests/check_picks.py` works out the new score separately and matched on 1,120 properties.

## 0.26 (December 25, 2026), new reports

Requested by Danny Hagen. The sales picked for each home did not change.

- **Both reports print on upright letter paper,** with larger type and much less text.
- **One page report.** Each sale has a price bar, how it compares, and two short lines: what is better and what is worse. The table of facts moved to the full report.
- **Photos of each home, on by default,** with a switch that turns them off. The choice is remembered on that device. They come from the county website. A saved report file links to them, so it needs the internet to show them. A PDF keeps them.
- **Full report is two pages, down from four.** Page one is the one page report. Page two has every fact, how the sales were picked, and what the words mean.
- **Report language.** English or Español, chosen in the report panel, whatever the page is in.
- **Next steps for owners:** who to call and where to go to disagree with a value or ask about an exemption.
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
- **"Older sale" is only said of older sales.** A sale after the usual dates now says "later sale." It used to say older.
- Quality and condition are always named when they differ, even where a setting gives them no weight.

## 0.25.1 (December 25, 2026), map colors over the street map

- Colors over the street map now match the color key. The background was dulling them.
- On a phone, the map credit moved to the bottom corner, out from under the Color by box, and **Show everything** keeps the numbered sales above the color key.

## 0.25 (December 25, 2026), better map colors

Requested by Danny Hagen. The sales picked for each home did not change.

- **The ranges fit the homes on the map.** They come from what is on the screen, rounded to clean numbers, so acreage breaks at 0.12 to 0.3 acres in Mount Vernon and at 10 to 80 acres across the whole county. They change only after the map stops, and only when the ones in use no longer fit. Before, most were the same everywhere.
- **Sale price and sale date color every open market sale** in the dates chosen, with a small square on each. Before, only the sales in the list got a color, so the map looked blank.
- **Living area, year built, quality, and condition color homes only.** Stores and schools used to show as very large homes.
- **Stronger colors.** Each fact has its own family, and each step is clearly darker than the last. Numbered sales get a ring in their color.
- **Color shows when zoomed far out,** and quality and condition no longer put nearly half of all homes in one range.
- **Color by is on the phone map.** Phones did not have it.

## 0.24 (December 25, 2026), new matching rules shared with the office page

These came with the office page's staff audit fixes, before the two pages were separated. On 1,227 properties, 560 lists changed: a different sale, order, score, or direction. How each rule was tested is in [office.md](office.md).

- **New settings for Anacortes, Sedro Woolley, and Concrete.** Living area gets half its usual weight, and each has its own direction strengths.
- **Farm homes are compared with homes on their own land** as well as other farm homes.
- **Between sales within 2 points of each other, the one closest to January 1 goes first.**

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
