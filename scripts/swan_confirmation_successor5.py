"""W04 v5 lineage-validation successor for inherited v1/v2 documents."""
import swan_confirmation_successor3 as implementation

implementation.OUT = implementation.ROOT / "experiments/swan_v4_independent_confirmation5"
implementation.PARENT = (implementation.ROOT.parent /
                         "v4_confirmation2_runtime/experiments/swan_v4_independent_confirmation2")


if __name__ == "__main__":
    raise SystemExit(implementation.main())
