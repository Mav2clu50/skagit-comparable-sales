# Changes to the maker

The maker, `make/index.html`, makes another office's own copy of the public page. It has its own version number. The version of the public page that it makes is beside it, at the bottom of the maker.

## 1.0 (December 29, 2026), makes public page 0.30

Requested by Danny Hagen, so that any assessor's office can have this tool as easily as possible.

**What it replaces.** Publishing a copy used to mean editing about 20 places in the code, installing Python, and running scripts. Parcel numbers with letters did not work at all. The maker asks for a name, a phone number, and a file.

**What it takes.**

- Excel, CSV, text, zipped shapefiles, and GeoJSON. Sales can be in the same file or their own.
- Any parcel number, shown the way the office writes it, and found however it is typed.
- Any headings. It matches the common ones and the office checks each one.
- Any codes for property type, quality, condition, style, and sales. The office says what each one means.
- Maps in degrees, feet, or meters.

**What an office fills in for itself.** How it sets values, its appeal deadline, and its links. Skagit's answers to these are not carried over, because they may not be true anywhere else.

**What was learned in testing.**

- A letter grade of A was read as Average. In an office that grades A to F it is the best grade. When B, C, or D is in the same column, the maker now leaves letters for the office to answer.
- Two digit sale codes mean different things in different states, so the maker never guesses at them.
- A total living area can include a finished basement or leave it out. The maker asks, and will not go on without an answer.
- Public page 0.30 opens in a loading state that ends when Skagit's homes arrive in parts. A made page holds its homes in one part, so it never left that state and hid its controls. It leaves it now, and a test checks.
- **Use my location** needs to know where on earth the map is. It shows on a made page only when the office's map came in degrees.
- The street map and the drawn rivers and roads are Skagit's, so a made page shows parcels on white.

**What was checked.** `tests/check_make.py` runs a practice county at three screen widths, the last two the size of phones, then a made up county of 2,400 parcels that is hard on purpose. Every property's number, kind, and size, and every sale's date, price, and code, came through. With Skagit's own homes in a made page, and Skagit's area settings off, both pages picked the same sales on 400 of 400 homes. A made up county of 90,000 parcels took about 17 seconds.

**What is different from Skagit's page.** A made page loads in one piece, so on a weak signal a person waits for all of it before searching. For 90,000 parcels that is about 2.5 MB.

**What was not checked.** No other office has tried it yet. The marks for more or less desirable come from Skagit home sales, and may fit another market less well.
