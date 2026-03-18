import csv
import time
import threading
from datetime import datetime

class CSVLogger:

    def __init__(self, store):
        self.store = store
        self.filename = f"log_{datetime.now().strftime('%H%M%S')}.csv"

    def start(self):

        def run():
            with open(self.filename, "w", newline="") as f:
                writer = csv.writer(f)

                writer.writerow([
                    "timestamp",
                    "presence_score",
                    "state",
                    "trend",
                    "confidence",
                    "action"
                ])

                while True:
                    data = self.store.copy()

                    if data:
                        writer.writerow([
                            datetime.now().isoformat(),
                            data.get("presence_score"),
                            data.get("state"),
                            data.get("trend"),
                            data.get("confidence"),
                            data.get("action")
                        ])
                        f.flush()

                    time.sleep(2)

        threading.Thread(target=run, daemon=True).start()