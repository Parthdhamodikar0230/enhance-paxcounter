class LearningEngine:

    def __init__(self):
        self.samples = []
        self.avg = 0.0
        self.peak = 0.0
        self.ready = False

    def update(self, score, confidence):

        if confidence != "HIGH":
            return

        self.samples.append(score)

        if len(self.samples) > 500:
            self.samples.pop(0)

        self.avg = sum(self.samples) / len(self.samples)
        self.peak = max(self.samples)
        self.ready = True

    def thresholds(self):

        if not self.ready:
            return None

        return {
            "moderate": 1.2 * self.avg,
            "high": 0.9 * self.peak
        }