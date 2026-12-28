-- Coastline Outfitters sales database for the Power BI Masterclass (Mathew K Analytics)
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
