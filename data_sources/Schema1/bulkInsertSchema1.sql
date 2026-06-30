use AdventureWorksSales

delete from SalesLT.SalesOrderDetail
delete from SalesLT.SalesOrderHeader
delete from SalesLT.ProductCategory
delete from SalesLT.Product
delete from SalesLT.CustomerAddress
delete from SalesLT.Customer
delete from SalesLT.Address

-- Add corresponding path to each csv file

bulk insert SalesLT.Customer
FROM '/tmp/CustomerTrimmed.csv'
WITH (FIRSTROW = 1,
    FIELDTERMINATOR = ',',
    ROWTERMINATOR='0x0A' );
--8210 rows

bulk insert SalesLT.Address
FROM '/tmp/Address.csv'
WITH (FIRSTROW = 1,
    FIELDTERMINATOR = ',',
    ROWTERMINATOR='0x0A',
	FIELDQUOTE = '"');
--8668 rows

bulk insert SalesLT.CustomerAddress
FROM '/tmp/CustomerAddressTrimmed.csv'
WITH (FIRSTROW = 1,
    FIELDTERMINATOR = ',',
    ROWTERMINATOR='0x0A',
	FIELDQUOTE = '"');
--8882 rows

bulk insert SalesLT.ProductCategory
FROM '/tmp/ProductCategoryParent.csv'
WITH (FIRSTROW = 1,
    FIELDTERMINATOR = ',',
    ROWTERMINATOR='0x0A',
	FIELDQUOTE = '"');
--4 rows

bulk insert SalesLT.ProductCategory
FROM '/tmp/ProductCategory.csv'
WITH (FIRSTROW = 1,
    FIELDTERMINATOR = ',',
    ROWTERMINATOR='0x0A',
	FIELDQUOTE = '"');
-- 37 rows

bulk insert SalesLT.Product
FROM '/tmp/Product.csv'
WITH (FIRSTROW = 1,
    FIELDTERMINATOR = ',',
    ROWTERMINATOR='0x0A',
	FIELDQUOTE = '"');
--504 rows

bulk insert SalesLT.SalesOrderHeader
FROM '/tmp/SalesOrderHeader.csv'
WITH (FIRSTROW = 1,
    FIELDTERMINATOR = ',',
    ROWTERMINATOR='0x0A',
	FIELDQUOTE = '"');
--12041 rows

bulk insert SalesLT.SalesOrderDetail
FROM '/tmp/SalesOrderDetail.csv'
WITH (FIRSTROW = 1,
    FIELDTERMINATOR = ',',
    ROWTERMINATOR='0x0A',
	FIELDQUOTE = '"');
--60153 rows