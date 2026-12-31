# Using this tool in another county

This tool was built for the Skagit County Assessor's Office. It is free, the code is open, and any assessor's office may copy it, change it, and publish its own version. This page says what works right away, what has to change, and what to watch for.

**Most offices should start with the [maker](https://mav2clu50.github.io/skagit-comparable-sales/make/).** Type your office's name, choose a file, and download a finished public page with your name, seal, and homes in it. It takes any parcel number, any property codes, Excel or CSV, and a map in any common projection. There is no code to edit, and none of the rest of this page is needed. The [guide](https://mav2clu50.github.io/WSACA/skagit/comparable-sales/) explains it in plain words.

The rest of this page is for an office that also wants the **office page**, with settings, appeal packets, stipulations, and letters. That takes changes to the code.

| Way in | What you need | What you get |
|---|---|---|
| [The maker](https://mav2clu50.github.io/skagit-comparable-sales/make/) | One spreadsheet from your property system | Your own public page, ready to post |
| [1. Look around](#1-look-around) | A web browser | The Skagit version, with real Skagit homes |
| [2. Try the office page with your own homes](#2-try-it-with-your-own-homes) | One spreadsheet in the layout below | Your homes in the office page, on your own computer only |
| [3. Publish your own office page](#3-publish-your-own-version) | Someone comfortable editing files, or an AI assistant your county has approved | The office page with your county's name, data, areas, and letters |

## 1. Look around

Open https://mav2clu50.github.io/skagit-comparable-sales/ and search for an address, such as 6235 East Lux Sit Lane, or pick a home on the map. Press **Help** for how each part works, and **Settings** to see every rule and number behind the picks.

## 2. Try it with your own homes

The page can read your county's data in place of Skagit's. The files are read inside your browser. They are not uploaded, and they are forgotten when you close the page.

1. **Get a copy that works offline.** In this repository open `index.html` and press the download button. Double click the file to open it. You can turn off your internet connection first if you want to be sure nothing leaves your computer.
2. **Turn off house photos.** Open Settings, then **Map and display**, and clear **House photos from the county website**. Photos come from Skagit's website by parcel number. Left on, the page asks Skagit's website for a photo of each of your parcel numbers, and could show a Skagit house beside your home.
3. **Add your file.** Press **Load county data** and choose it. The page says how many properties and sales it found and names any column it could not find.
4. **Pick a home** and look at the five sales it chose.

`examples/made-up-county.csv` has 600 made up homes in the right layout. Load it to see how this works, or copy its headings.

The Skagit name, seal, phone number, and property links still show at this stage. That is fine for a trial.

### What the file needs

One row for each property, saved as CSV, or as text with a line `|`, tab, comma, or semicolon between columns. Capitals, spaces, and punctuation in the headings do not matter. The page also knows many other headings, listed under `ALIAS` in `src/io.js`.

| Column | Needed? | Notes |
|---|---|---|
| Parcel Number | Yes | |
| Situs Address | Yes, in practice | Or separate Situs Street Number and Situs Street Name |
| Sale Date, Sale Price | Yes, in practice | Dates like 6/18/2025 or 2025-06-18. The latest sale in the same row is enough |
| Total Living Area | Yes, in practice | The size used everywhere: above ground plus finished basement. See the note below the table |
| Above Ground Living Area, Finished Basement | Helps | Send both along with the total, or neither |
| Neighborhood | Yes, in practice | The first thing it matches on. A name with Waterfront in it marks waterfront homes |
| Land Use | Yes, in practice | Washington land use codes, such as 111 for a single family home. Homes are only compared with the same kind |
| Year Built, Effective Year Built | Helps | |
| Quality, Condition | Helps | Words such as Fair, Average, Average Plus, Good, or numbers 1 to 6 |
| Building Style | Helps | Codes such as 1, 1.5, 2, 1BF (one story, finished basement), DW (double wide), or words such as One Story |
| Acres or Lot Sq Ft | Helps | |
| Total Market Value | Helps | Used for one sale above and one below, and to set aside prices far from it |
| Bedrooms, Bathrooms, Garage Area, View, Waterfront, City, Region, Subset | Helps | Region is a larger area that groups neighborhoods |
| Sale Deed Type | Helps | Warranty deeds count. Quitclaims and gifts do not. A blank counts |
| SL_Ratio_Type_CD | Best | Your office's own sale code. 0, Valid, Good, or Yes counts as a market sale, and it replaces the deed rule |
| Excise Number | Helps | Proves that several parcels were one sale |

**Sizes.** Send all three size columns, or only Total Living Area. With a total and a finished basement but no above ground column, the page reads the total as above ground and adds the basement a second time. With above ground and a finished basement but no total, it leaves the basement out. Look at one home with a finished basement after you load the file.

Anything missing is left out of the score, and the page says so for the main ones. Owner name and exemption columns are never read, but it is good practice to leave them out of the file.

**Skagit's own files** come from a PACS system, as three text files: Assessor Data, Improvements, and Land. If your county uses PACS and has exports with the same headings, load all three. Improvements adds quality, condition, style, and unit counts. Land adds lot size and waterfront. Views come only from a land table or a view adjustment, never from a note.

**The map** needs the `.shp` and `.dbf` files of your parcel map, or one zip with both. If your county also has a point file with a spot for each account, add it too. It places condos and manufactured homes that have a parcel number but no lot shape. Without map files everything else works, and distance is left out. The map must be in feet, such as State Plane. As the code stands, a map only matches parcel numbers of 4 to 7 digits. See [Parcel numbers](#parcel-numbers).

## 3. Publish your own version

**Everything in a published page is public.** The homes are packed inside the file, and anyone can take them out. What gets packed is the parcel number, address, property facts, neighborhood, lot shape, full value, and each sale's date, price, deed type, and whether it counts. Ask your county whether all of that may be posted before you publish.

### Steps

1. **Copy the repository.** On GitHub press **Fork**, into an account your office owns. The library's guide, [Make Your Own Version](https://mav2clu50.github.io/WSACA/skagit/build-your-own/), walks through accounts and turning on the website.
2. **Make the changes** in the next section. They are all in `src/`. Never edit `index.html` by hand, because it is built from those files.
3. **Pack your data and build the page.** Your computer needs Python 3.

       pip install playwright
       playwright install chromium
       python3 src/pack_data.py --date 2026-12-11 "Assessor Data.zip" Improvements.zip Land.zip Parcels.zip
       python3 src/build.py

   Use your own file names, and the day your files were made. One CSV is enough. The first script prints how many homes have an address, a size, a quality, and so on. Read that before you go on.
4. **Check it.** See [Before you publish](#before-you-publish).
5. **Publish** `index.html` and the `reader` folder for the office. For the public, run `python3 src/build.py public` and publish `public.html` by itself. It has none of the office tools in it. It looks further than the office page when few close matches have sold. The steps are in `further` in `src/wider.js`, and the two links to county pages are in `LINKS_` in the same file. Change both for your county. The `reader` folder is only needed for reading taxpayer petitions.

### What to change

| What | Where |
|---|---|
| County name | Search for `Skagit` in `src/tpl.html`, `src/app.js`, `src/packet.js`, `src/build.py`, and `src/es.js`. A sentence changed in one file and shown in Spanish has to change in `es.js` too |
| Seal | `src/seal.png`, a square PNG, 150 by 150 |
| Colors | The settings at the top of `src/skagit-tool-style.css` |
| Phone number | Search for `416-1780` in `src/app.js` and `src/es.js` |
| House photos | `photoURL` in `src/app.js`. If your county has none online, make `hasPic` there and `canPic` in `src/report.js` always return `false` |
| Links to the county's property page | Search for `search/Property` in `src/app.js` |
| Where to download the county's files | `openData` in `src/app.js` |
| Areas and inspection cycles | `CYCLES` and `CYR` in `src/engine.js`, `cycles` in `src/settings-office.js` and `src/settings-public.js`, and `regOf` in `src/io.js`. An area that is not listed simply uses the countywide rules, so you can empty these at first. The list of six in Settings is in `openSet` in `src/app.js` |
| Rivers, roads, and town names behind the map | `src/base.js`, placed by hand for Skagit. Your parcels draw without it |
| Property types | `useOf` in `src/io.js` reads Washington's land use codes |
| Sale types from your property system | `src/county.js` asks Skagit's map server for its coded sales. If your county publishes the same thing, change `PACSQ` and `PTY`. If not, leave it. When a file does not line up with Skagit's list, the page ignores the list and uses the deed rules |
| Land tables | `src/landtables.js` is Skagit's. A Subset column in your file, and your own names in `LTAB`, are all you need. Empty `LMOD`, `LTM`, `LTS`, and `LTV`. Home sites are then compared by the value in your land file, and the steps behind a land value are not shown |
| Street map | It shows only for Skagit's part of Washington State Plane North. Change `SP` in `src/base.js` for your zone, and `inSkagit` and the first line of `TB` in `src/app.js` |
| When to respond or stipulate | These start empty. Type your office's own in Settings, on each computer that needs them, or share a settings file inside the office. Do not put them in the code, which is public |
| Deeds that count as market sales | `goodDeed` in `src/io.js`, or Settings, **Which sales count** |
| Valuation date, scores, limits, and strengths | Change them in Settings on the page, save the settings file, and before you build put it in `src/house.json` for the office page and `src/house-public.json` for the public page |
| Appeal packets and letters | `PKOFF` (names, addresses, phone numbers), `PKSTD` (the wording), and `PKCY` (the area revalued each year) in `src/packet.js`. Staff can also change the wording on the page, under Letter wording and office |
| Reading petitions | `src/petition.js` knows the state's form REV 64 0075 and Skagit's online petition. Your county's own form may need work |
| Made up sample homes | `src/sample.js`, set in Skagit towns |

### Parcel numbers

Skagit's parcel numbers are a P and up to six digits. Other numbers need a little work:

- **More than 7 digits, or dashes.** Change three lines in `src/io.js`, and run `python3 src/build.py` before you pack as well as after.
  - In `parseDbf`, change `/^P?\d{4,7}(\.0*)?$/i` to `/^P?[\d-]{4,20}(\.0*)?$/i`
  - In `readTable`, change `/^P?\d{3,7}$/i` to `/^P?[\d-]{3,20}$/i`
  - In `normId`, change `String(v||"").trim()` to `String(v||"").replace(/-/g,"").trim()`, the first one only
- **Numbers with letters, or longer than 15 digits.** These cannot be packed yet. `packHomes` and `unpackHomes` in `src/pack.js` would have to keep them as text.
- **A P shows in front of every number,** and zeros at the front are dropped, so 000123456 shows as P123456. Searching works either way.

This was tried on made up counties with 6 digit, 12 digit, and dashed numbers. If it gives you trouble, tell us. Making the tool take any parcel number would help every county after you.

### What is Skagit's judgment, not a standard

The scores and limits are working choices, not an IAAO or Department of Revenue rule. Look at these before you rely on them:

- **More or less desirable** uses strengths fitted on 2,984 Skagit home sales. Another market will differ. They only sort a sale. They never change a price.
- **The limits,** such as 25 percent on size and 30 years on age, fit an area with this many sales. A county with fewer sales may need wider ones.
- **What makes a sale count** follows the deed type and how far the price is from the full value, because Skagit's public file has no sales codes. Your office's own codes are better.

Settings has a **Test** button. It hides each home's own sale and shows how close the sales it picks come to the real price, under the standard rules and under yours.

### Before you publish

- Pick 20 homes you know, of different kinds and areas. Would your appraisers use those sales?
- Compare sizes, qualities, sale dates, and prices for several homes with your own records.
- Check that no owner name appears anywhere, and that nothing in the page is confidential in your county.
- Search the page for Skagit, 416, and Hagen. Click every link and phone number.
- Have your attorney or appeals staff read the letters. They cite Washington law, and the wording is Skagit's.
- Print a report and a packet.
- The tests in `tests/` are written for Skagit's rules and data. Change them along with yours.

### Keep

- The `LICENSE` file, and a line that says your version started from Skagit's.
- The note that results are not an official determination, and that AI helped write the code.
- `THIRD-PARTY-NOTICES.md`, for the fonts and the petition reader.

Do not use the Skagit County seal.

## Having an AI assistant do it

Use one your county has approved, and that can open a whole folder of files. Do not give it real taxpayer records or a sales file with confidential columns. It can do every change above with the made up example, and you run the data steps yourself. This is a good start:

> This is a copy of Skagit County's comparable sales tool. Read README.md and ADOPTING.md, then src/. Make it ours: we are ____ County, our phone number is ____, our seal is attached, and our parcel numbers look like ____. Our areas are ____. Do not change how scores or limits work. Test with examples/made-up-county.csv, tell me what you changed and what you could not, and list anything that still says Skagit.

## Questions

Open an [issue on GitHub](https://github.com/Mav2clu50/skagit-comparable-sales/issues), or contact the Skagit County Assessor's Office at (360) 416-1780. If your office tries this, we would like to hear what worked and what did not.
