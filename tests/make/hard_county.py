"""Makes a small county that is hard on purpose, for check_make.py. Everything in it is made up.
An Excel file with a title above its headings, sales in a second file, dashed parcel numbers with letters, a map in degrees with yet another way to write them,
property types in words, letter grades, two digit sale codes, and an owner name column that must never come through."""
import csv, datetime, os, random, struct, zipfile

TYPES = [("R1 - Single Family Residence", .62), ("R2 - Duplex", .06), ("RC - Condominium", .1), ("RV - Vacant Residential Lot", .1), ("MH - Mobile Home", .05), ("C1 - Retail Store", .04), ("X9", .03)]
def xlsx(path, rows):
    esc = lambda v: str(v).replace("&", "&amp;").replace("<", "&lt;")
    col = lambda i: chr(65 + i)
    cell = lambda r, i, v: "" if v is None or v == "" else f'<c r="{col(i)}{r}"><v>{v}</v></c>' if isinstance(v, (int, float)) else f'<c r="{col(i)}{r}" t="inlineStr"><is><t>{esc(v)}</t></is></c>'
    x = "".join(f'<row r="{r}">' + "".join(cell(r, i, v) for i, v in enumerate(row)) + "</row>" for r, row in enumerate(rows, 1))
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("xl/workbook.xml", '<workbook xmlns:r="r"><sheets><sheet name="Export" sheetId="1" r:id="rId1"/></sheets></workbook>')
        z.writestr("xl/_rels/workbook.xml.rels", '<Relationships><Relationship Id="rId1" Target="worksheets/sheet1.xml"/></Relationships>')
        z.writestr("xl/worksheets/sheet1.xml", f"<worksheet><sheetData>{x}</sheetData></worksheet>")
def shape(path, polys, ids):
    shp = b""; 
    for i, p in enumerate(polys, 1):
        xs, ys = [q[0] for q in p], [q[1] for q in p]; b = struct.pack("<i4d2i1i", 5, min(xs), min(ys), max(xs), max(ys), 1, len(p), 0) + b"".join(struct.pack("<2d", *q) for q in p); shp += struct.pack(">2i", i, len(b) // 2) + b
    head = struct.pack(">7i", 9994, 0, 0, 0, 0, 0, (100 + len(shp)) // 2) + struct.pack("<2i8d", 1000, 5, *[0.0] * 8)
    F = [("OBJECTID", 10), ("MAP_PAR", 25), ("OWNER", 20)]; rs = 1 + sum(w for _, w in F); hs = 33 + 32 * len(F)
    dbf = struct.pack("<4BIHH20x", 3, 126, 12, 1, len(ids), hs, rs) + b"".join(n.encode().ljust(11, b"\0") + b"C" + b"\0" * 4 + bytes([w, 0]) + b"\0" * 14 for n, w in F) + b"\r"
    dbf += b"".join(b" " + str(i).ljust(10).encode() + v.ljust(25).encode() + b"SECRET OWNER".ljust(20) for i, v in enumerate(ids, 1))
    prj = 'GEOGCS["GCS_WGS_1984",DATUM["D_WGS_1984",SPHEROID["WGS_1984",6378137,298.257223563]],PRIMEM["Greenwich",0],UNIT["Degree",0.0174532925199433]]'
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z: z.writestr("gis/parcels.shp", head + shp); z.writestr("gis/parcels.dbf", dbf); z.writestr("gis/parcels.prj", prj)
def make(folder, n=2400):
    R = random.Random(5); T = {}; S = []; polys = []; ids = []
    rows = [["Assessment export, December 2026"], ["PIN", "Location Address", "Municipality", "NBHD", "Property Class", "SFLA", "Fin Basement", "Yr Blt", "Grade", "CDU", "Stories", "Land Acres", "Appraised Value", "Owner Name"]]
    for i in range(n):
        pin = f"{i % 40:02d}-{i // 40:03d}-A{i:04d}.00"; u = R.random(); c = 0
        for ty, p in TYPES:
            c += p
            if u < c: break
        live = ty[:2] in ("R1", "R2", "RC", "MH"); sf = R.randint(900, 3400) if live else None; bs = R.choice([0, 0, 0, 400, 800]) if ty[:2] == "R1" else 0; nb = 100 + i // 200
        gr = R.choice(["A", "B", "C", "C+", "D"]) if live else ""; v = round(60000 + ((sf or 0) + bs * .5) * 170 * {"A": 1.6, "B": 1.3, "C+": 1.1, "C": 1, "D": .8, "": 1}[gr] * (1 + (nb - 105) * .02), -2)
        rows.append([pin, f"{100 + 2 * (i % 60)} {['MAIN', 'ELM', 'LAKE VIEW', '3RD'][i // 60 % 4]} {['ST', 'AVE', 'RD'][i // 240 % 3]}", ["OAKDALE", "PINE RIDGE"][i % 2], str(nb), ty, sf, bs or None, R.randint(1920, 2024) if live else None, gr, R.choice(["EX", "GD", "AV", "AV", "FR"]) if live else "", R.choice([1, 1.5, 2]) if live else None, round(R.uniform(.1, 1.5), 2), v, "SECRET OWNER"])
        lon = -81.5 + (i % 60) * .0004 + (i // 1200) * .05; lat = 40.8 + (i // 60) * .0006; polys.append([(lon, lat), (lon, lat + .0005), (lon + .00035, lat + .0005), (lon + .00035, lat), (lon, lat)]); ids.append(pin.replace("-", "").replace(".", ""))
        T[pin] = dict(type=ty, size=(sf or 0) + bs if live else None, sales=[])
        if live and R.random() < .4:
            d = datetime.date(2024, 1, 1) + datetime.timedelta(days=R.randint(0, 1000)); q = R.random(); pr = round(v * R.uniform(.9, 1.1)) if q < .8 else 1; code = "01" if q < .75 else "11"
            S.append([pin.replace("-", ""), d.strftime("%m/%d/%Y"), f"${pr:,}", code]); T[pin]["sales"].append((d, pr, code))
    S.append(["99-999-Z", "01/02/2026", "$300,000", "01"])
    f = {k: os.path.join(folder, k) for k in ("export.xlsx", "sales.csv", "parcels.zip")}; xlsx(f["export.xlsx"], rows); shape(f["parcels.zip"], polys, ids)
    with open(f["sales.csv"], "w", newline="") as h: w = csv.writer(h); w.writerow(["Parcel ID", "Sale Date", "Sale Amount", "Qualification"]); w.writerows(S)
    return list(f.values()), T
