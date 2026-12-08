# Checks

Run the offline checks from the repository root with Python 3.9 or newer.

```sh
python3 -B -m unittest discover -s tests
python3 -B .github/scripts/validate_repo.py
```

The unit suite checks presentation order, exact native dimensions, invalid input, unassessed geometry, report accuracy, and the bundled fixtures. The validator runs four exact-output evals. The triggers list three requests for each skill and three requests outside its scope.

- [Slide size inventory run](slide-size-inventory/runs.md)
- [Slide resize preflight run](slide-resize-preflight/runs.md)
