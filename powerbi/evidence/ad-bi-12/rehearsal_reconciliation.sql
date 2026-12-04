-- Gán replay_run_id bằng mã lượt diễn tập. Đọc các phút của một lượt không chồng lượt khác.
WITH parsed AS (
    SELECT
        date_trunc('minute', _enqueued_ts) AS minute,
        COUNT(*) AS parsed_rows,
        COUNT(DISTINCT event_id) AS distinct_orders
    FROM instacart.ops.streaming_latency
    WHERE replay_run_id = :replay_run_id
    GROUP BY 1
), push_input AS (
    SELECT e.minute, COUNT(*) AS orders
    FROM instacart.ops.stream_pbi_events AS e
    INNER JOIN parsed AS p ON e.minute = p.minute
    GROUP BY 1
)
SELECT
    p.minute,
    p.parsed_rows,
    p.distinct_orders,
    b.orders AS power_bi_input_orders,
    g.orders AS finalized_gold_orders
FROM parsed AS p
LEFT JOIN push_input AS b ON b.minute = p.minute
LEFT JOIN instacart.gold.stream_kpi_1m AS g ON g.minute = p.minute
ORDER BY p.minute;
