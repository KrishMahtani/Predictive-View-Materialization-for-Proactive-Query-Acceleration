import time
from db_config import get_connection, run_ddl
from controller import AdaptiveController

brain = AdaptiveController()

def run_query_simulation(name, query_id, sql_text, is_baseline=False):
    print(f"\n--- User executing: {name} ({query_id}) ---")
    start = time.time()
    
    conn = get_connection()
    cur = conn.cursor()
    
    final_sql = sql_text
    
    if not is_baseline:
        view_name = f"mv_{query_id.lower().replace('q_', '')}"
        cur.execute(f"SELECT to_regclass('{view_name}');")
        if cur.fetchone()[0]:
            print(f"!!! HIT !!! Using Materialized View: {view_name}")
            final_sql = f"SELECT * FROM {view_name}"
        else:
            print("... Miss. Running raw query on base tables.")

    cur.execute(final_sql)
    result = cur.fetchall()
    conn.close()
    
    duration = time.time() - start
    print(f"--> Result: {len(result)} rows fetched in {duration:.4f} seconds.")
    
    if not is_baseline:
        brain.on_query_complete(query_id, duration)
    
    return duration

# --- SQL DEFINITIONS (TPC-H SF-1) ---

# Q1: Sales by Category (Uses complex joins)
SQL_Q_SALES_CAT = """
SELECT p_container, SUM(l_extendedprice * (1 - l_discount)) as revenue
FROM part, lineitem
WHERE p_partkey = l_partkey
GROUP BY p_container
ORDER BY revenue DESC;
"""

# Q2: Sales by Region
SQL_Q_SALES_REG = """
SELECT r_name, SUM(l_extendedprice * (1 - l_discount)) as revenue
FROM region, nation, customer, orders, lineitem
WHERE r_regionkey = n_regionkey
AND n_nationkey = c_nationkey
AND c_custkey = o_custkey
AND o_orderkey = l_orderkey
GROUP BY r_name;
"""

def main():
    print("Resetting environment...")
    run_ddl("DROP MATERIALIZED VIEW IF EXISTS mv_sales_reg;")
    
    print("\n\n====== RUN 1: BASELINE (System OFF) ======")
    run_query_simulation("Sales By Category", "Q_SALES_CAT", SQL_Q_SALES_CAT, is_baseline=True)
    time.sleep(2)
    run_query_simulation("Sales By Region", "Q_SALES_REG", SQL_Q_SALES_REG, is_baseline=True)

    print("\n\n====== RUN 2: PREDICTIVE SYSTEM (System ON) ======")
    run_ddl("DROP MATERIALIZED VIEW IF EXISTS mv_sales_week;")
    run_ddl("DROP MATERIALIZED VIEW IF EXISTS mv_sales_reg;")
    
    run_query_simulation("Sales By Category", "Q_SALES_CAT", SQL_Q_SALES_CAT, is_baseline=False)
    
    print("\n[User Action] Alex is analyzing the results... (Thinking for 15s)")
    time.sleep(15) 
    
    run_query_simulation("Sales By Region", "Q_SALES_REG", SQL_Q_SALES_REG, is_baseline=False)

if __name__ == "__main__":
    main()