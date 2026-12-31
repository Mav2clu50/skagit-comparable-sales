# Skagit comparable sales

Finds recent sales like a Skagit County property and shows them on a map, side by side, and in a report. Staff can also turn the sales into an appeal packet, a stipulation, or a letter. It is one web page with no login, no server, and no cost. Built for the Skagit County Assessor's Office by Danny Hagen, Skagit County Assessor.

**Open the tool:** https://mav2clu50.github.io/skagit-comparable-sales/

**Status:** both pages are in testing. Each page has its own version number, at the bottom of the page, and its own changes: [public](changes/public.md), [office](changes/office.md). It is not a public service yet, and its results are not an official determination. AI helped write the code. The scores and figures come from fixed formulas, not from AI.

## For other counties

You are welcome to use this. It is free, and it can read another county's data.

- **See it work.** Open the link above and search for an address.
- **Make your own.** Open the [maker](https://mav2clu50.github.io/skagit-comparable-sales/make/), type your office's name, choose a file of properties and sales, and download a finished page with your name, seal, and homes in it. No code, no account, and nothing to install. Your file never leaves your computer.
- **Read how it works first,** in plain words, in the [guide](https://mav2clu50.github.io/WSACA/skagit/comparable-sales/).

[ADOPTING.md](ADOPTING.md) is for an office that also wants the office page with appeal packets, which still takes someone comfortable editing files. `examples/made-up-county.csv` is a small made up county to practice with.

It is a tool to help an appraiser choose and explain sales. It does not set values or adjust prices.

## What testers should know

- **Sale types come from PACS.** The page matches each sale to the county's list of coded sales, 2023 on. A Valid Sale counts as reviewed. The county file keeps only the latest transfer of each parcel, so a sale that a later transfer replaced is added from the same list. Older sales, and homes on leased land, still go by deed and price rules.
- **Values are the county's own.** Assessed, building, and home site values come straight from the download. The page never makes one up.
- **Land tables are worked out, not given.** Confirm the 3 digit code in PACS before you rely on it. One that is not settled says it needs appraiser judgment.
- **The sales did not set anyone's value.** Values come from a ratio study, neighborhood by neighborhood.
- **Prices are never adjusted.** The page shows how far each sale is from January 1 instead.
- **Settings stay in your browser.** To share yours, save a settings file from **County data, backup, or start over** in Settings and send it to another tester.
- **Public page** at the top of the page on a computer, or in the menu on a phone, opens the separate page the public would use, including Spanish. That page has no link back to this one. A fluent speaker has not checked the Spanish yet.
- **The public page looks further than this one.** When fewer than five close matches have sold, it fills the list with older or less alike sales and marks each one. So a taxpayer may bring in a sale the office page did not pick.

## Appeal packets, stipulations, and letters

Office view only, in English, and made for a desktop. There are four ways to start.

- **From an appeal.** Press **Upload an appeal PDF** on the opening screen, or drop the PDF anywhere on the page.
- **From a property.** You do not need the appeal. Pick a home and press **Appeal packet**, or press **Start without a PDF** and type a parcel number or address. It can be worked on, saved, and printed as a draft. When the petition comes in, add it under Taxpayer and dates or drop it on the page. It joins the packet you started and keeps what you did.
- **From a stack of appeals.** Press **Upload a batch**. Each one gets a suggested outcome and opens as its own packet. See Working a neighborhood below.
- **From where you left off.** The opening screen offers the packet still in this browser.

The packet is one screen. The left side has three parts, and the right side shows the packet as it will print.

1. **Needs you** lists only what a person has to do. Press a line and it goes to the box that settles it. When the list is empty, the packet prints without the word Draft. **Worth a look** holds things that do not stop it.
2. **Sales** is one line for each. A sale coded as valid in PACS or in the county's sales file is already confirmed. Press **Confirm** on any other once the office has checked it. That holds for every packet. Press the line to open a sale: how it compares, swap it, or remove it. The rest is under **Everything else**: wording, an office note, corrected facts, order, and locking. **Swap it** and **Add a sale** turn the right side into a table that lines up the next best sales with this home and the sales already in the packet. Any other sale can be found by address, parcel number, or on the map. The page says why it passed on it and still lets staff use it.
3. **Already filled in** holds everything else, closed: the taxpayer and dates, values, our response, the comments, the property, extra sections, and the letter wording. Each one opens when it is needed, one at a time.

Click any part of the packet on the right to go to the box its words come from. While someone checks the petition, its own pages show there instead. The page knows the state's form REV 64 0075 and the county's online petition.

The list at the top switches between the **appeal packet**, the **stipulation**, the **withdrawal of appeal**, the **first letter** to a taxpayer who files, and the **oral testimony only** notice. All of them use the same facts, so nothing is typed twice. The sales grid prints sideways and holds up to 8 sales on a page.

**Working a neighborhood.** The batch list is grouped by neighborhood, because hearings are.

- Every packet is made as its appeal is read, so it is ready when someone opens it. The list says what is left on each one, and the ones with the least left come first.
- **Set hearing details** puts the hearing date, letter date, and who signs into every packet in that neighborhood, or on the whole list. It shows the last day to send them. A packet where someone typed another hearing date keeps it unless they choose to change it. Appeals added later get the same details.
- When the same taxpayer sale is in several appeals, an answer that fills the blank in the tool's draft goes to the others. An answer to a draft that compares the sale with the home is only offered, because each home is different. Nothing carried prints as final until someone presses **It fits** or changes the words.
- Each home still gets its own most similar sales. The list never puts one set of sales in every packet.

What to know:

- **Nothing is sent anywhere.** The petition is read by files in `reader/`, inside the browser. Names, petition numbers, and notes stay in that browser and in the file staff save. The petition's pages are not put in the saved file.
- **Respond or stipulate** is a suggestion for the office. It never prints. It compares our value with the market: the appraiser's own number when there is one, or the middle of up to 12 similar sales. That middle put 51% of 1,351 sold homes in the right one of three groups, so an appraiser has to look at every one. The lines it uses start empty, because this page and its code are public. Type the office's own in Settings, or load a settings file from someone who has them. Never put them in this repository.
- **The agreed value on a stipulation is never filled in.** Staff enter it.
- **Lock the sales** only keeps the sales in a packet from being changed by accident. Keep track of appeals where you do now.
- **A packet never changes a score, a limit, or a pick.** Corrections in a packet stay in that packet.
- **Ratings come from the direction strengths.** Within 5 percent is comparable, up to 15 percent is slightly superior or inferior, and past that is superior or inferior. Staff can change any of them.
- **The send by date** counts back 21 business days from the hearing without legal holidays (RCW 84.48.150, RCW 1.16.050). Staff should check it.
- Words in [brackets] in a drafted response are questions for staff. The packet stays a draft until they are gone.
- **Scanned appeals work.** Typed forms, the Notice of Value, county printouts, an agent's list of sales, and appraisals read well. Handwriting gets a best guess, marked with how sure the page is, for staff to confirm.
- Reading a petition works from the web address, not from a copy of the page opened from a folder.

## How the top five are picked

1. **Limits.** A sale has to be the same kind of property, close in size, age, quality, condition, and lot size, and match on waterfront. Property with no living area on record is compared only with other property that has none, and a home site can match any other home site.
2. **Score.** What is left is scored from 0 to 100 on total living area (above ground, finished basement, and finished garage area, loft, or studio), distance, neighborhood, quality, age, condition, building style, lot size, sale date, home site, and view. The same neighborhood comes first. Distance scores 100 next door, 57 at one mile, and 0 at ten. The home site is compared by the value the county recorded for it, after modifiers, because land table prices are only fair to compare inside one neighborhood. The total assessed value is never part of the score. Sales within 2 points of each other count as even, and the one closest to January 1 goes first.
3. **Balance.** The five try to include one sale above and one below the property's assessed value, when a real match exists. The rest are the most similar sales, the same on both pages. The office page can also try to include one more desirable and one less desirable home. That is a setting, off since office page 0.32. An appeal packet leaves out the first half of that, because its conclusion says where the value falls among the sales. **Settings, Appeal packets** turns it back on.
4. **Direction.** More or less desirable comes from strengths fitted on 2,984 Skagit home sales. It only sorts a sale. It never changes a price. The page lists what is better and what is not as good, both, for every sale.

**When a list comes up short.** A home on farm, open space, or timber land is compared with homes on their own land as well. If that finds fewer than five, it also takes sales PACS codes Open Space, and labels each one a current use sale. Waterfront, land, farm homes, and triplexes and larger then look back three years before January 1. Each step is kept only if it finds more, the page says when it was used, and none of it happens when someone has set filters.

A home's own sale is in the list when it sold inside the sales window. Every list runs from the most similar to the least, so a sale has the same number on the screen, on the map, and in a report. Appeal packets run from the highest price to the lowest, unless staff move a sale by hand. Properties with 5 or more units, and commercial and other property that is neither a home nor residential land, get no comparables. The page gives the office's phone number instead. For 2 to 4 units, the count comes from the building style or description, then the appraiser's note, then separate main areas. If none gives a count, the page says "2 to 4 units". Every number above can be changed in Settings, for the whole county or for one inspection cycle.

La Conner/Conway and Concrete use wider limits. Anacortes, Sedro Woolley, Concrete, and Mount Vernon use their own direction strengths. Anacortes, Sedro Woolley, and Concrete give living area half its usual weight, and Concrete gives quality more. Burlington follows the county standard.

## How it looks

The look is the Skagit Tool Style, which grows out of the county's levy rate sheet. `src/skagit-tool-style.css` is the shared style, the same file other Skagit tools use, with its settings at the top. `src/look.css` holds what belongs to this page alone. The printed appeal packets and stipulations keep the office's own format and do not follow it.

## What is known about accuracy

- Separate code in `tests/check_picks.py` works out the same picks from the written rules. For version 0.27 it matched on 1,120 properties. `tests/check_sale_types.py` does the same for which sales count, on all 38,804.
- Separate code in `tests/check_packet.py` checks every number and claim on packets for real parcels, with made up names. It also checks that every rating in a packet matches the search page.
- `tests/check_petition.py` makes up an appeal packet like the ones the office gets, saves it as pictures, and checks what the page reads from it.
- In 466 single family homes with the real PACS list, 90% got a full five from the 9 months on each side of January 1.
- Version 0.16, which used three years of sales, was tested on 600 residential properties, 100 from each inspection cycle, and 73% got a full five. Typical single family homes did best (93%). Duplexes to fourplexes (50%), waterfront (43%), and vacant land (17%) did worst. Harder types were sampled heavily on purpose.
- Version 0.24 on the live PACS list: with a home's own sale hidden, the middle price of its comparables landed a median of about 7% from the real price, on 1,403 sold houses. Manufactured homes on leased land missed by about 22%.
- Not tested: whether an appraiser would agree with each pick, and whether each home is on the land table the page shows.

## Data

Everything in the page comes from Skagit County's free public downloads: the assessor files and sales file of December 30, 2026 and the two parcel map files, lot shapes and parcel number points. **Owner, seller, and buyer names and exemptions are never read and are not in the file.** The page does show addresses, sale prices, sale dates, and property details, and the file holds each property's full value, the Total Market Value column. The page calls it the assessed value, which it equals on about nine properties in ten. Farm, open space, and timber land is assessed lower by law, so there the page says full value. A home with a frozen value also has a lower assessed value on its notice. The page does not mark which homes those are, because that would show who has an exemption.

Nothing you type leaves your browser. The page asks other sites for three things: a house photo from the county's website when one is shown, map pictures from the county's map server and Esri for the part of the county on the screen, and the whole list of coded sales from the county's map server. The list has no names. It is kept in the browser for a day.

## Updating the data

1. Download the new assessor files and both map files from the county. [docs/where-county-data-lives.md](docs/where-county-data-lives.md) has every address. The map files are Assessor Tax Parcels (lot shapes) and Assessor Parcel Numbers (a spot for each account, which places condos and manufactured homes that have no lot of their own).
2. Open the office page, go to **Settings**, then **County data, backup, or start over**, choose **Load county data**, and pick the files. That updates your own view.
3. To update it for everyone, pack the same files into the page and build it again. This needs Python 3 and the one time setup at the top of `src/pack_data.py`.

       python3 src/pack_data.py --date 2026-12-11 "Assessor Data.zip" Improvements.zip Land.zip Sales.zip Parcels.zip ParcelNumbers.zip
       python3 src/build.py
       python3 src/build.py public

   Use the day the county made the files. The first command prints what it found. Compare its counts with the last update before you build. A big drop means a file or a column has changed.
4. Run the tests below, look up a few homes you know, and then publish `index.html` and `public.html`. `src/homes.gz` is a working file and does not need to be kept.
5. When the valuation year changes, also change **Values are as of January 1** in Settings, and save it for everyone as described under Changing the code.
6. Each year, when the reval library is updated, set `YEAR` in `src/make_tables.py`, run it with the library file, and read what it prints. When home site prices change, `src/table_matches.json` has to be brought up to date too, because the match goes by price inside each neighborhood. Until then those homes show no table. Then run `tests/check_land.py`. A subset code for each parcel, from PACS, would end that step: add it as a Subset column.

## Changing the code

The page is one file, `index.html`, built from the parts in `src/`. Appeal packets are in `src/packet.js` (what prints), `src/packet-screen.js` (the screen), and `src/petition.js`. The files in `reader/` load only when staff add a petition; their sources and licenses are in `reader/README.md`.

    python3 src/build.py            the office view, index.html
    python3 src/build.py public     the public view, public.html. Build the office view first
    python3 src/social.py           the picture a texted link shows, social.png. Only needed when the seal or its words change

Build both every time. What only the public page does, the wider search and the link for each home, is in `src/wider.js`. Office only code sits between `/*OFFICE*/` and `/*/OFFICE*/`, or in `packet.js`, `packet-screen.js`, and `petition.js`, and is cut out of the public page. The build stops if any is left. The public page is one file that works from any web address. If it moves, change `PUBLIC` near the top of `src/app.js` so the office link follows.

**The maker** is `make/index.html`, built from `src/make/`. Build it after the public page, and any time the public page changes:

    python3 src/make/build_make.py
    CHROME=/path/to/chrome python3 tests/check_make.py

It starts from the finished `public.html` and takes out everything that is only true in Skagit. It stops, and says which line, when a change to the public page no longer fits, or when anything of Skagit's would be left in another county's copy. Until it is built again, it goes on making the version named at the bottom of the maker. Its changes are in [changes/maker.md](changes/maker.md).

To change the starting settings for everyone, save a settings file from the office page and build again. Name it `src/house.json` for the office page or `src/house-public.json` for the public page. One never changes the other.

| File in `src/` | What it does |
|---|---|
| `versions.json` | The version number of each page |
| `settings-public.js`, `settings-office.js` | Every standard setting, one file for each page |
| `engine.js` | The limits, the score, and the top five. Both pages use it |
| `mapcolor.js` | The Color by box: which facts, the clean numbers a range may start at, the colors, and the office page's editor |
| `wider.js` | The wider search and home links of the public page |
| `report.js` | The printed reports: one page, full, work sheet, and handout |
| `io.js` | Reads the county's files and Excel exports. Column names it knows are in `ALIAS` |
| `pack.js`, `pack_data.py` | Pack the homes into the page |
| `landtables.js` | Land tables, view levels, banks, and this year's modifiers. Made by `make_tables.py`, so do not edit it by hand |
| `make_tables.py`, `table_matches.json` | Reads the reval library, and which prices go with each table |
| `landvalue.js` | Finds each home's table and view, and explains how its land value was built |
| `county.js` | The PACS sale types |
| `find.js` | Search |
| `app.js` | The screens, the map, and settings |
| `packet.js`, `packet-screen.js`, `petition.js` | Appeal packets, stipulations, letters, and reading petitions |
| `es.js`, `i18n.js` | Spanish |
| `base.js`, `sample.js` | The map behind the parcels, and made up sample homes |
| `tpl.html`, `skagit-tool-style.css`, `look.css` | The page and its look |

### Releasing one page without the other

The pages share their data, matching rules, and look, so a fix is made once. Each has its own settings, version number, and change log. Before every release, run `python3 tests/check_split.py`. It looks up about 1,200 properties on each page and compares the sales, scores, and direction with the ones saved at that page's last release.

- **Only the page you meant to change is different.** Give it a new number in `src/versions.json`, add to its file in `changes/`, build both, and save its new picks with `python3 tests/check_split.py --save public` or `--save office`.
- **The other page changed too.** The check fails and names homes to look at. Either make the change a setting that is on for one page only, or, if both should change, release both with new numbers.

### Tests

Run these after a change. They need `pip install playwright` and `playwright install chromium`, plus what each file lists at its top.

    python3 tests/check_split.py       checks that a change to one page did not change the other
    python3 tests/check_phone.py       checks the public page on phones: loading, Back, fit, target size, the report, and my location
    python3 tests/check_colors.py      checks the map colors, their ranges, and the office page's editor
    python3 tests/check_picks.py       works out the top five a second way
    python3 tests/check_groups.py      works out the office page's sales summary a second way
    python3 tests/check_picks.py 61 pacs   the same, with a made up PACS list
    python3 tests/check_picks.py 61 sides  the same, with one more and one less desirable turned on
    python3 tests/check_sale_types.py  works out which sales count a second way
    python3 tests/check_added.py       checks the sales added from PACS because the county file no longer holds them
    python3 tests/check_land_note.py   checks that the note about land is true
    python3 tests/check_packet.py      checks the numbers and claims in appeal packets
    python3 tests/check_feedback.py    checks what the appraisers asked for after the demo, with made up petitions
    python3 tests/check_views.py       checks that the public page has nothing from the office in it
    python3 tests/check_wider.py       checks the public page's wider search and home links
    python3 tests/check_report.py      checks what the reports say and that they fit their pages. About 8 minutes
    python3 tests/check_petition.py    checks that a made up petition is read correctly
    python3 tests/check_batch.py       works a made up batch from one neighborhood
    python3 tests/check_screen.py      works a made up appeal on the packet screen, from upload to final print
    python3 tests/check_start.py       starts packets from a parcel alone, then adds a made up petition
    python3 tests/check_owner_view.py  checks the owner's view, shared links, and the market change section
    node tests/check_units.js          checks how unit counts are read from made up notes

`tests/check_search.js` tests search against a list of addresses you give it.

## License

The code and text are under the MIT License. The Skagit County seal and the photograph are not. Replace them in any copy you publish. The Public Sans font and the petition reader have their own licenses, in [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).

Questions: Skagit County Assessor's Office, (360) 416-1780.
