"""Use the block confirmation rule with one fixed River flag gate."""

from fleetcal.block_flags import BlockFlags
from fleetcal.live import DETECTOR_NAMES

DETECTOR_MODES = ("or", *DETECTOR_NAMES)


class DetectorFlags(BlockFlags):
    """Run the same detector selection at every address and in every period."""

    def __init__(self, references, *, block=1, periods=1, confirm_every=None, detector="or"):
        if not isinstance(detector, str) or detector not in DETECTOR_MODES:
            raise ValueError("детектор должен быть or, adwin, ddm или ph")
        self._detector = detector
        super().__init__(references, block=block, periods=periods, confirm_every=confirm_every)

    def _open(self):
        super()._open()
        if self._detector != "or":
            self._detectors = [{self._detector: states[self._detector]} for states in self._detectors]
