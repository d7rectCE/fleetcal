"""Causal PH flag filter for binary losses. Never removes an accepted decision."""

from collections import deque

from fleetcal.confirmation import FleetConfirmation

WINDOW = 128
MAX_ONES = 19


class RecoveryGate:
    """Keep passing every loss to stepup, suppress new flags until recovery.

    One instance covers one synchronous fleet for its lifetime. Supply a full
    vector of new bits and raw detector flags to update at each observation.
    Raw detectors run continuously outside this wrapper.
    """

    def __init__(self, k: int):
        self.monitor = FleetConfirmation(k, mode="stepup", alpha=0.05, alternatives=(0.25,))
        self._closed = [None] * k
        self.suppressed = 0

    @property
    def closed(self):
        """One Boolean per address, as of the most recent committed batch."""
        return tuple(queue is not None for queue in self._closed)

    def update(self, losses, flags):
        losses, flags = tuple(losses), tuple(flags)
        if len(losses) != len(self._closed) or len(flags) != len(losses):
            raise ValueError("A full synchronous fleet is required")
        if any(value not in (0, 1) for value in losses + flags):
            raise ValueError("Expected binary losses and flags")
        bits, passed = list(map(int, losses)), list(map(int, flags))
        for i, queue in enumerate(self._closed):
            if queue is None:
                continue
            queue.append(bits[i])
            if len(queue) == WINDOW and sum(queue) <= MAX_ONES:
                self._closed[i] = None
            else:
                self.suppressed += passed[i]
                passed[i] = 0
        batch = self.monitor.update(bits, passed)
        for row in batch.rows:
            if row.alert:
                self._closed[row.address] = deque(maxlen=WINDOW)
        return batch
