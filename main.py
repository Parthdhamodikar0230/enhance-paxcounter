import time
import threading

from mqtt_rx import devices, lock
from core.presence import PresenceEstimator
from core.learning import LearningEngine
from core.decision import decide
from dashboard.dashboard import start_dashboard
from csv_logger import CSVLogger
from config import ANALYTICS_INTERVAL

shared_state = {}

def main():

    estimator = PresenceEstimator(devices, lock)
    learner = LearningEngine()
    logger = CSVLogger(shared_state)
    logger.start()

    def analytics_loop():

        while True:

            p = estimator.estimate()

            decision = decide(
                p["presence_score"],
                p["history"],
                learner.thresholds()
            )

            learner.update(
                p["presence_score"],
                decision["confidence"]
            )

            shared_state.clear()
            shared_state.update({
                **p,
                **decision,
                "learned_avg": learner.avg,
                "learned_peak": learner.peak
            })

            time.sleep(ANALYTICS_INTERVAL)

    threading.Thread(target=analytics_loop, daemon=True).start()
    start_dashboard(shared_state)


if __name__ == "__main__":
    main()