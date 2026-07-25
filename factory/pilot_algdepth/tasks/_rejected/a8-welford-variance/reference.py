class RunningStats:
    def __init__(self):
        self._count = 0
        self._mean = 0.0
        self._m2 = 0.0

    def update(self, x: float) -> None:
        value = float(x)
        self._count += 1

        delta = value - self._mean
        self._mean += delta / self._count
        delta2 = value - self._mean
        self._m2 += delta * delta2

        return None

    def count(self) -> int:
        return self._count

    def mean(self) -> float:
        if self._count == 0:
            raise ValueError("mean is undefined with no observations")
        return self._mean

    def variance(self) -> float:
        if self._count == 0:
            raise ValueError("variance is undefined with no observations")
        if self._count == 1:
            raise ValueError("sample variance is undefined with one observation")
        return self._m2 / (self._count - 1)
