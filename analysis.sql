-- 1. Scope totals, retaining the evidence status.
SELECT scope, status, ROUND(SUM(emissions_t), 3) AS tonnes_co2e
FROM inventory
WHERE status <> 'Quarantined'
GROUP BY scope, status
ORDER BY scope, status;

-- 2. Largest purchased-goods suppliers among calculable records.
SELECT supplier, ROUND(SUM(emissions_t), 3) AS tonnes_co2e
FROM inventory
WHERE scope = 'Scope 3' AND status <> 'Quarantined'
GROUP BY supplier
ORDER BY tonnes_co2e DESC;

-- 3. Review workload by site and status.
SELECT site, status, COUNT(*) AS records
FROM inventory
GROUP BY site, status
ORDER BY site, status;
