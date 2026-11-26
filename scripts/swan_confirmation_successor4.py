"""W04 v4 packaging successor for the v3 missing sealed-source failure."""
from pathlib import Path

import swan_confirmation_successor3 as implementation

implementation.OUT = implementation.ROOT / "experiments/swan_v4_independent_confirmation4"
implementation.PARENT = (implementation.ROOT.parent /
                         "v4_confirmation2_runtime/experiments/swan_v4_independent_confirmation2")


if __name__ == "__main__":
    raise SystemExit(implementation.main())
