# Invalid experiment

Status: `invalid_overlap_mask`.

The independent audit found that repeated occurrences of the same template
shared active candidate nodes. Clearing only `candidate_mappings` was
insufficient because the upstream S2Match swap operation does not enforce that
pool when swapping existing assignments.

No result in this directory is reportable. The corrected preregistration and
rerun are in `experiments/swan_local_multi_instance2`, where blocked nodes are
removed from both the candidate pool and the S2Match weight graph.
