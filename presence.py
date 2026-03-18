import time
from config import RSSI_MIN, MIN_PROBES, PROBE_WINDOW

class PresenceEstimator:

    def __init__(self, devices, lock):
        self.devices = devices
        self.lock = lock
        self.history = []

    def estimate(self):

        now = time.time()
        score = 0.0
        active_devices = 0

        with self.lock:

            expired = []

            for mac, events in self.devices.items():

                # Filter by probe window
                events[:] = [(t, r) for t, r in events if now - t <= PROBE_WINDOW]

                if not events:
                    expired.append(mac)
                    continue

                # Minimum probe requirement
                if len(events) >= MIN_PROBES:

                    avg_rssi = sum(r for _, r in events) / len(events)

                    # RSSI threshold
                    if avg_rssi >= RSSI_MIN:

                        # -------- YOUR PAPER FORMULA --------
                        weight = min(max((avg_rssi + 100) / 40, 0.5), 1.0)

                        score += weight
                        active_devices += 1

            # TTL removal
            for mac in expired:
                del self.devices[mac]

        # Maintain history
        self.history.append(score)

        if len(self.history) > 120:
            self.history.pop(0)

        return {
            "presence_score": round(score, 2),
            "active_devices": active_devices,
            "history": list(self.history)
        }