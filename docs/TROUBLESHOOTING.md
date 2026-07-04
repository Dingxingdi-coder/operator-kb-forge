# Troubleshooting

## `validate_records.py` fails with missing fields

Open the reported JSON file and add the missing required fields. Do not delete required fields to make validation pass.

## Retrieval returns irrelevant records

Add hard filters: `--backend`, `--stage`, `--dtype`, and `--shape`. If irrelevant records remain, improve their `trigger`, `guards`, or `invalid_when` fields.

## The agent repeats a failed direction

Record the failure signature in `kb/quarantine/failures/` or task-local `tabu.json`. Include the error class, message pattern, failed shape, and why the attempted fix failed.

## A candidate is faster but fails edge tests

Do not rank the candidate. Correctness is a hard gate. Store it as a failure or partial trajectory, not as an optimization skill.

## A profile record does not reproduce

Check target fingerprint, clock policy, warmup, device isolation, driver/runtime versions, and benchmark sample count. Move the record back to quarantine if reproducibility is weak.
