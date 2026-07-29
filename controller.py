import time
import threading
from db_config import run_ddl, get_connection
from model import MarkovPredictor, training_data

class AdaptiveController:
    def __init__(self):
        self.model = MarkovPredictor()
        self.model.train(training_data)
        self.active_materializations = []
        
        self.query_metadata = {
            # 1. The View for "Sales by Region"
            'Q_SALES_REG': {
                'mat_cost': 12,
                'gain': 38,
                'sql': """
                    CREATE MATERIALIZED VIEW mv_sales_reg AS 
                    SELECT 
                        r_name, 
                        SUM(l_extendedprice * (1 - l_discount)) as revenue
                    FROM 
                        region 
                        JOIN nation ON r_regionkey = n_regionkey
                        JOIN customer ON n_nationkey = c_nationkey 
                        JOIN orders ON c_custkey = o_custkey 
                        JOIN lineitem ON o_orderkey = l_orderkey 
                    GROUP BY 
                        r_name;
                """
            },
            
            # 2. The View for "Sales by Week"
            'Q_SALES_WEEK': {
                'mat_cost': 15,
                'gain': 45,
                'sql': """
                    CREATE MATERIALIZED VIEW mv_sales_week AS 
                    SELECT 
                        date_trunc('week', o_orderdate) as order_week, 
                        r_name,
                        SUM(l_extendedprice * (1 - l_discount)) as revenue
                    FROM 
                        region 
                        JOIN nation ON r_regionkey = n_regionkey
                        JOIN customer ON n_nationkey = c_nationkey 
                        JOIN orders ON c_custkey = o_custkey 
                        JOIN lineitem ON o_orderkey = l_orderkey 
                    GROUP BY 
                        date_trunc('week', o_orderdate), 
                        r_name;
                """
            }
        }

    def on_query_complete(self, completed_query_id, elapsed_time):

        print(f"\n[System] Analysis: User finished {completed_query_id} in {elapsed_time}s.")
        
        predicted_next, prob = self.model.predict_next(completed_query_id)
        
        if not predicted_next or predicted_next not in self.query_metadata:
            print("[System] No confident prediction or no view definition found.")
            return

        print(f"[System] Prediction: Next query is likely {predicted_next} (Confidence: {prob:.2f})")

        # We predict the user will think for about 5 seconds
        predicted_arrival_time = 5.0 
        
        if self.check_view_exists(predicted_next):
             print(f"[System] View for {predicted_next} already exists. No action.")
             return

        mat_cost = self.query_metadata[predicted_next]['mat_cost']
        
        print(f"[System] Decision: Cost ({mat_cost}s) vs Arrival ({predicted_arrival_time}s)")
        
        if prob > 0.5: 
            print(f"[System] Triggering Proactive Materialization for {predicted_next}...")

            t = threading.Thread(target=self.materialize_view, args=(predicted_next,))
            t.start()
        else:
            print("[System] Probability too low. Skipping.")

    def materialize_view(self, query_id):
        sql = self.query_metadata[query_id]['sql']
        start = time.time()
        success = run_ddl(sql)
        duration = time.time() - start
        if success:
            print(f"\n[Background Worker] Materialization Complete: View for {query_id} created in {duration:.2f}s.")

    def check_view_exists(self, query_id):
        return False
        
    def get_optimized_sql(self, query_id):
        pass