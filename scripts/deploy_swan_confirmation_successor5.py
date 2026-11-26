"""Deploy the corrected lineage successor with independent GPU admission."""
import deploy_swan_confirmation_successor3 as deploy

deploy.RUNTIME = deploy.ROOT / "v4_confirmation5_runtime"
deploy.OUT = deploy.RUNTIME / "experiments/swan_v4_independent_confirmation5"
deploy.GROUP = deploy.ROOT / "v4_confirmation5_parallel_queue"
deploy.RUNNER_NAME = "swan_confirmation_successor5.py"
deploy.TEST_NAME = "test_swan_confirmation_successor5.py"
deploy.EXTRA_FILES = ("swan_confirmation_successor3.py",)
deploy.VERSION = "v4-confirmation/v5-lineage-validation-repair"
deploy.RESOURCE_LOCK = deploy.ROOT / "confirmation5_parallel1/gpu.lock"


if __name__ == "__main__":
    parser = deploy.argparse.ArgumentParser()
    parser.add_argument("action", choices=("prepare", "launch"))
    getattr(deploy, parser.parse_args().action)()
