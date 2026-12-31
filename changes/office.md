# Changes to the office page

The office page, `index.html`, has its own version number, change log, and standard settings. Changes to the public page are in [public.md](public.md). The two shared one number until 0.24, so it skipped 0.22 and 0.23, which only changed the public page. Up to 0.21 the history is in [CHANGELOG.md](../CHANGELOG.md).

## 0.36 (December 30, 2026), a simpler appeal packet

Requested by Danny Hagen, for the two people who answer appeals. It is made for a desktop. He chose the layout from three drawings.

- **One screen in place of five steps.** The left side lists what needs a person, then the sales, then everything already filled in. The right side always shows the packet as it will print.
- **Each sale is one line,** with one button to confirm it. The Sales step used to show 68 buttons and boxes for five sales, 12 on each one. Everything else about a sale opens when its line is pressed, and the rare things are one step further in.
- **Needs you** goes straight to the box that settles each line, with the cursor in it. Sales waiting to be confirmed share one line. A sale whose rating is too close to call is on the list too, with the two ratings to choose from.
- **A table to swap or add a sale** lines up the next best sales with this home and the sales already in the packet. The rating in the table is the one the packet will print.
- **Upload an appeal PDF** is now the main button on the opening screen. Beside it are a batch, starting without a PDF, and going back to the packet still in this browser.
- **The petition's pages** show on the right while someone checks what was read from them. The taxpayer's own sales show our response, with the boxes for what was read behind Correct what was read.
- **A sale the office already coded as valid counts as confirmed,** from the PACS list or from the county's sales file. When the two differ, PACS decides. Staff confirm only the rest. A sale the sales file codes as anything else says so when its line is opened.
- **The packet names the kind of sale from the county's own code,** the same as the search page. Before, an estate sale could print as Other deed, and a timber sale as Current use sale.
- **More of the preview can be clicked:** our response to each of the taxpayer's sales and papers now goes to its box.

**Batches from one neighborhood**

- **Packets are ready ahead of time.** Each one is made as its appeal is read. The list is grouped by neighborhood and says what is left on each.
- **Hearing details are set once** for a neighborhood: the hearing date, the letter date, and who signs.
- **An answer about the same taxpayer sale carries over** to the other appeals that list it, and waits there for someone to check it. It goes on its own only where the tool's draft left a blank about the sale itself. Where the draft compares the sale with the home, the answer is offered instead.
- Danny Hagen chose these from four ideas. Printing finished packets together was left out.

Nothing was taken away, and no score, pick, or rating changed. Packets saved before this version open as they did.

**What was checked.** `tests/check_screen.py` is new. It works a made up appeal from the upload to the final print by pressing the real buttons. `tests/check_batch.py` does the same for a batch from one neighborhood. On 34 properties the printed words match 0.35, apart from the word Draft where a sale is now confirmed from the start and the kind of sale on 3 of them, and so do packets saved by 0.35 and opened here. The picks are the same on all 1,227 properties checked. Nobody in the office has worked a real appeal on this screen yet.

## 0.35 (December 30, 2026), what the appraisers asked for after the demo

Requested by Danny Hagen from the office's demo notes. Brian asked for the extra kinds of sale.

**The list, the comparison, and the report**

- **Most similar first,** on the screen, side by side, and in the report. The response packet runs by sale price, highest first, unless staff move a sale by hand.
- **The similarity score shows on every sale,** with a legend: 85 to 100 very similar, 72 to 84 similar, 60 to 71 somewhat similar, under 60 a weak match.
- **Color now means desirability,** not similarity: green for more desirable, gray for about the same, brown for less. The words and an arrow are always there too.
- **Other structures** is a new row: what it is, square feet, and quality, for carports, machine sheds, general purpose buildings, barns, pools, docks, and the rest. It shows when this home or a sale has one. The names are the ones in the office's appraiser manual. Yard extras such as hot tubs, and rooms over a garage that are not finished like an apartment, are left out at the office's request.
- **Kind of sale** is on the comparison, the report, and the packet whenever a sale is not an ordinary valid sale.

**New county data, December 30, 2026**

- **The page reads the county's sales file now.** It has every transfer with the office's own sale type. The main file keeps only the latest one. That put the office's type on 14,514 sales and brought back 3,314 that a later transfer had replaced. Seller and buyer names are in that file. They are never read and are not in the page.
- 30 sales of several parcels were left out, because one of their parcels is no longer on file.

**What a home is, Danny Hagen's corrections the same evening**

- **One and a half story, two story, split entry, and tri level count as the same style.** One story stands apart, and is more desirable at the same living area. On 3,789 single family sales from 2023 on, one story brought 6.8% more than two story (95% range 5.6% to 8.1%), holding living area, quality, condition, age, lot, baths, garage, and neighborhood the same. It is a log price regression with neighborhood fixed effects and HC3 errors. One and a half story and tri level were not different from two story. Split entry was 5.0% higher, but with few sales and a wide range. One story with a basement was 9.6% higher, so it counts as one story. The setting is 7%.
- **Finished garage area (GARFIN) is living area.** So is a room above a garage (LOFT) or a cabin or studio (C-S) when it is finished like an apartment or a house. The county's living area leaves all of these out, so nothing counts twice. 1,577 properties gained 897,260 sq ft. On 336 of them it is the only living area on file. It has its own row, Finished garage, loft, or studio.
- **A second unit is credited once.** On a 112, 113, or 185 property, when the second unit is a studio, loft, or garage finished like an apartment, only its living area counts toward desirability. The property still ranks behind homes with no second unit.
- **Decks count as porches.** The row is now Porch and deck sq ft.
- The middle miss of the market estimate stayed at 7.0%, so this did not change accuracy.

**Finding sales**

- **Presets were remade.** Same neighborhood. Tight match, which stays within 3 miles and on the same kind of water. Same kind of waterfront, shown only for waterfront homes. Acreage, shown only for 2 acres and up.
- **Waterfront goes by the water it is on,** read from the land table, such as Lake McMurray inside Conway waterfront. A waterfront home gets sales on the same water first, then three years back, then water the office said can fill in. Fresh and salt water stay apart, except that Fidalgo salt water can fill in for Lake Campbell. Cavanaugh and Tyee are mostly recreational, so they stay apart from the full time lakes. Guemes and rivers stand alone. The page says when it used other water.
- **Lake Campbell, Lake Erie, and Trafton Lake** are told from the Fidalgo salt water by where they sit on the map, because their land tables are not settled from the download.
- **Filters take more than one choice.** Neighborhoods can be saved as a group that crosses a district line, and a group counts as one area in the score. Five come with the page: Alger and Highway 9; La Conner Ag, Conway Ag, and Pleasant Ridge; Mount Vernon Suburban and Big Lake; Concrete West and Lyman/Hamilton; and the Fidalgo, Swinomish, and Samish waterfront.
- **New building, estate, current use, and timber sales** are used from the start. Staff can also turn on other with a reason, improved after the sale, a ratio under 25 or over 175 percent, and plottage or partial interest. Each one is labeled wherever it shows. Settings, Limits, turns any of them on or off.
- **A sale of a home with one detached unit (112)** can be used for an ordinary home. It ranks behind one without a second unit, and the page says so.
- **A sale can be entered by hand** on a parcel with no sale on file. The facts come from our records. It is marked as entered by the office everywhere, and stays in that browser.

**Appeals**

- **A list of appeals.** Add several PDFs at once. Each one gets a suggested outcome, and opens as its own packet. The list can be saved to Excel.
- **A suggested outcome for each appeal:** response packet, appraiser review, or stipulation, from our value as a percent of the market. It goes to an appraiser when the sales point both ways, when they sent an appraisal, or when something they sent has to be checked first, such as a cost to cure. The two lines are typed in Settings and are not in this public code. The market figure is the middle of up to 12 similar sales, or the appraiser's own number once it is typed.
- **Appeals that promise evidence later.** When the box that says more evidence is coming is checked and nothing is attached, the page says a response can go ahead, and drafts one that cites WAC 458-14-066.
- **Agents** print as C/O under the owner's name on every address.
- **Names, addresses, and reasons get capitals and spacing fixed.** The words are not changed.
- **Assessed values and the property's facts fill in from our records.**
- **Press any part of the preview** to go to the box it comes from.
- **Handwriting gets a best guess,** with how sure the page is and a button to confirm it.
- **A sale written 12345/23456** is read as one sale of both parcels.

**What was learned**

- **The suggested outcome sorts work. It does not decide anything.** On 1,351 homes that sold within 9 months of January 1, the middle price of similar sales missed the real price by 7.0% at the middle, and one in ten missed by more than 23%. About half go to an appraiser because the sales point both ways. Of those still called a response packet, 56% belonged there. Of those still called a stipulation, 48% belonged there and 17% belonged at the other end.
- The petition's own check boxes sit right under its table of sales, and the page was reading them as three more sales.
- The county file's finished basement column already leaves out low quality finish (BML), which is how the office wants it. On 1,206 homes with one, 1,199 matched exactly.
- Most sales the office coded Timber are land with no house on it.

**What was checked.** `tests/check_feedback.py` is new and covers each item above with made up petitions. Real handwritten appeals have not been tried.

## 0.34 (December 30, 2026), sales the county file had lost

Requested by Danny Hagen, who looked up P59589 and did not see the April 2026 sale of P59626 for $2,250,000.

- **A valid sale stays after a later transfer.** The county file keeps one transfer for each parcel, the latest. P59626 went to an LLC for $0 in October, and that took the sale's place. PACS still lists it, so the page now adds it from there. The same goes for a home that sold twice.
- **How much was missing.** On December 30, 2026, about 980 valid sales of one parcel since 2023 were in PACS and not in the county file. About 210 of them fall in the 9 months on each side of January 1, next to the 2,531 the page already counted there. Their middle ratio of assessed value to price was 0.95.
- **Sales of several parcels are not guessed at.** PACS names one parcel for each sale. It also gives the assessed value of everything in the sale. When that is more than 2 percent off this parcel's value, the sale is set aside, because it may have sold with other parcels. That was about 55 sales since 2023.
- **It checks that the two line up.** If the assessed values in PACS and in the county file are from different years, nothing is added.
- **Sales newer than the county file show too,** once the office codes them.
- **Settings, Which sales count,** says how many came from PACS, and has a new kind of sale in the filter, May include other parcels.
- **The sales summary, area statistics, and market change figures use these sales too,** so those numbers can move a little.
- **When the county's sale list cannot be reached,** the page works as it did before, without these sales.

**What was learned.** The page already said an earlier sale can be in PACS and not here. A weekly download would not have fixed it, because each one keeps only the latest transfer.

**What was checked.** `tests/check_added.py` is new. With nothing added, all 1,227 homes in `tests/check_split.py` show the same sales as before.

## 0.33 (December 29, 2026), shared phone fixes

Nothing changes on a computer. On a phone, the page picks up the map buttons, larger targets, large text, and report preview made for the public page.

The number 0.30 was held for this work and never went live on this page.

## 0.32 (December 29, 2026), the same sales as the public page

Requested by Danny Hagen, who found different sales for one home on the two pages.

- **The list shows the most similar sales.** This page also tried to show one more desirable and one less desirable sale. That swapped in sales that were farther away or less alike. The public page stopped doing it in 0.23.
- **Appeal packets follow the same rule,** so an owner who looks up the home is less likely to see sales that are not in the packet.
- **The rule is still in Settings,** under Choosing the top sales. Settings already saved in a browser, saved presets, and settings files from before 0.32 turn it off once.

**What still differs.** When fewer than five close sales exist, the public page looks further to fill its list. A packet still does not look for one sale above and one below the assessed value, because its conclusion says where the value falls. The lists try to.

**What was learned.** Tried on 605 single family homes, about half had a different sale on the two pages. The sales swapped in were a median of 0.8 miles away against 0.5, scored 77 against 81, and 55 percent were in the same neighborhood against 75. With the rule off, 14 percent differ, nearly all because the list was short.

**What was checked.** `tests/check_picks.py` works out the picks a second way, with the rule off and with it on.

## 0.31 (December 29, 2026), start an appeal packet from a parcel

Requested by Danny Hagen. The number 0.30 is taken by the phone work waiting for review.

- **A packet starts from any property, with no appeal in hand.** Press **Appeal packet** beside Details and Owner's view, or press **Appeal packets** at the top and type a parcel number or address.
- **It opens on the sales.** It used to open on a page that asked for the petition. That step now says none yet and can be passed over.
- **A petition that comes in later joins the packet already started for that home.** It fills in what is blank and adds the owner's sales. The sales staff chose, their locks, and what they typed all stay. Dropping the PDF on the page used to start a new packet.
- **Check and print has one line for what only the appeal can answer:** the taxpayer's name, mailing address, and BOE number. Pages still print with the word Draft until those are filled in.
- **A warning before a packet is replaced.** This browser holds one packet at a time. After a refresh, starting another used to take its place without saying so.

The sales picked for each property, the scores, and the printed pages did not change.

**What was learned.** All of this could be done before, but the button was under the sales list and everything else asked for a PDF first. A step that is optional has to say so.

**What was checked.** `tests/check_start.py` presses the real buttons on a computer and a phone, and adds a made up petition after a refresh.

## 0.29 (December 28, 2026), calmer top, one set of numbers, and the owner's view

Requested by Danny Hagen after a part by part audit against Zillow and Redfin. The sales picked for each property did not change.

- **One number for each sale.** The list, the map, side by side, Excel, and the reports all run from the highest price to the lowest. The list and map used to number sales by score. Appeal packets keep the order staff put them in.
- **Beds, baths, size, and sale date on every row.**
- **The home's own recent sale shows under its assessed value,** and its record shows its last recorded sale. The county file holds only the most recent sale of each property, and the page now says so and how far the sales run.
- **Owner's view.** One press shows the sales the public page picks for this property, and how many are also in ours. **Show these on our map** puts them in the list. A link an owner shared can be pasted in the search box.
- **Market change section for packets.** One press drafts it from the county file: sales and median ratio by quarter, and the change in price a month. The method is a sales ratio trend: a straight line through the log of assessed value over price by month of sale, with HC3 standard errors and a 95% range. Ratios more than three interquartile ranges past the quartiles are left out. It uses the subject's inspection cycle, or the county when the cycle has too few sales. When prices were moving, it leaves words in brackets for the appraiser and Check will not pass until they are filled in.
- **A calmer top.** Load county data moved into Settings. The sales summary starts as one line. The public page's welcome lines are gone.
- **The Board's email is BOEhearings@skagitcountywa.gov,** including in browsers that had saved the old one. Lot size is labeled in the packet's sale lists.
- **Wording that was not true is fixed.** The page said a home's own sale comes first and that the closest matches come first. The list runs by price.
- **The owner handout gives the appeal deadline:** July 1 or 30 days after the date on the value notice, whichever is later (RCW 84.40.038).
- **When a petition relies on an online estimate, such as Zillow's,** the drafted answer now points to RCW 84.40.030(3), which says real property value must be based on sales of the property or similar properties within the past five years, with cost and income considered in addition. It no longer says what the Board "has recognized," which rested on one 2025 order, or that an estimate is weak because a computer model made it.

**What was checked.** `tests/check_owner_view.py` compares the owner's view with the public page on over 400 properties and 40 shared links, and works out the market change figures a second way. In the December 2026 file, prices of single family homes show no measurable change across the county or in the four cycles with enough sales to tell. Condos fell about a third of a percent a month across the county.

## 0.28 (December 28, 2026), the office's own voice and the Board's 2025 orders

Requested by Danny Hagen, who wants the drafts to keep the voice of the office's responses.

- **The drafted comments open the way the office's 2025 responses do:** why the search was made, how many sales it found, how many the appellant supplied, and which of those are in the response. The facts that follow now cover every sale in the grid, the petition's included.
- **The drafted conclusion closes the same way,** with "the best available market evidence" and a recommendation to sustain the value. It says the value has good support only when it falls within the range of the sales.
- The town comes from the county file, so it cannot be left over from another packet.

**Learned from 35 petitions and 40 orders of the Board, all from 2025.** None of them is in this repository.

- **The county printout settles the parcel number.** The Board's office puts one at the back of most packets. When the form's number is unreadable, a printout for the address on the petition is used, and one that matches nothing else is offered as the answer. It also gives this year's value when there is no notice.
- **The state's form reads now.** Each amount sits in its own ruled, shaded box, which hid it from the reader. The boxes are read one at a time and count only when they add up.
- **A table of sales the owner typed up is read,** row by row, by address or parcel number. Two petitions had 18 sales in tables that were missed.
- **More of what owners argue gets a drafted answer:** the size of the increase, online estimates, asking prices, price per square foot, other people's assessed values, no recent inspection, a softening market, and taxes. The answers follow what the office told the Board and what the orders said. What only an appraiser knows is still left in brackets.
- **A petition with no sales, appraisal, or reports** brings up the Oral testimony only notice, one press away.
- **No more than three of the owner's sales go in the grid on their own,** the most similar first. No 2025 response used more than three. Staff can still add any of them.
- **A warning about unfinished basements.** The one value the Board overturned turned on a sale with a large basement that was unfinished in our records and finished in its listing. Check and print now names any sale with 500 square feet or more. That is 95 of 2,747 recent home sales.
- An appraisal's value is no longer taken from the county page behind it.

**What was checked.** Each of the 35 petitions was read before and after, and compared with the Board's order and with the page by eye. Opened straight to the right home: 31, now 34, and the last one asks with the right home filled in. This year's value: 27, now 34. The value the owner asks for: 26, now 30, and the five left blank are all in handwriting. Nothing was read wrong before or after. `tests/check_petition.py` has a made up state form packet with each of these in it.

## 0.27 (December 28, 2026), real appeal packets, distance, and calmer settings

Requested by Danny Hagen, after ten appeals filed this year were run through the page. Before this version three of the ten opened. The other seven stopped at "The parcel number could not be read." Now all ten open to the right property.

**Reading an appeal**

- **Shaded rows are read.** The county's form prints the owner's sales on gray bands, and the scan reader skipped the darker ones without saying so. Four of the ten had sales on rows that did not read.
- **The parcel number is found** even when the box on the form runs through the words beside it, or the owner left off the P.
- **The Notice of Value is read,** with last year's figures, this year's, and the year. Most owners had typed last year's value on the petition. The page now says so and uses the notice. A figure from the notice counts only when the amounts add up, the total is printed twice, or it matches the county file.
- **The parcel number has to agree with the address.** If they do not, the page asks which home it is. One digit read wrong can be someone else's property.
- **It knows what else comes with an appeal:** the checklist cover sheet, the back of the notice, a letter of authorization, a reason that runs over to the next page, county parcel printouts, an agent's list of sales, real estate websites, market reports, and full appraisals. Sales in any of them join the owner's list once, with the price and date.
- **An appraisal is one piece of evidence,** however many pages, with its value, date, and sales filled in.
- **When the owner mixed up digits,** and one sale on record has that price that week, the page offers it as the one they may have meant.
- **Add more evidence** takes files that come in later and keeps everything staff have written.
- **Drop a PDF anywhere on the page,** or pick several at once. An appeal dropped on Load county data goes to the right place.
- **Handwriting is left blank** where the reader is not sure, with a note to fill it in from the page.
- The petition number comes from the file name when it has one, such as 26-001.
- Each of the owner's sales shows how far it is from the home, on screen and in the printed response.

**Sales**

- **Distance is its own part of the similarity score.** It was folded into Location, where it stopped counting after one mile in the same neighborhood. The old 20 points are now 14 for distance and 6 for neighborhood. Distance scores 100 next door, 70 at a half mile, 57 at one mile, 31 at three, and 0 at ten. The same neighborhood still comes first.
- **Distance is in every grid.** The full report's side by side table had left it out.
- **Heat and fireplace are gone from every grid, report, and Excel file.** They were never part of the score.

**When a home is opened**

- **Sales like this one** sums up the whole group before the top five: how many are very similar, similar, and somewhat similar, and how many are more, about as, and less desirable, each with its average and median price.
- **Press a number to see those sales** in the list and on the map.
- **More about these sales** has the price range, where the assessed value falls among the prices, the same neighborhood, the median size and year built, distance, and sale dates. It has no price per square foot and no assessed values of the sales, the same as the grids.
- The group is every sale inside the limits, dates, and filters that scores 60 or more. With Distance on Closest first it covers the whole county, so it is larger than the All button, which stops at the area the top sales came from. The home's own sale is left out. Prices are as paid.
- It can be hidden, and the page remembers.

**Draw an area**

- **A drawn area now gives its own statistics,** with or without a home picked: average and median price, range, median ratio, COD, PRD, and PRB, the number of properties, median and total assessed value, and the share that sold. A table breaks the sales down by neighborhood and by when they sold.
- **One kind of property at a time,** so a commercial sale does not swamp the average. It starts with the kind of the home picked, or the kind with the most sales, and a box switches it.
- COD and PRD need ten sales. PRB needs twenty and comes with a 95% range from HC3 standard errors. Ratios are this year's assessed value over the price as paid, with no change for time, so this is a quick look and not a ratio study. When PACS sale types cannot be reached, the price screen in Settings has already dropped the farthest ratios, which makes a COD look better than it is.

**The top bar**

- **Sold, Distance, and Preset show their whole choice.** Each has its name above it, and the three sit on a row of their own. Before, every one of them was cut off, even on a wide screen.

**Appeal packets**

- **Oral testimony only** is a new choice beside First letter: the one page notice to the Board for a petition with no sales to answer. The wording follows the office's own notice and can be edited. If the petition does list sales, the page says so.
- **The drafted comments say how many sales the petition listed** and which ones are in the grid, by their petition number, the way the office's 2025 responses do.

**Settings**

- **Settings opens on a short list.** Each line says what that group is set to now and opens its own page. Every setting is still there. The two fine tuning groups, presets, and files are under one line at the bottom.
- Long groups have short headings. The Save buttons show only when there is something to save.
- Settings saved before this version move over on their own. A saved Location weight is split between distance and neighborhood the same way.

**What was checked.** Each of 1,500 sold houses was hidden and its price estimated from the middle price of its picks, before and after. The typical miss went from 9.1% to 8.9%, too small a gap to call a gain, and 95.9% got a full five, up from 95.3%. Heavier distance weights came a little closer in price but left more homes with a short list. `tests/check_picks.py` works out the new score separately and matched on 1,120 properties.
`tests/check_groups.py` works out every count, average, and median in the new summary a second time and compares it with the screen, and does the same for the ratios, COD, PRD, and PRB of areas drawn at random.
`tests/check_petition.py` now makes up a packet with every pattern above.

**Learned.** A reader that skips a row says nothing. Compare what was read with the page before trusting it. Cleaning up a scan can also make a good page worse, so only the shaded bands are touched.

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
