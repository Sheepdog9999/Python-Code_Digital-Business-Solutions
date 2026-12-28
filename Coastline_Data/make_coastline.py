"""Coastline Outfitters: a fictional Australian/NZ outdoor retailer, Jul 2021 - Jun 2025 (4 fiscal years).
Builds the multi-source dataset for the Power BI Masterclass. Deliberately includes real-world mess to clean."""
import numpy as np, pandas as pd, os, json, datetime as dt
rng = np.random.default_rng(2026)
OUT = "out"; os.makedirs(OUT, exist_ok=True)
START, END = pd.Timestamp("2021-07-01"), pd.Timestamp("2025-06-30")

# ---------------- products ----------------
cats = {
 "Camping":      (["Tents", "Sleeping Bags", "Camp Furniture", "Cooking"], 0.17, [1.0,1.0,0.9,0.9,1.0,1.1,1.4,1.5,1.3,1.1,0.8,0.7]),
 "Hiking":       (["Backpacks", "Navigation", "Trekking Poles"], 0.11, [0.9,1.0,1.1,1.2,1.1,1.0,1.0,1.0,1.1,1.1,0.9,0.8]),
 "Cycling":      (["Bikes", "Helmets", "Bike Parts"], 0.16, [0.8,0.9,1.0,1.2,1.3,1.5,1.2,1.0,0.9,0.8,0.7,0.7]),
 "Water Sports": (["Kayaks", "Surf", "Snorkel"], 0.12, [0.4,0.5,0.7,1.0,1.4,1.9,2.0,1.6,1.1,0.7,0.4,0.3]),
 "Fitness":      (["Weights", "Yoga", "Cardio"], 0.10, [1.4,1.1,1.0,0.9,0.9,1.0,1.3,1.2,1.0,1.0,1.0,1.2]),
 "Apparel":      (["Jackets", "Base Layers", "Shirts", "Shorts"], 0.18, [1.5,1.3,1.0,0.8,0.8,1.2,1.0,0.8,0.9,1.1,1.3,1.6]),
 "Footwear":     (["Hiking Boots", "Trail Runners", "Sandals"], 0.11, [1.1,1.0,1.0,1.0,1.0,1.3,1.1,0.9,0.9,0.9,1.0,1.1]),
 "Accessories":  (["Bottles", "Headlamps", "Sunglasses"], 0.05, [0.9,0.9,1.0,1.0,1.1,1.4,1.1,1.0,1.0,0.9,0.9,0.9]),
}  # seasonality index by calendar month Jan..Dec
price_band = {"Tents":(180,900),"Sleeping Bags":(80,420),"Camp Furniture":(40,260),"Cooking":(25,220),"Backpacks":(70,450),
 "Navigation":(30,650),"Trekking Poles":(40,220),"Bikes":(600,3800),"Helmets":(60,320),"Bike Parts":(15,240),"Kayaks":(450,2400),
 "Surf":(80,950),"Snorkel":(25,180),"Weights":(20,380),"Yoga":(20,140),"Cardio":(150,2200),"Jackets":(90,620),"Base Layers":(40,160),
 "Shirts":(30,110),"Shorts":(30,120),"Hiking Boots":(140,420),"Trail Runners":(120,300),"Sandals":(40,140),"Bottles":(15,70),
 "Headlamps":(25,160),"Sunglasses":(40,280)}
brands = ["Ridgeway", "Tidal", "Summit Co", "Bushline", "Northpeak", "Saltwater", "Ironbark", "Coastline Own"]
adj = {"Tents":["Dome","Tunnel","Ultralight","Family","Swag"],"Sleeping Bags":["Mummy","Rectangular","Down","Synthetic"],
 "Camp Furniture":["Chair","Table","Stretcher","Stool"],"Cooking":["Stove","Pot Set","Esky","Kettle"],"Backpacks":["Daypack 25L","Hiking 45L","Expedition 70L","Hydration Pack"],
 "Navigation":["GPS Watch","Compass","Handheld GPS"],"Trekking Poles":["Carbon Poles","Alloy Poles"],"Bikes":["Mountain Bike","Road Bike","Gravel Bike","E-Bike","Kids Bike"],
 "Helmets":["MTB Helmet","Road Helmet","Kids Helmet"],"Bike Parts":["Tyre","Pump","Lights Set","Lock","Saddle"],"Kayaks":["Sit-On Kayak","Touring Kayak","Inflatable Kayak"],
 "Surf":["Shortboard","Longboard","Wetsuit","Leash"],"Snorkel":["Mask Set","Fins","Snorkel Kit"],"Weights":["Dumbbell Set","Kettlebell","Barbell"],
 "Yoga":["Yoga Mat","Block Set","Strap"],"Cardio":["Rower","Spin Bike","Treadmill"],"Jackets":["Rain Jacket","Puffer Jacket","Softshell"],
 "Base Layers":["Merino Top","Thermal Pants"],"Shirts":["Tech Tee","Hiking Shirt"],"Shorts":["Trail Shorts","Board Shorts"],
 "Hiking Boots":["Mid Boot","Waterproof Boot"],"Trail Runners":["Trail Shoe"],"Sandals":["Sport Sandal","Thong"],"Bottles":["Insulated Bottle","Flask"],
 "Headlamps":["Headlamp 300","Headlamp 900"],"Sunglasses":["Polarised Sunnies","Sport Sunnies"]}
rows = []; pid = 1000
for cat, (subs, share, seas) in cats.items():
    for sub in subs:
        for name in adj[sub]:
            for b in rng.choice(brands, size=rng.integers(1, 4), replace=False):
                lo, hi = price_band[sub]; price = float(np.round(rng.uniform(lo, hi) / 5) * 5 - 0.05)
                margin = rng.uniform(0.32, 0.58)
                launch = pd.Timestamp("2021-07-01")
                if rng.random() < 0.12: launch = pd.Timestamp("2022-01-01") + pd.Timedelta(days=int(rng.integers(0, 1000)))
                rows.append(dict(ProductID=pid, ProductName=f"{b} {name}", Category=cat, Subcategory=sub, Brand=b,
                                 UnitPrice=round(price, 2), UnitCost=round(price * (1 - margin), 2), LaunchDate=launch.date(),
                                 Colour=rng.choice(["Black","Blue","Green","Red","Grey","Orange","Navy","Sand"]),
                                 Discontinued=bool(rng.random() < 0.06)))
                pid += 1
prod = pd.DataFrame(rows)
# E-Bike category booms; launched in 2023
prod.loc[prod.ProductName.str.contains("E-Bike"), "LaunchDate"] = dt.date(2023, 3, 1)
print("products", len(prod))

# ---------------- stores ----------------
st = [
 (1,"Sydney CBD","NSW","Australia","AUD","Metro","Olivia Chen","2015-03-01",820,-33.8688,151.2093),
 (2,"Parramatta","NSW","Australia","AUD","Metro","James Walker","2017-08-01",640,-33.8150,151.0011),
 (3,"Newcastle","NSW","Australia","AUD","Regional","Priya Nair","2018-05-01",520,-32.9283,151.7817),
 (4,"Melbourne Central","VIC","Australia","AUD","Metro","Liam O'Connor","2014-11-01",900,-37.8136,144.9631),
 (5,"Geelong","VIC","Australia","AUD","Regional","Sarah Kim","2019-02-01",480,-38.1499,144.3617),
 (6,"Ballarat","VIC","Australia","AUD","Regional","Tom Hughes","2020-09-01",400,-37.5622,143.8503),
 (7,"Brisbane City","QLD","Australia","AUD","Metro","Emma Davis","2016-04-01",760,-27.4698,153.0251),
 (8,"Gold Coast","QLD","Australia","AUD","Metro","Noah Brown","2018-10-01",700,-28.0167,153.4000),
 (9,"Cairns","QLD","Australia","AUD","Regional","Chloe Wilson","2021-03-01",420,-16.9186,145.7781),
 (10,"Perth","WA","Australia","AUD","Metro","Jack Taylor","2016-07-01",740,-31.9505,115.8605),
 (11,"Fremantle","WA","Australia","AUD","Regional","Mia Anderson","2023-09-01",450,-32.0569,115.7439),
 (12,"Adelaide","SA","Australia","AUD","Metro","Daniel Ross","2017-02-01",680,-34.9285,138.6007),
 (13,"Hobart","TAS","Australia","AUD","Regional","Grace Lee","2019-11-01",430,-42.8821,147.3272),
 (14,"Canberra","ACT","Australia","AUD","Metro","Ethan Martin","2018-03-01",560,-35.2809,149.1300),
 (15,"Darwin","NT","Australia","AUD","Regional","Ava Thompson","2022-06-01",380,-12.4634,130.8456),
 (16,"Auckland","Auckland","New Zealand","NZD","Metro","Lucas Fischer","2020-02-01",700,-36.8485,174.7633),
 (17,"Wellington","Wellington","New Zealand","NZD","Metro","Sophie Laurent","2021-01-01",520,-41.2865,174.7762),
 (18,"Christchurch","Canterbury","New Zealand","NZD","Regional","Oliver Hughes","2024-04-01",500,-43.5321,172.6362),
 (99,"Online","Online","Australia","AUD","Online","Digital Team","2015-01-01",0,None,None)]
stores = pd.DataFrame(st, columns=["StoreID","StoreName","State","Country","Currency","StoreType","Manager","OpenDate","FloorAreaSqm","Latitude","Longitude"])
stores["ManagerEmail"] = stores.Manager.str.lower().str.replace("'", "").str.replace(" ", ".") + "@coastline-demo.com"
store_w = {1:1.6,2:1.1,3:0.8,4:1.7,5:0.7,6:0.6,7:1.3,8:1.2,9:0.6,10:1.2,11:0.6,12:1.0,13:0.6,14:0.8,15:0.45,16:1.2,17:0.8,18:0.7,99:2.6}

# ---------------- customers ----------------
NC = 42000
first = ["Olivia","Liam","Charlotte","Noah","Amelia","Jack","Isla","Oliver","Mia","William","Ava","Henry","Grace","Lucas","Chloe","Leo","Zoe","Ethan","Ruby","James","Aisha","Wei","Priya","Mohammed","Hana","Raj","Mei","Arjun","Fatima","Kai"]
last = ["Smith","Jones","Williams","Brown","Wilson","Taylor","Nguyen","Johnson","Martin","White","Anderson","Thompson","Lee","Walker","Harris","Ryan","Robinson","Kelly","King","Chen","Patel","Singh","Wong","Murphy","Campbell","Mitchell","Clarke","Kaur","Tran","Ali"]
home_store = rng.choice(list(store_w), size=NC, p=np.array(list(store_w.values())) / sum(store_w.values()))
fn = rng.choice(first, NC); ln = rng.choice(last, NC)
cust = pd.DataFrame(dict(CustomerID=np.arange(500001, 500001 + NC), FirstName=fn, LastName=ln))
cust["Email"] = [f"{a.lower()}.{b.lower()}{rng.integers(1, 999)}@example.com" for a, b in zip(fn, ln)]
smap = stores.set_index("StoreID")
cust["State"] = [smap.State[s] if s != 99 else rng.choice(["NSW","VIC","QLD","WA","SA","TAS","ACT"]) for s in home_store]
cust["Country"] = [smap.Country[s] for s in home_store]
cust["BirthDate"] = (pd.Timestamp("1950-01-01") + pd.to_timedelta(rng.integers(0, 365 * 55, NC), unit="D")).date
cust["JoinDate"] = (pd.Timestamp("2016-01-01") + pd.to_timedelta(rng.integers(0, 365 * 9 + 180, NC), unit="D")).date
cust["LoyaltyTier"] = rng.choice(["Bronze","Silver","Gold","Platinum"], NC, p=[0.55, 0.27, 0.13, 0.05])
cust["MarketingOptIn"] = rng.choice(["Y","N","Yes","No",""], NC, p=[0.35, 0.25, 0.15, 0.15, 0.10])   # mess: mixed codes, blanks
print("customers", len(cust))

# ---------------- sales ----------------
days = pd.date_range(START, END, freq="D")
prod_w = prod.Category.map({c: v[1] for c, v in cats.items()}).values / prod.groupby("Category").ProductID.transform("count").values
prod_w *= np.where(prod.UnitPrice > 1500, 0.25, np.where(prod.UnitPrice > 500, 0.6, 1.0))
seas = {c: v[2] for c, v in cats.items()}
dow = [0.85, 0.8, 0.85, 0.95, 1.1, 1.5, 1.25]  # Mon..Sun
lines = []; oid = 7000000
P_PRICE = prod.UnitPrice.values; P_ID = prod.ProductID.values
HOME = {s_: cust.CustomerID.values[home_store == s_] for s_ in store_w}
SEAS_ARR = {m_: prod.Category.map(lambda c: seas[c][m_ - 1]).values for m_ in range(1, 13)}
LAUNCH = pd.to_datetime(prod.LaunchDate).values
covid = {pd.Timestamp("2021-07-01"): 0.75, pd.Timestamp("2021-10-15"): 1.0}
for d in days:
    years = (d - START).days / 365.25
    growth = 1.0 + 0.11 * years + (0.04 if d >= pd.Timestamp("2023-07-01") else 0)
    lockdown = 0.55 if pd.Timestamp("2021-07-10") <= d <= pd.Timestamp("2021-10-20") else 1.0
    promo = 1.8 if (d.month == 11 and 24 <= d.day <= 29) else (1.5 if (d.month == 12 and 26 <= d.day <= 31) else 1.0)  # Black Friday, Boxing Day
    base = 330 * growth * dow[d.dayofweek] * promo
    for sid, w in store_w.items():
        if pd.Timestamp(smap.OpenDate[sid]) > d: continue
        f = lockdown if sid not in (99,) else 1.6 if lockdown < 1 else 1.0
        if sid == 99: f *= 1.0 + 0.08 * years
        n = rng.poisson(base * w * f / 19)
        if n == 0: continue
        oid_block = np.arange(oid, oid + n); oid += n
        # products: weight by category seasonality of this month, excluding not-yet-launched
        pw = prod_w * SEAS_ARR[d.month] * (LAUNCH <= d.to_datetime64())
        if sid in (16, 17, 18): pw = pw * np.where(prod.Category.values == "Water Sports", 0.7, 1.0)
        pw = pw / pw.sum()
        nl = rng.choice([1, 1, 1, 2, 2, 3], size=n); m = int(nl.sum())
        order_of = np.repeat(oid_block, nl)
        lnum = np.concatenate([np.arange(1, k + 1) for k in nl])
        items = rng.choice(len(prod), size=m, p=pw)
        up = P_PRICE[items]
        q = np.where(up > 300, 1, rng.choice([1, 1, 1, 2, 2, 3, 4], size=m))
        if promo > 1: disc = rng.choice([0.1, 0.15, 0.2, 0.25], size=m)
        else: disc = np.where(rng.random(m) < 0.12, rng.choice([0.05, 0.1, 0.15], size=m), 0.0)
        home = HOME[sid]
        oc = np.where(rng.random(n) < 0.7, rng.choice(home, size=n) if len(home) else -1, -1)
        if sid == 99: oc = np.where(oc < 0, rng.integers(500001, 500001 + NC, n), oc)
        cid = np.repeat(oc, nl)
        ch = "Online" if sid == 99 else None
        chan = np.full(m, "Online") if sid == 99 else np.repeat(np.where(rng.random(n) < 0.08, "Click & Collect", "In Store"), nl)
        lines.append(pd.DataFrame(dict(OrderID=order_of, LineNumber=lnum, OrderDate=d, StoreID=sid, CustomerID=cid,
                                       ProductID=P_ID[items], Quantity=q, UnitPrice=up, DiscountPct=disc, Channel=chan)))
sales = pd.concat(lines, ignore_index=True)
sales["CustomerID"] = sales.CustomerID.where(sales.CustomerID > 0)
# price increase July 2023 (+6%)
sales.loc[sales.OrderDate >= "2023-07-01", "UnitPrice"] = (sales.loc[sales.OrderDate >= "2023-07-01", "UnitPrice"] * 1.06).round(2)
sales["ShipDate"] = sales.OrderDate + pd.to_timedelta(np.where(sales.Channel == "Online", rng.integers(1, 7, len(sales)), 0), unit="D")
sales["SalesLineID"] = np.arange(1, len(sales) + 1)
sales = sales[["SalesLineID","OrderID","LineNumber","OrderDate","ShipDate","StoreID","CustomerID","ProductID","Channel","Quantity","UnitPrice","DiscountPct"]]
print("sales lines", len(sales), "orders", sales.OrderID.nunique())
sales["CustomerID"] = sales.CustomerID.astype("Int64")
sales.to_csv(f"{OUT}/sales.csv", index=False)
json.dump({"lines": len(sales)}, open(f"{OUT}/meta.json", "w"))
prod.to_pickle(f"{OUT}/prod.pkl"); stores.to_pickle(f"{OUT}/stores.pkl"); cust.to_pickle(f"{OUT}/cust.pkl")
