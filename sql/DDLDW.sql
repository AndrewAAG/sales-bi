USE AdventureWorksSales

-- CREATE SCHEMA

IF NOT EXISTS (SELECT 1 FROM sys.schemas WHERE name = 'dw')
BEGIN
    EXEC('CREATE SCHEMA dw');
END;
GO


-- DROP TABLE IF EXISTS
IF OBJECT_ID('dw.Fact_Sales', 'U') IS NOT NULL DROP TABLE dw.Fact_Sales;
IF OBJECT_ID('dw.Dim_Discount', 'U') IS NOT NULL DROP TABLE dw.Dim_Discount;
IF OBJECT_ID('dw.Dim_Branch', 'U') IS NOT NULL DROP TABLE dw.Dim_Branch;
IF OBJECT_ID('dw.Dim_Customer', 'U') IS NOT NULL DROP TABLE dw.Dim_Customer;
IF OBJECT_ID('dw.Dim_Product', 'U') IS NOT NULL DROP TABLE dw.Dim_Product;
IF OBJECT_ID('dw.Dim_Date', 'U') IS NOT NULL DROP TABLE dw.Dim_Date;
IF OBJECT_ID('dw.Dim_Sales_Order', 'U') IS NOT NULL DROP TABLE dw.Dim_Sales_Order;
IF OBJECT_ID('dw.Dim_Channel', 'U') IS NOT NULL DROP TABLE dw.Dim_Channel;
GO



-- DIM DATE
CREATE TABLE dw.Dim_Date (
    DateKey             INT             NOT NULL PRIMARY KEY,
    FullDate            DATE            NULL UNIQUE,
    Month               INT             NULL,
    Quarter             INT             NULL,
    Year                INT             NULL,
    IsWeekend           BIT             NULL
);
GO



CREATE TABLE dw.Dim_Product (
    ProductKey          INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    ProductName         VARCHAR(255)      NOT NULL,
    SubCategory         VARCHAR(100)      NULL,
    Category            VARCHAR(100)      NULL,

    CONSTRAINT UQ_Dim_Product UNIQUE (ProductName, SubCategory, Category)
);
GO



CREATE TABLE dw.Dim_Customer (
    CustomerKey         INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    SourceSystem        INT               NOT NULL,
    SourceCustomerID    INT               NOT NULL,
    FullName            VARCHAR(255)      NULL,

    CONSTRAINT UQ_Dim_Customer_Source UNIQUE (SourceSystem, SourceCustomerID),
);
GO


CREATE TABLE dw.Dim_Branch (
    BranchKey           INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    BranchName          VARCHAR(100)      NOT NULL,
    City                VARCHAR(100)      NULL,
    StateProvince       VARCHAR(10)       NULL,
    Region              VARCHAR(100)      NULL,

    CONSTRAINT UQ_Dim_Branch UNIQUE (
        BranchName,
        City,
        StateProvince,
        Region
    )
);
GO

CREATE TABLE dw.Dim_Sales_Order (
    OrderKey       INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    SourceSystem   INT NOT NULL,
    SourceOrderID  INT NOT NULL,
    SalesChannel   VARCHAR(10) NOT NULL,

    CONSTRAINT UQ_Dim_Sales_Order UNIQUE (
        SourceSystem,
        SourceOrderID
    )
);
GO



CREATE TABLE dw.Dim_Discount (
    DiscountKey         INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    DiscountRate        DECIMAL(5,2)      NULL,
    DiscountBand        VARCHAR(50)       NOT NULL,

    CONSTRAINT UQ_Dim_Discount UNIQUE (DiscountRate, DiscountBand)
);
GO


CREATE TABLE dw.Fact_Sales (
    SalesKey                INT IDENTITY(1,1) NOT NULL PRIMARY KEY,

    DateKey                 INT             NOT NULL,
    ProductKey              INT             NOT NULL,
    CustomerKey             INT             NOT NULL,
    BranchKey               INT             NOT NULL,
    DiscountKey             INT             NOT NULL,
    OrderKey                INT             NOT NULL,

    OrderQty               INT             NOT NULL,
    GrossSalesAmount      DECIMAL(10,2)   NOT NULL,
    DiscountAmount         DECIMAL(10,2)   NOT NULL,
    NetSalesAmount        DECIMAL(10,2)   NOT NULL,
    CostAmount             DECIMAL(10,2)   NULL,
    GrossProfitAmount     DECIMAL(10,2)   NULL,


    CONSTRAINT FK_Fact_Sales_Dim_Date
        FOREIGN KEY (DateKey) REFERENCES dw.Dim_Date(DateKey),

    CONSTRAINT FK_Fact_Sales_Dim_Product
        FOREIGN KEY (ProductKey) REFERENCES dw.Dim_Product(ProductKey),

    CONSTRAINT FK_Fact_Sales_Dim_Customer
        FOREIGN KEY (CustomerKey) REFERENCES dw.Dim_Customer(CustomerKey),

    CONSTRAINT FK_Fact_Sales_Dim_Branch
        FOREIGN KEY (BranchKey) REFERENCES dw.Dim_Branch(BranchKey),

    CONSTRAINT FK_Fact_Sales_Dim_Discount
        FOREIGN KEY (DiscountKey) REFERENCES dw.Dim_Discount(DiscountKey),

    CONSTRAINT FK_Fact_Sales_Dim_Sales_Order
        FOREIGN KEY (OrderKey) REFERENCES dw.Dim_Sales_Order(OrderKey),

    CONSTRAINT CK_Fact_Sales_Order_Qty
        CHECK (OrderQty >= 0),

    CONSTRAINT CK_Fact_Sales_Amount
        CHECK (
            GrossSalesAmount >= 0
            AND DiscountAmount >= 0
            AND NetSalesAmount >= 0
        )
);
GO