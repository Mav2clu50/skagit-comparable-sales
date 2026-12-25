# Skagit comparable sales

Finds recent sales like a Skagit County property and shows them on a map, side by side, and in a report. Built for the Skagit County Assessor's Office by Danny Hagen, Skagit County Assessor.

**Open the tool:** https://mav2clu50.github.io/skagit-comparable-sales/

**Status:** version 0.13, in staff testing. It is not a public service yet, and its results are not an official determination. AI helped write the code. The scores and figures come from fixed formulas, not from AI.

## What testers should know

- **Sales are not confirmed by the office yet.** The county download has no sales codes, so rules set aside prices that do not look like market sales.
- **The sales did not set anyone's value.** Values come from a ratio study, neighborhood by neighborhood.
- **Prices are never adjusted.** The page shows how far each sale is from January 1 instead.
- **Settings stay in your browser.** To share yours, save a settings file from the last section of Settings and send it to another tester.
- **Public view** at the top of the page on a computer, or in the menu on a phone, shows what the public would see, including Spanish. A fluent speaker has not checked the Spanish yet.

## How the top five are picked

1. **Limits.** A sale has to be the same kind of property, close in size, age, quality, condition, and lot size, and match on waterfront.
2. **Score.** What is left is scored from 0 to 100 on total living area (above ground plus finished basement), location, quality, age, condition, building style, lot size, sale date, home site, and view. The same neighborhood comes first. Assessed value is never part of the score.
3. **Balance.** The five try to include one sale above and one below the property's assessed value, and one more desirable and one less desirable home.
4. **Direction.** More or less desirable comes from strengths fitted on 2,984 Skagit home sales. It only sorts a sale. It never changes a price.

A home's own sale is shown first when it sold inside the sales window. Properties with 5 or more units get no comparables. Every number above can be changed in Settings, for the whole county or for one inspection cycle.

La Conner/Conway and Concrete use wider limits, and Mount Vernon uses its own direction strengths.

## What is known about accuracy

- Separate code in `tests/check_picks.py` works out the same picks from the written rules. It matched on 600 sampled properties and on 797 more (December 24, 2026).
- In a sample of 600 residential properties, 100 from each inspection cycle, 73% got a full five. Typical single family homes did best (93%). Duplexes to fourplexes (50%), waterfront (43%), and vacant land (17%) did worst. Harder types were sampled heavily on purpose.
- With a home's own sale hidden, the middle price of its comparables landed a median of about 8% from the real price for single family homes. Manufactured homes on leased land missed by about 22%.
- Not tested: whether each sale was truly a market sale, and whether an appraiser would agree with each pick.

## Data

Everything in the page comes from Skagit County's free public downloads: the December 2026 assessor files and the parcel map. **Owner names and exemptions are never read and are not in the file.** The page does show addresses, sale prices, sale dates, and property details, and the file holds each property's full value, the Total Market Value column. The page calls it the assessed value, which it equals on about nine properties in ten. Farm, open space, and timber land is assessed lower by law, so there the page says full value. A home with a frozen value also has a lower assessed value on its notice. The page does not mark which homes those are, because that would show who has an exemption.

Nothing you type leaves your browser. The one outside request is a house photo, which loads from the county's website when it is shown.

## Updating the data

1. Download the new assessor files and parcel map from the county.
2. Open the page, choose **Load county data**, and pick the files. That updates your own view.
3. To update it for everyone, the files are packed into the page again. The steps are in `src/pack.js` and `src/io.js`.

## Changing the code

The page is one file, `index.html`, built from the parts in `src/`:

    python3 src/build.py            the office view, index.html
    python3 src/build.py public     the public view, public.html

To change the starting settings for everyone, save a settings file from the page as `src/house.json` and build again.

## License

The code and text are under the MIT License. The Skagit County seal and the photograph are not. Replace them in any copy you publish. The Public Sans font is under the SIL Open Font License 1.1, copyright 2015 The Public Sans Project Authors (https://github.com/uswds/public-sans).

Questions: Skagit County Assessor's Office, (360) 416-1780.
