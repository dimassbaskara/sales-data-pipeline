SELECT
    period                          AS "Period (YYYYMM)",
    outlet_code                     AS "Outlet Code",
    outlet_name                     AS "Outlet Name",
    SUM(actual_sales)               AS "Sales"
FROM
    sales
GROUP BY
    period,
    outlet_code,
    outlet_name
ORDER BY
    period ASC,
    outlet_code ASC;
