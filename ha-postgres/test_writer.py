import time
import psycopg2

CONN_STR = "host=127.0.0.1 port=5000 dbname=postgres user=postgres password=secret connect_timeout=2"

def setup():
    while True:
        try:
            conn = psycopg2.connect(CONN_STR)
            cur = conn.cursor()
            cur.execute("DROP TABLE IF EXISTS ha_test;")
            cur.execute("CREATE TABLE ha_test (seq_id INT PRIMARY KEY);")
            conn.commit()
            cur.close()
            conn.close()
            print("Connected! Table 'ha_test' is ready.\n")
            break
        except Exception:
            print("Waiting for cluster to elect a leader...")
            time.sleep(2)

def run():
    setup()
    seq = 1
    acknowledged_writes = 0
    downtime_start = None
    rto_runs = []

    print("Writing continuously... Kill the leader container in another terminal!")
    print("Press Ctrl+C when you have completed 10 failover runs.\n")

    try:
        while True:
            try:
                conn = psycopg2.connect(CONN_STR)
                cur = conn.cursor()
                cur.execute("INSERT INTO ha_test (seq_id) VALUES (%s);", (seq,))
                conn.commit()
                cur.close()
                conn.close()

                if downtime_start is not None:
                    rto = time.time() - downtime_start
                    rto_runs.append(rto)
                    print(f"\n>>> [RECOVERED] Run #{len(rto_runs)} RTO = {rto:.2f} seconds <<<\n")
                    downtime_start = None

                acknowledged_writes += 1
                seq += 1
                if acknowledged_writes % 10 == 0:
                    print(f"Total acknowledged writes: {acknowledged_writes}")
                time.sleep(0.1)

            except Exception:
                if downtime_start is None:
                    downtime_start = time.time()
                    print("[DOWN] Primary lost! Waiting for failover...")
                time.sleep(0.1)

    except KeyboardInterrupt:
        print("\n--- FINAL TEST RESULTS ---")
        print(f"Total Acknowledged Writes by Client: {acknowledged_writes}")
        try:
            conn = psycopg2.connect(CONN_STR)
            cur = conn.cursor()
            cur.execute("SELECT COUNT(*) FROM ha_test;")
            db_count = cur.fetchone()[0]
            cur.close()
            conn.close()
            lost = acknowledged_writes - db_count
            print(f"Total Rows Saved in Database:        {db_count}")
            print(f"RPO (Acknowledged Writes Lost):      {lost}")
        except Exception as e:
            print(f"Could not verify DB count: {e}")

        if rto_runs:
            avg_rto = sum(rto_runs) / len(rto_runs)
            print(f"Completed Failover Runs:             {len(rto_runs)}")
            print(f"RTO per run (seconds):               {[round(x, 2) for x in rto_runs]}")
            print(f"Average RTO:                         {avg_rto:.2f} seconds")

if __name__ == "__main__":
    run()
