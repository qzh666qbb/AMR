"""Deploy the corrected packaging successor on a parallel GPU admission lock."""
import deploy_swan_confirmation_successor3 as deploy

deploy.RUNTIME = deploy.ROOT / "v4_confirmation4_runtime"
deploy.OUT = deploy.RUNTIME / "experiments/swan_v4_independent_confirmation4"
deploy.GROUP = deploy.ROOT / "v4_confirmation4_parallel_queue"
deploy.RUNNER_NAME = "swan_confirmation_successor4.py"
deploy.TEST_NAME = "test_swan_confirmation_successor4.py"
deploy.EXTRA_FILES = ("swan_confirmation_successor3.py",)
deploy.VERSION = "v4-confirmation/v4-packaging-repair"
deploy.RESOURCE_LOCK = deploy.ROOT / "confirmation4_parallel1/gpu.lock"


if __name__ == "__main__":
    deploy.parser = deploy.argparse.ArgumentParser()
    deploy.parser.add_argument("action", choices=("prepare", "launch"))
    getattr(deploy, deploy.parser.parse_args().action)()
