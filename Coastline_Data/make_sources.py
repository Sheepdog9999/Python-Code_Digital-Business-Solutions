"""Turns the generated tables into the course's source files, with realistic mess to clean in Power Query."""
import numpy as np, pandas as pd, os, shutil
from openpyxl import Workbook
from openpyxl.styles import Font
rng = np.random.default_rng(7)
O = "out"; D = "Coastline_Data"
shutil.rmtree(D, ignore_errors=True); os.makedirs(f"{D}/Returns"); os.makedirs(f"{D}/SQL")
prod = pd.read_pickle(f"{O}/prod.pkl"); stores = pd.read_pickle(f"{O}/stores.pkl"); cust = pd.read_pickle(f"{O}/cust.pkl")
sales = pd.read_csv(f"{O}/sales.csv", parse_dates=["OrderDate", "ShipDate"])

# NZ stores sell in NZD
nz = sales.StoreID.isin([16, 17, 18])
sales.loc[nz, "UnitPrice"] = (sales.loc[nz, "UnitPrice"] * 1.09).round(2)

# ---- 1. Sales -> SQL Server (CSV for BULK INSERT + script) ----
sales["CustomerID"] = sales.CustomerID.astype("Int64")
sales.to_csv(f"{D}/SQL/Sales.csv", index=False, date_format="%Y-%m-%d", na_rep="")
sql = r"""-- Coastline Outfitters sales database for the Power BI Masterclass (Mathew K Analytics)
-- Run in SSMS, or:  sqlcmd -S localhost -E -C -i setup_coastline.sql   (run from this folder)
IF DB_ID('CoastlineSales') IS NULL CREATE DATABASE CoastlineSales;
GO
USE CoastlineSales;
GO
IF OBJECT_ID('dbo.Sales') IS NOT NULL DROP TABLE dbo.Sales;
CREATE TABLE dbo.Sales (
  SalesLineID INT PRIMARY KEY, OrderID INT NOT NULL, LineNumber TINYINT NOT NULL,
  OrderDate DATE NOT NULL, ShipDate DATE NOT NULL, StoreID INT NOT NULL, CustomerID INT NULL,
  ProductID INT NOT NULL, Channel VARCHAR(20) NOT NULL, Quantity INT NOT NULL,
  UnitPrice DECIMAL(10,2) NOT NULL, DiscountPct DECIMAL(4,2) NOT NULL);
BULK INSERT dbo.Sales FROM '$(DATADIR)\Sales.csv'
  WITH (FORMAT = 'CSV', FIRSTROW = 2, FIELDTERMINATOR = ',', ROWTERMINATOR = '0x0a', TABLOCK);
GO
SELECT COUNT(*) AS SalesLines, MIN(OrderDate) AS FirstDate, MAX(OrderDate) AS LastDate FROM dbo.Sales;
"""
open(f"{D}/SQL/setup_coastline.sql", "w").write(sql)

# ---- 2. Products.xlsx (messy) ----
p = prod.copy()
p["ProductName"] = [n + (" " if rng.random() < 0.15 else "") for n in p.ProductName]
p["Category"] = [c.upper() if rng.random() < 0.06 else (c.lower() if rng.random() < 0.06 else c) for c in p.Category]
p["UnitPriceText"] = [f"${v:,.2f}" for v in p.UnitPrice]
p = pd.concat([p, p.sample(3, random_state=1)]).reset_index(drop=True)          # duplicates
wb = Workbook(); ws = wb.active; ws.title = "Products"
ws["A1"] = "Coastline Outfitters - Product Master"; ws["A1"].font = Font(bold=True, size=14)
ws["A2"] = "Exported from ERP on 01/07/2025. Prices in AUD inc. GST."
cols = ["ProductID", "ProductName", "Category", "Subcategory", "Brand", "Colour", "UnitPriceText", "UnitCost", "LaunchDate", "Discontinued"]
ws.append([]); ws.append(["Product ID", "Product Name", "Category", "Subcategory", "Brand", "Colour", "Unit Price", "Unit Cost", "Launch Date", "Discontinued"])
for r in p[cols].itertuples(index=False):
    ws.append([r.ProductID, r.ProductName, r.Category, r.Subcategory, r.Brand, r.Colour, r.UnitPriceText, r.UnitCost, r.LaunchDate, "Yes" if r.Discontinued else "No"])
ws.append([]); ws.append(["Total products", len(prod)])
wb.save(f"{D}/Products.xlsx")

# ---- 3. Stores.csv (dates in Australian dd/mm/yyyy) ----
s2 = stores.copy(); s2["OpenDate"] = pd.to_datetime(s2.OpenDate).dt.strftime("%d/%m/%Y")
s2.to_csv(f"{D}/Stores.csv", index=False)

# ---- 4. Customers.csv (messy names, duplicates, mixed opt-in codes) ----
c = cust.copy()
c["FirstName"] = [n.upper() if rng.random() < 0.05 else (n.lower() if rng.random() < 0.05 else n) for n in c.FirstName]
c["LastName"] = [n + "  " if rng.random() < 0.04 else n for n in c.LastName]
c = pd.concat([c, c.sample(60, random_state=3)]).sample(frac=1, random_state=4).reset_index(drop=True)
c.to_csv(f"{D}/Customers.csv", index=False)

# ---- 5. Budget.xlsx: wide, one sheet per fiscal year, months as columns ----
sales["Rev"] = sales.Quantity * sales.UnitPrice * (1 - sales.DiscountPct)
sales.loc[nz, "Rev"] /= 1.09
x = sales.merge(prod[["ProductID", "Category"]])
x["FY"] = x.OrderDate.dt.year + (x.OrderDate.dt.month >= 7); x["M"] = x.OrderDate.dt.month
act = x.groupby(["FY", "StoreID", "Category", "M"]).Rev.sum()
months = [7, 8, 9, 10, 11, 12, 1, 2, 3, 4, 5, 6]; mnames = ["Jul", "Aug", "Sep", "Oct", "Nov", "Dec", "Jan", "Feb", "Mar", "Apr", "May", "Jun"]
wb = Workbook(); wb.remove(wb.active)
sname = stores.set_index("StoreID").StoreName
for fy in (2024, 2025, 2026):
    ws = wb.create_sheet(f"FY{fy}")
    ws.append(["Store", "Category"] + [f"{m}-{(fy - 1) % 100 if i < 6 else fy % 100:02d}" for i, m in enumerate(mnames)])
    for sid in stores.StoreID:
        for cat in sorted(prod.Category.unique()):
            vals = []
            for m in months:
                base = act.get((fy - 1, sid, cat, m), np.nan)
                if np.isnan(base):   # new store or FY2026: grow from previous year where available
                    base = act.get((fy - 2, sid, cat, m), np.nan)
                    base = base * 1.12 if not np.isnan(base) else None
                if base is None and fy == 2026: base = act.get((2025, sid, cat, m), None)
                vals.append(None if base is None or np.isnan(base) else int(round(base * rng.uniform(1.06, 1.16) / 100) * 100))
            if all(v is None for v in vals): continue
            ws.append([sname[sid], cat] + vals)
wb.save(f"{D}/Budget.xlsx")

# ---- 6. Returns: one CSV per month, FY2024 and FY2025 ----
rr = {"Camping": .035, "Hiking": .03, "Cycling": .045, "Water Sports": .04, "Fitness": .03, "Apparel": .07, "Footwear": .085, "Accessories": .02}
recent = x[x.OrderDate >= "2023-07-01"]
pick = recent[rng.random(len(recent)) < recent.Category.map(rr).values]
reasons = ["Wrong size", "Faulty", "Changed mind", "Damaged in transit", "Not as described"]
ret = pd.DataFrame(dict(ReturnDate=(pick.OrderDate + pd.to_timedelta(rng.integers(2, 30, len(pick)), unit="D")).clip(upper=pd.Timestamp("2025-06-30")),
                        SalesLineID=pick.SalesLineID.values, ReturnQty=np.minimum(pick.Quantity.values, rng.integers(1, 3, len(pick))),
                        Reason=rng.choice(reasons, len(pick), p=[.32, .2, .28, .08, .12])))
for (y, m), g in ret.groupby([ret.ReturnDate.dt.year, ret.ReturnDate.dt.month]):
    g.assign(ReturnDate=g.ReturnDate.dt.strftime("%Y-%m-%d")).to_csv(f"{D}/Returns/Returns_{y}_{m:02d}.csv", index=False)

# ---- 7. Exchange rates (NZD to AUD, monthly) ----
mm = pd.date_range("2021-07-01", "2025-06-01", freq="MS")
fx = pd.DataFrame(dict(MonthStart=mm.strftime("%Y-%m-%d"), FromCurrency="NZD", ToCurrency="AUD",
                       Rate=np.round(0.925 + 0.02 * np.sin(np.arange(len(mm)) / 5) + rng.normal(0, 0.006, len(mm)), 4)))
fx.to_csv(f"{D}/ExchangeRates.csv", index=False)

# ---- 8. Promotions (web page table) ----
promos = []
for y in (2021, 2022, 2023, 2024):
    promos += [(f"Winter Warm-Up {y}", f"{y}-07-01", f"{y}-07-21", 0.15, "All"), (f"Black Friday {y}", f"{y}-11-24", f"{y}-11-29", 0.25, "All"),
               (f"Boxing Day {y}", f"{y}-12-26", f"{y}-12-31", 0.20, "All")]
    if y >= 2022: promos.append((f"Summer Online Sale {y + 1}", f"{y + 1}-02-01", f"{y + 1}-02-14", 0.10, "Online"))
pr = pd.DataFrame(promos, columns=["Promotion", "Start Date", "End Date", "Discount", "Channel"]).sort_values("Start Date")
html = ("<!DOCTYPE html><html><head><meta charset='utf-8'><title>Coastline Outfitters promotions</title></head><body>"
        "<h1>Coastline Outfitters: promotion calendar</h1><p>Fictional data for the Power BI Masterclass on Mathew K Analytics.</p>"
        + pr.assign(Discount=pr.Discount.map(lambda v: f"{v:.0%}")).to_html(index=False) + "</body></html>")
open(f"{D}/promotions.html", "w").write(html)

open(f"{D}/README.txt", "w").write("""Coastline Outfitters - Power BI Masterclass dataset (Mathew K Analytics)
All data is fictional and generated for teaching. Jul 2021 - Jun 2025 (fiscal years end 30 June).

SQL\\Sales.csv + setup_coastline.sql   1M+ sales lines, loaded into SQL Server database CoastlineSales (dbo.Sales).
                                      No SQL Server? Connect to SQL\\Sales.csv with Text/CSV instead.
Products.xlsx       product master (needs cleaning: title rows, text prices, mixed case, duplicates)
Stores.csv          19 stores incl. Online and 3 NZ stores (NZ sales are in NZD), dates are dd/mm/yyyy
Customers.csv       42,000 customers (needs cleaning: casing, spaces, duplicates, mixed opt-in codes)
Budget.xlsx         monthly revenue budget by store and category, one sheet per fiscal year, months across columns
Returns\\            one CSV of returns per month, Jul 2023 - Jun 2025
ExchangeRates.csv   monthly NZD to AUD rates
promotions.html     promotion calendar (also online as a web page, for the Web connector)
""")
print("done", len(sales), len(ret), "returns files", len(os.listdir(f"{D}/Returns")))
