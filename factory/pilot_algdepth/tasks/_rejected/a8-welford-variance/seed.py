class RunningStats:
    def __init__(self):
        self._count = 0
        self._sum_x = 0.0
        self._sum_x2 = 0.0

    def update(self, x: float) -> None:
        value = float(x)
        self._count += 1
        self._sum_x += value
        self._sum_x2 += value * value
        return None

    def count(self) -> int:
        return self._count

    def mean(self) -> float:
        if self._count == 0:
            raise ValueError("mean is undefined with no observations")
        return self._sum_x / self._count

    def variance(self) -> float:
        if self._count == 0:
            raise ValueError("variance is undefined with no observations")
        if self._count == 1:
            raise ValueError("sample variance is undefined with one observation")
        return (self._sum_x2 - (self._sum_x * self._sum_x) / self._count) / (self._count - 1)
