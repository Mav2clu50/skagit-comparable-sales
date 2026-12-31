# Where Skagit County's data lives

A starting point for anyone, person or assistant, who has to find county files again. Checked December 30, 2026. The county rebuilt its website in 2026, so many older links are dead. When you find one that moved, fix it here in the same change.

## The files this tool is built from

**Assessment data:** https://classic.skagitcountywa.gov/Reporting/DataDownloads/default.aspx

The page asks you to agree to its terms first. A list of individuals may not be used for commercial purposes, RCW 42.56.070(9). A person has to press the button, not an assistant. The files are made every night. They are plain text with a bar between columns, windows-1252, and column names in the first row.

| File | Size | What it holds | Used here |
|---|---|---|---|
| AssessorData.zip | 11.7 MB | One row for each parcel: address, use, neighborhood, values, living area, and the latest transfer only | Yes |
| Improvements.zip | 11.8 MB | One row for each piece of a building: code, quality, condition, square feet, year | Yes |
| Land.zip | 2.1 MB | Land lines | Yes |
| Sales.zip | 12.0 MB | Every transfer, about 355,000, with the office's own sale type. **Holds seller and buyer names. Never copy those out** | Yes, for sale types and for sales a later transfer replaced |
| CodeDescriptions.zip | 37 KB | What the codes mean. Dated 2011, so newer codes are missing | For the names of other structures |
| SkagitAssessmentData.zip | 54.7 MB | All of the above | No |
| readme.docx | | Column notes from 2015 | No |

**Map files:** https://www.skagitcountywa.gov/living-in-skagit/maps/digital-data-warehouse/assessor-tax-parcels-cad-and-gis/

* Tax parcels, about 30 MB: https://www.skagitcounty.net/GIS/FtpFiles/Documents/AccessGiS/Parcels/parcels-shp.zip
* Parcel numbers, about 3 MB: https://www.skagitcounty.net/GIS/FtpFiles/Documents/AccessGiS/Parcels/PNumbers-shp.zip
* Every other map layer: https://www.skagitcountywa.gov/living-in-skagit/maps/digital-data-warehouse/

**The PACS sales list the page reads live:** https://geo.skagitcountywa.gov/server/rest/services/PortalServiceLayers/PACS_Sales_Data/MapServer/0

It holds five types only: Valid Sale, Estate, Open Space, New Building, and Lease. Timber and everything else is only in Sales.zip.

## Looking up one property

* Property search: https://classic.skagitcountywa.gov/search/Property/?id=P12345 with the real parcel number. The Improvements tab lists each piece of each building.
* Excise tax: https://www.skagitcountywa.gov/government/treasurer-s-office/real-estate-excise-tax/

## Pages people ask for

| Page | Address |
|---|---|
| Assessor | https://www.skagitcountywa.gov/government/assessor-s-office/ |
| Sales files used in statistical analysis | https://www.skagitcountywa.gov/government/assessor-s-office/sales-files-used-in-statistical-analysis/ |
| Levy rates | https://www.skagitcountywa.gov/government/assessor-s-office/levy-rates/ |
| Current use | https://www.skagitcountywa.gov/government/assessor-s-office/information/current-use/ |
| Senior exemption | https://www.skagitcountywa.gov/government/assessor-s-office/senior-exemption/ |
| Vertical equity report, 2026 | https://www.skagitcountywa.gov/media/2guo4x2n/verticalequityreport-sc-res-2026.pdf |
| Board of Equalization | https://www.skagitcountywa.gov/government/boards-and-committees/board-of-equalization/ |
| Treasurer | https://www.skagitcountywa.gov/government/treasurer-s-office/ |
| Maps | https://www.skagitcountywa.gov/living-in-skagit/maps/ |

## The office's own guides

Danny Hagen keeps these on his computer, in Documents, Assessor, Skagit Reval Library. They are not in this repository.

| Guide | What it settles |
|---|---|
| Source Files, Manual, Improvement codes | What each building code means. Better than the county's 2011 list |
| Source Files, Manual, Appraisal Guide, Improvements Barn Book | Farm and outbuilding codes and quality grades |
| Source Files, Manual, Appraisal Guide, Residential Single Family | House, garage, basement, and porch codes and quality grades |
| Source Files, Manual, PRIMARY USE CODES | Use codes, 2019 |
| Source Files, Manual, state codes | Building styles |
| Source Files, Manual, View Classification guidelines | View grades, by degrees |
| skagit-reval-library.json | Land tables, modifiers, neighborhoods, and dated coding rules from appraiser meetings |

## Rules and forms

* Sale codes: WAC 458-53-080. Evidence deadline, 21 business days before the hearing: WAC 458-14-066.
* Taxpayer petition: Department of Revenue form REV 64 0075.

## Addresses that no longer work

* `skagitcounty.net/Departments/GIS/Digital/parcels.htm`
* `www.skagitcounty.net/Reporting/DataDownloads/default.aspx`

## Putting new files into the page

Follow README, "New county data." In short: `python3 src/pack_data.py --date YYYY-MM-DD` with the files, then build, then run the checks and explain every pick that changed.
