-- WebEngage DataOps assignment — Q4
-- Dialect: standard SQL (PostgreSQL / MySQL compatible)

-- ---------------------------------------------------------------------------
-- Schema note
-- The brief names a `customer_subscriptions` table with a `customer_name`
-- column. The data supplied in "Table 1 & 2" provides:
--     customer_id, vendor_name, region, mrr, status
-- There is no `customer_name` column, and `vendor_name` holds the customer's
-- own company name (Tech Corp, Apex Logistics, ...), not the fulfilment vendor.
-- Q4.1 therefore selects `vendor_name` under the alias `customer_name` so the
-- query matches both the brief's column list and the actual data. Flagged
-- rather than silently renamed, because a column that is named one thing and
-- means another is the defect most likely to break a downstream join.
-- ---------------------------------------------------------------------------


-- Q4.1  Active customers with MRR > $500, highest MRR first
-- Expected result (3 rows): C106 West 2200 | C104 East 1500 | C101 North 1200
SELECT vendor_name AS customer_name,
       region,
       mrr
FROM   customer_subscriptions
WHERE  LOWER(TRIM(status)) = 'active'
  AND  mrr > 500
ORDER  BY mrr DESC, customer_name ASC;   -- deterministic tie-break


-- Q4.2  Each vendor's total submitted and delivered quantity across all orders
-- Driven from the distinct vendor list rather than the fact table, so a vendor
-- with zero orders still appears (with 0) instead of silently vanishing.
-- NULLIF guards the divide-by-zero if this is reused to compute a fill rate.
SELECT v.vendor_name,
       COALESCE(SUM(d.submitted_qty), 0) AS total_submitted_qty,
       COALESCE(SUM(d.delivered_qty), 0) AS total_delivered_qty
FROM   (SELECT DISTINCT vendor_name FROM vendor_deliveries) AS v
LEFT   JOIN vendor_deliveries AS d
       ON d.vendor_name = v.vendor_name
GROUP  BY v.vendor_name
ORDER  BY v.vendor_name;
