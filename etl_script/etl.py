from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

from sqlalchemy import create_engine
from sqlalchemy.engine import URL

SERVER = "localhost"
PORT = 1433
DATABASE = "AdventureWorksSales"
USERNAME = "sa"
PASSWORD = "MyPassword*"
DRIVER = "ODBC Driver 18 for SQL Server"

connection_url = URL.create(
    "mssql+pyodbc",
    username=USERNAME,
    password=PASSWORD,
    host=SERVER,
    port=PORT,
    database=DATABASE,
    query={
        "driver": DRIVER,
        "TrustServerCertificate": "yes"
    }
)

engine = create_engine(connection_url, fast_executemany=True)

S1_PATH = Path("Schema1")
S2_PATH = Path("Schema2")

# Skema 1
product_csv = S1_PATH / "Product.csv"
product_category_csv = S1_PATH / "ProductCategory.csv"
product_category_parent_csv = S1_PATH / "ProductCategoryParent.csv"
customer_csv = S1_PATH / "CustomerTrimmed.csv"
sales_order_header_csv = S1_PATH / "SalesOrderHeader.csv"
sales_order_detail_csv = S1_PATH / "SalesOrderDetail.csv"
address_csv = S1_PATH / "Address.csv"

# Skema 2
sales_header_csv = S2_PATH / "SalesHeader.xlsx"
sales_detail_csv = S2_PATH / "SalesDetail.xlsx"

# Definisikan nama kolom untuk skema 1
PRODUCT_COLUMNS = [
    "ProductID", "Name", "ProductNumber", "Color", "StandardCost",
    "ListPrice", "Size", "Weight", "ProductCategoryID", "ProductModelID",
    "SellStartDate", "SellEndDate", "DiscontinuedDate",
    "ThumbNailPhoto", "ThumbnailPhotoFileName", "rowguid", "ModifiedDate"
]

PRODUCT_CATEGORY_COLUMNS = [
    "ProductCategoryID", "ParentProductCategoryID", "Name",
    "rowguid", "ModifiedDate"
]

PRODUCT_CATEGORY_PARENT_COLUMNS = [
    "ProductCategoryID", "ParentProductCategoryID", "Name",
    "rowguid", "ModifiedDate"
]

CUSTOMER_COLUMNS = [
    "CustomerID", "NameStyle", "Title", "FirstName", "MiddleName",
    "LastName", "Suffix", "CompanyName", "SalesPerson", "EmailAddress",
    "Phone", "PasswordHash", "PasswordSalt", "rowguid", "ModifiedDate"
]

SALES_ORDER_HEADER_COLUMNS = [
    "SalesOrderID", "RevisionNumber", "OrderDate", "DueDate", "ShipDate",
    "Status", "OnlineOrderFlag", "SalesOrderNumber", "PurchaseOrderNumber",
    "AccountNumber", "CustomerID", "ShipToAddressID", "BillToAddressID",
    "ShipMethod", "CreditCardApprovalCode", "SubTotal", "TaxAmt",
    "Freight", "TotalDue", "Comment", "rowguid", "ModifiedDate"
]

SALES_ORDER_DETAIL_COLUMNS = [
    "SalesOrderID", "SalesOrderDetailID", "OrderQty", "ProductID",
    "UnitPrice", "UnitPriceDiscount", "LineTotal", "rowguid", "ModifiedDate"
]

ADDRESS_COLUMNS = [
    "AddressID", "AddressLine1", "AddressLine2", "City","StateProvince", "CountryRegion","PostalCode","rowguid","ModifiedDate"
]


# Load data dari CSV
s1_product = pd.read_csv(product_csv, header=None, names=PRODUCT_COLUMNS)
s1_product_category = pd.read_csv(product_category_csv, header=None, names=PRODUCT_CATEGORY_COLUMNS)
s1_product_category_parent = pd.read_csv(product_category_parent_csv, header=None, names=PRODUCT_CATEGORY_PARENT_COLUMNS)
s1_customer = pd.read_csv(customer_csv, header=None, names=CUSTOMER_COLUMNS)
s1_header = pd.read_csv(sales_order_header_csv, header=None, names=SALES_ORDER_HEADER_COLUMNS)
s1_detail = pd.read_csv(sales_order_detail_csv, header=None, names=SALES_ORDER_DETAIL_COLUMNS)
s1_address = pd.read_csv(address_csv, header=None, names=ADDRESS_COLUMNS)

# Gabungkan product category dengan product category parent
s1_product_category = pd.concat(
    [s1_product_category_parent, s1_product_category],
    ignore_index=True
)

# Ubah jadi integer karena setelah penggabungan jadi float
s1_product_category["ParentProductCategoryID"] = pd.to_numeric(
    s1_product_category["ParentProductCategoryID"],
    errors="coerce"
).astype("Int64")

# Load data dari Excel
s2_header = pd.read_excel(sales_header_csv)
s2_detail = pd.read_excel(sales_detail_csv)




# FORMATTING TANGGAL KE BENTUK DD
s1_header["OrderDate"] = pd.to_datetime(
    s1_header["OrderDate"],
    errors="coerce"
).dt.date

s2_header["PurchaseDate"] = pd.to_datetime(
    s2_header["PurchaseDate"],
    format="%d/%m/%Y",
    errors="coerce"
).dt.date


# Membuat Dim_Date

all_dates = pd.concat([
    pd.Series(s1_header["OrderDate"]),
    pd.Series(s2_header["PurchaseDate"])
], ignore_index=True)

all_dates = pd.to_datetime(all_dates, errors="coerce").dropna()

start_date = all_dates.min()
end_date = all_dates.max()

date_range = pd.date_range(
    start=start_date,
    end=end_date,
    freq="D"
)

dim_date = pd.DataFrame({
    "FullDate": date_range
})

dim_date["DateKey"] = dim_date["FullDate"].dt.strftime("%Y%m%d").astype(int)
dim_date["Month"] = dim_date["FullDate"].dt.month
dim_date["Quarter"] = dim_date["FullDate"].dt.quarter
dim_date["Year"] = dim_date["FullDate"].dt.year
dim_date["IsWeekend"] = dim_date["FullDate"].dt.weekday.isin([5, 6]).astype(int)

dim_date["FullDate"] = dim_date["FullDate"].dt.date

dim_date = dim_date[[
    "DateKey",
    "FullDate",
    "Month",
    "Quarter",
    "Year",
    "IsWeekend"
]]

'''
all_dates = pd.concat([
    pd.Series(s1_header["OrderDate"]),
    pd.Series(s2_header["PurchaseDate"])
], ignore_index=True)

all_dates = all_dates.dropna().drop_duplicates()

dim_date = pd.DataFrame({
    "FullDate": pd.to_datetime(all_dates)
})

dim_date["DateKey"] = dim_date["FullDate"].dt.strftime("%Y%m%d").astype(int)
dim_date["Month"] = dim_date["FullDate"].dt.month
dim_date["Quarter"] = dim_date["FullDate"].dt.quarter
dim_date["Year"] = dim_date["FullDate"].dt.year
dim_date["IsWeekend"] = dim_date["FullDate"].dt.weekday.isin([5, 6]).astype(int)

dim_date["FullDate"] = dim_date["FullDate"].dt.date

dim_date = dim_date[[
    "DateKey",
    "FullDate",
    "Month",
    "Quarter",
    "Year",
    "IsWeekend"
]].sort_values("DateKey")
'''

# Buat Dim_Sales_Order

dim_sales_order_s1 = s1_header[[
    "SalesOrderID",
    "OnlineOrderFlag"
]].drop_duplicates().copy()

dim_sales_order_s1["SourceSystem"] = 1
dim_sales_order_s1["SourceOrderID"] = dim_sales_order_s1["SalesOrderID"].astype(int)

dim_sales_order_s1["SalesChannel"] = dim_sales_order_s1["OnlineOrderFlag"].apply(
    lambda x: "Online" if int(x) == 1 else "Offline"
)

dim_sales_order_s1 = dim_sales_order_s1[[
    "SourceSystem",
    "SourceOrderID",
    "SalesChannel"
]]

dim_sales_order_s2 = s2_header[[
    "SalesID"
]].drop_duplicates().copy()

dim_sales_order_s2["SourceSystem"] = 2
dim_sales_order_s2["SourceOrderID"] = dim_sales_order_s2["SalesID"].astype(int)
dim_sales_order_s2["SalesChannel"] = "Offline"

dim_sales_order_s2 = dim_sales_order_s2[[
    "SourceSystem",
    "SourceOrderID",
    "SalesChannel"
]]


# Gabungkan
dim_sales_order = pd.concat(
    [dim_sales_order_s1, dim_sales_order_s2],
    ignore_index=True
)

dim_sales_order = dim_sales_order.drop_duplicates(
    subset=["SourceSystem", "SourceOrderID"]
)

# Buat Dim_Discount
discount_rates = pd.concat([
    s1_detail["UnitPriceDiscount"],
    s2_detail["UnitPriceDiscount"]
], ignore_index=True)

dim_discount = pd.DataFrame({
    "DiscountRate": pd.to_numeric(discount_rates, errors="coerce")
})

# ubah dari decimal rate ke percentage rate
dim_discount["DiscountRate"] = (dim_discount["DiscountRate"] * 100).round(2)

dim_discount = dim_discount.dropna().drop_duplicates()

dim_discount["DiscountBand"] = pd.cut(
    dim_discount["DiscountRate"],
    bins=[-0.01, 0, 10, 20, 100],
    labels=["No Discount", "Low Discount", "Medium Discount", "High Discount"]
).astype(str)

dim_discount = dim_discount[[
    "DiscountRate",
    "DiscountBand"
]].sort_values("DiscountRate")


# Buat Dim_Branch
s1_header["ShipToAddressID"] = pd.to_numeric(
    s1_header["ShipToAddressID"],
    errors="coerce"
).astype("Int64")

s1_address["AddressID"] = pd.to_numeric(
    s1_address["AddressID"],
    errors="coerce"
).astype("Int64")

s1_header = s1_header.merge(
    s1_address[[
        "AddressID",
        "City",
        "StateProvince",
        "CountryRegion"
    ]],
    left_on="ShipToAddressID",
    right_on="AddressID",
    how="left"
)

s1_header["City"] = s1_header["City"].fillna("Unknown").astype(str).str.strip()
s1_header["StateProvince"] = s1_header["StateProvince"].fillna("Unknown").astype(str).str.strip()

# CountryRegion dari address dipakai sebagai Region
s1_header["Region"] = (
    s1_header["CountryRegion"]
    .fillna("Unknown")
    .astype(str)
    .str.strip()
)

dim_branch_s1 = s1_header[[
    "City",
    "StateProvince",
    "Region"
]].drop_duplicates().copy()

dim_branch_s1["BranchName"] = "Main Branch"

dim_branch_s1 = dim_branch_s1[[
    "BranchName",
    "City",
    "StateProvince",
    "Region"
]]

dim_branch_s2 = s2_header[[
    "Branch",
    "Territory"
]].drop_duplicates().copy()

dim_branch_s2 = dim_branch_s2.rename(columns={
    "Branch": "BranchName",
    "Territory": "Region"
})

dim_branch_s2["BranchName"] = dim_branch_s2["BranchName"].fillna("Unknown").astype(str).str.strip()
dim_branch_s2["Region"] = dim_branch_s2["Region"].fillna("Unknown").astype(str).str.strip()

dim_branch_s2["City"] = "Unknown"
dim_branch_s2["StateProvince"] = "Unknown"

dim_branch_s2 = dim_branch_s2[[
    "BranchName",
    "City",
    "StateProvince",
    "Region"
]]

dim_branch = pd.concat(
    [dim_branch_s1, dim_branch_s2],
    ignore_index=True
)

dim_branch = dim_branch.drop_duplicates(
    subset=["BranchName", "City", "StateProvince", "Region"]
).reset_index(drop=True)

'''
dim_branch_s1 = pd.DataFrame({
    "BranchName": ["Main Branch"],
    "Region": ["Unknown"]
})

dim_branch_s2 = (
    s2_header[["Branch", "Territory"]]
    .drop_duplicates()
    .rename(columns={
        "Branch": "BranchName",
        "Territory": "Region"
    })
)

dim_branch_s2["BranchName"] = dim_branch_s2["BranchName"].fillna("Unknown").astype(str).str.strip()
dim_branch_s2["Region"] = dim_branch_s2["Region"].fillna("Unknown").astype(str).str.strip()

dim_branch = pd.concat([dim_branch_s1, dim_branch_s2], ignore_index=True)
dim_branch = dim_branch.drop_duplicates(subset=["BranchName", "Region"])
'''

# Buat Dim_Customer
s1_customer_dim = s1_customer.copy()

s1_customer_dim["SourceSystem"] = 1
s1_customer_dim["SourceCustomerID"] = s1_customer_dim["CustomerID"].astype(int)

name_columns = [col for col in ["FirstName", "MiddleName", "LastName"] if col in s1_customer_dim.columns]

s1_customer_dim["FullName"] = (
    s1_customer_dim[name_columns]
    .fillna("")
    .astype(str)
    .agg(" ".join, axis=1)
    .str.replace(r"\s+", " ", regex=True)
    .str.strip()
)

s1_customer_dim["FullName"] = s1_customer_dim["FullName"].replace("", "Unknown")

s1_customer_dim = s1_customer_dim[[
    "SourceSystem",
    "SourceCustomerID",
    "FullName"
]]

s2_customer_dim = s2_header[["CustomerID"]].drop_duplicates().copy()

s2_customer_dim["SourceSystem"] = 2
s2_customer_dim["SourceCustomerID"] = s2_customer_dim["CustomerID"].astype(int)

s2_customer_dim["FullName"] = "Customer " + s2_customer_dim["CustomerID"].astype(str)

s2_customer_dim = s2_customer_dim[[
    "SourceSystem",
    "SourceCustomerID",
    "FullName"
]]

dim_customer = pd.concat([s1_customer_dim, s2_customer_dim], ignore_index=True)

dim_customer = dim_customer.drop_duplicates(
    subset=["SourceSystem", "SourceCustomerID"]
)


# Buat Dim_Product
def normalize_product_name(series: pd.Series) -> pd.Series:
    return (
        series
        .fillna("Unknown")
        .astype(str)
        .str.strip()
        .str.replace(r",\s*(\w+)$", r" \1", regex=True)
        .str.replace(r"\s+", " ", regex=True)
    )

subcat = s1_product_category.rename(columns={
    "ProductCategoryID": "SubCategoryID",
    "Name": "SubCategory"
})

cat = s1_product_category.rename(columns={
    "ProductCategoryID": "CategoryID",
    "Name": "Category"
})

s1_product_joined = (
    s1_product
    .merge(
        subcat[["SubCategoryID", "ParentProductCategoryID", "SubCategory"]],
        left_on="ProductCategoryID",
        right_on="SubCategoryID",
        how="left"
    )
    .merge(
        cat[["CategoryID", "Category"]],
        left_on="ParentProductCategoryID",
        right_on="CategoryID",
        how="left"
    )
)

# Pastikan StandardCost dan ListPrice numerik
s1_product_joined["StandardCost"] = pd.to_numeric(
    s1_product_joined["StandardCost"],
    errors="coerce"
).fillna(0)

s1_product_joined["ListPrice"] = pd.to_numeric(
    s1_product_joined["ListPrice"],
    errors="coerce"
).fillna(0)

# Tandai barang internal: StandardCost = 0 dan ListPrice = 0
internal_product_mask = (
    (s1_product_joined["StandardCost"] == 0) &
    (s1_product_joined["ListPrice"] == 0)
)

internal_product_ids = set(
    s1_product_joined.loc[internal_product_mask, "ProductID"]
)

# Exclude barang internal dari kandidat Dim_Product
s1_product_joined = s1_product_joined.loc[~internal_product_mask].copy()

# Product yang diakhiri Seat Assembly di kategorikan manual
seat_assembly_mask = (
    s1_product_joined["Name"].astype(str).str.endswith("Seat Assembly", na=False)
    & s1_product_joined["SubCategory"].isna()
)

s1_product_joined.loc[seat_assembly_mask, "SubCategory"] = "Saddles"
s1_product_joined.loc[seat_assembly_mask, "Category"] = "Components"

s1_product_dim = pd.DataFrame({
    "ProductID": s1_product_joined["ProductID"],
    "ProductName": normalize_product_name(s1_product_joined["Name"]),
    "SubCategory": s1_product_joined["SubCategory"].fillna("Unknown"),
    "Category": s1_product_joined["Category"].fillna("Unknown"),
    "StandardCost": pd.to_numeric(s1_product_joined["StandardCost"], errors="coerce")
})

s2_product_dim = (
    s2_detail[["ProductID", "Name", "SubCategory", "Category"]]
    .drop_duplicates()
    .copy()
)

s2_product_dim["ProductName"] = normalize_product_name(s2_product_dim["Name"])
s2_product_dim["SubCategory"] = s2_product_dim["SubCategory"].fillna("Unknown")
s2_product_dim["Category"] = s2_product_dim["Category"].fillna("Unknown")

s2_product_dim = s2_product_dim[[
    "ProductID",
    "ProductName",
    "SubCategory",
    "Category"
]]

dim_product = pd.concat([
    s1_product_dim[["ProductName", "SubCategory", "Category"]],
    s2_product_dim[["ProductName", "SubCategory", "Category"]]
], ignore_index=True)

dim_product = dim_product.drop_duplicates(
    subset=["ProductName", "SubCategory", "Category"],
    keep="first"
)

print("CHECK 1")

# Load Dimension to SQL Server
dim_date.to_sql(
    "Dim_Date",
    con=engine,
    schema="dw",
    if_exists="append",
    index=False
)

dim_product.to_sql(
    "Dim_Product",
    con=engine,
    schema="dw",
    if_exists="append",
    index=False
)

dim_customer.to_sql(
    "Dim_Customer",
    con=engine,
    schema="dw",
    if_exists="append",
    index=False
)

dim_branch.to_sql(
    "Dim_Branch",
    con=engine,
    schema="dw",
    if_exists="append",
    index=False
)

dim_sales_order.to_sql(
    "Dim_Sales_Order",
    con=engine,
    schema="dw",
    if_exists="append",
    index=False
)

dim_discount.to_sql(
    "Dim_Discount",
    con=engine,
    schema="dw",
    if_exists="append",
    index=False
)


print("CHECK 2")
# Baca dimension yang sudah diupload untuk mendapat Surrogate Key
sql_dim_date = pd.read_sql("SELECT * FROM dw.Dim_Date", engine)
sql_dim_product = pd.read_sql("SELECT * FROM dw.Dim_Product", engine)
sql_dim_customer = pd.read_sql("SELECT * FROM dw.Dim_Customer", engine)
sql_dim_branch = pd.read_sql("SELECT * FROM dw.Dim_Branch", engine)
sql_dim_sales_order = pd.read_sql(
    """
    SELECT
        OrderKey,
        SourceSystem,
        SourceOrderID,
        SalesChannel
    FROM dw.Dim_Sales_Order
    """,
    engine
)
sql_dim_discount = pd.read_sql("SELECT * FROM dw.Dim_Discount", engine)

print("CHECK 3")

# PROSES PEMBUATAN FACT TABLE

# Merge header dan sales skema 1
s1_sales = (
    s1_header
    .merge(s1_detail, on="SalesOrderID", how="inner")
    .merge(
        s1_product_dim[["ProductID", "ProductName", "SubCategory", "Category", "StandardCost"]],
        on="ProductID",
        how="left"
    )
)

s1_sales["BranchName"] = "Main Branch"

s1_sales["City"] = s1_sales["City"].fillna("Unknown").astype(str).str.strip()
s1_sales["StateProvince"] = s1_sales["StateProvince"].fillna("Unknown").astype(str).str.strip()
s1_sales["Region"] = s1_sales["Region"].fillna("Unknown").astype(str).str.strip()

s1_sales["SourceSystem"] = 1
s1_sales["SourceOrderID"] = s1_sales["SalesOrderID"].astype(int)

s1_sales["DateKey"] = pd.to_datetime(s1_sales["OrderDate"]).dt.strftime("%Y%m%d").astype(int)

s1_sales["SourceCustomerID"] = s1_sales["CustomerID"].astype(int)

s1_sales["BranchName"] = "Main Branch"



s1_sales["OrderQty"] = pd.to_numeric(s1_sales["OrderQty"], errors="coerce").fillna(0).astype(int)
s1_sales["DiscountRateDecimal"] = pd.to_numeric(
    s1_sales["UnitPriceDiscount"],
    errors="coerce"
).fillna(0)
s1_sales["DiscountRate"] = (s1_sales["DiscountRateDecimal"] * 100).round(2)
s1_sales["UnitCost"] = pd.to_numeric(s1_sales["StandardCost"], errors="coerce").fillna(0)

s1_sales["GrossSalesAmount"] = s1_sales["UnitPrice"] * s1_sales["OrderQty"]
s1_sales["DiscountAmount"] = s1_sales["GrossSalesAmount"] * s1_sales["DiscountRateDecimal"]
s1_sales["NetSalesAmount"] = s1_sales["GrossSalesAmount"] - s1_sales["DiscountAmount"]
s1_sales["CostAmount"] = s1_sales["UnitCost"] * s1_sales["OrderQty"]
s1_sales["GrossProfitAmount"] = s1_sales["NetSalesAmount"] - s1_sales["CostAmount"]

s2_sales = s2_header.merge(
    s2_detail,
    left_on="SalesID",
    right_on="SalesOrderID",
    how="inner"
)

s2_sales["BranchName"] = s2_sales["Branch"].fillna("Unknown").astype(str).str.strip()
s2_sales["City"] = "Unknown"
s2_sales["StateProvince"] = "Unknown"
s2_sales["Region"] = s2_sales["Territory"].fillna("Unknown").astype(str).str.strip()

s2_sales["SourceSystem"] = 2
s2_sales["SourceOrderID"] = s2_sales["SalesID"].astype(int)

s2_sales["DateKey"] = pd.to_datetime(s2_sales["PurchaseDate"]).dt.strftime("%Y%m%d").astype(int)

s2_sales["SourceCustomerID"] = s2_sales["CustomerID"].astype(int)

s2_sales["ProductName"] = normalize_product_name(s2_sales["Name"])
s2_sales["SubCategory"] = s2_sales["SubCategory"].fillna("Unknown")
s2_sales["Category"] = s2_sales["Category"].fillna("Unknown")

s2_sales["BranchName"] = s2_sales["Branch"].fillna("Unknown").astype(str).str.strip()
s2_sales["Region"] = s2_sales["Territory"].fillna("Unknown").astype(str).str.strip()


s2_sales["OrderQty"] = pd.to_numeric(s2_sales["PurchaseQty"], errors="coerce").fillna(0).astype(int)
s2_sales["UnitPrice"] = pd.to_numeric(s2_sales["UnitPrice"], errors="coerce").fillna(0)
s2_sales["DiscountRateDecimal"] = pd.to_numeric(
    s2_sales["UnitPriceDiscount"],
    errors="coerce"
).fillna(0)

s2_sales["DiscountRate"] = (s2_sales["DiscountRateDecimal"] * 100).round(2)



s2_sales["GrossSalesAmount"] = s2_sales["UnitPrice"] * s2_sales["OrderQty"]
s2_sales["DiscountAmount"] = s2_sales["GrossSalesAmount"] * s2_sales["DiscountRateDecimal"]
s2_sales["NetSalesAmount"] = s2_sales["GrossSalesAmount"] - s2_sales["DiscountAmount"]
s2_sales["CostAmount"] = None
s2_sales["GrossProfitAmount"] = None

sales = pd.concat([s1_sales, s2_sales], ignore_index=True, sort=False)

# Lookup ke dimension
sales = sales.merge(
    sql_dim_product[["ProductKey", "ProductName", "SubCategory", "Category"]],
    on=["ProductName", "SubCategory", "Category"],
    how="left"
)

sales = sales.merge(
    sql_dim_customer[["CustomerKey", "SourceSystem", "SourceCustomerID"]],
    on=["SourceSystem", "SourceCustomerID"],
    how="left"
)

sales = sales.merge(
    sql_dim_branch[[
        "BranchKey",
        "BranchName",
        "City",
        "StateProvince",
        "Region"
    ]],
    on=["BranchName", "City", "StateProvince", "Region"],
    how="left"
)

sales = sales.merge(
    sql_dim_sales_order[[
        "OrderKey",
        "SourceSystem",
        "SourceOrderID"
    ]],
    on=["SourceSystem", "SourceOrderID"],
    how="left"
)

sales = sales.merge(
    sql_dim_discount[["DiscountKey", "DiscountRate"]],
    on="DiscountRate",
    how="left"
)

print("CHECK 4")

fact_sales = sales[[
    "DateKey",
    "ProductKey",
    "CustomerKey",
    "BranchKey",
    "DiscountKey",
    "OrderKey",
    "OrderQty",
    "GrossSalesAmount",
    "DiscountAmount",
    "NetSalesAmount",
    "CostAmount",
    "GrossProfitAmount"
]].copy()

amount_cols = [
    "GrossSalesAmount",
    "DiscountAmount",
    "NetSalesAmount",
    "CostAmount",
    "GrossProfitAmount"
]

for col in amount_cols:
    fact_sales[col] = pd.to_numeric(fact_sales[col], errors="coerce").round(2)

key_cols = [
    "DateKey",
    "ProductKey",
    "CustomerKey",
    "BranchKey",
    "DiscountKey",
    "OrderKey"
]


for col in key_cols:
    fact_sales[col] = fact_sales[col].astype(int)

fact_sales.to_sql(
    "Fact_Sales",
    con=engine,
    schema="dw",
    if_exists="append",
    index=False
)



