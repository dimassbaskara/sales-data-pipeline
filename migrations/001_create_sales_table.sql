CREATE TABLE IF NOT EXISTS sales (
    id              SERIAL PRIMARY KEY,
    sales_period    DATE            NOT NULL,
    period          CHAR(6)         NOT NULL,
    outlet_code     VARCHAR(20)     NOT NULL,
    outlet_name     VARCHAR(255)    NOT NULL,
    product_code    INTEGER,
    product_name    VARCHAR(255)    NOT NULL,
    qty             INTEGER,
    product_price   INTEGER         NOT NULL,
    actual_sales    INTEGER         NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_sales_period     ON sales (period);

CREATE INDEX IF NOT EXISTS idx_sales_outlet     ON sales (outlet_code);

CREATE INDEX IF NOT EXISTS idx_sales_product    ON sales (product_code);

CREATE INDEX IF NOT EXISTS idx_sales_period_outlet ON sales (period, outlet_code);
