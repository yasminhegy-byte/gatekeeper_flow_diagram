# MLOps Pipeline with Gatekeeper Logic

This repository demonstrates a CI/CD pipeline with strict resource governance for GPU-accelerated training jobs.

## Pipeline Architecture

### Jobs:

1. **Linter Job** (Lightweight)
   - Runs on every push/PR
   - Validates code quality with flake8 and pylint
   - Quick feedback loop

2. **Train Job** (GPU-Accelerated) 
   - **Only executes when ALL conditions are met:**
     - ✅ Linter job passes (dependency)
     - ✅ Code is on `main` branch (branch protection)
     - ✅ Commit message contains `[run-train]` (manual intent)

### Failure Handling:

- If `train` job fails:
  - Automatically uploads `error_logs.txt` as a GitHub Actions artifact
  - Developers can inspect logs without re-running expensive GPU job

### Cleanup:

- Cleanup step runs with `always()` condition
- Cleans up temporary cloud volumes regardless of job success/failure

## How to Trigger Training

To trigger the expensive training job, push to `main` with a commit message containing `[run-train]`:

```bash
git commit -m "Update model configuration [run-train]"
git push origin main
```

Without the `[run-train]` keyword, the training job will be **skipped**.

## Files

- `.github/workflows/pipeline.yaml` - Main CI/CD workflow definition
- `train.py` - Mock training script
- `requirements.txt` - Python dependencies

## Benefits

✅ **Cost Control**: GPU jobs only run with explicit intent  
✅ **Code Quality**: Ensures linter passes before expensive operations  
✅ **Branch Protection**: Training only on production branch  
✅ **Debugging**: Failed job artifacts for root cause analysis  
✅ **Clean State**: Automatic cleanup of temporary resources
