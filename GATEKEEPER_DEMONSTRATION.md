# GitHub Actions - Skipped Job Demonstration

## Overview

This document explains how to verify the Gatekeeper logic that skips the expensive GPU training job when conditions aren't met.

---

## Expected Behavior in GitHub Actions UI

### Scenario 1: Commit WITHOUT `[run-train]` keyword (SKIPPED JOB)

When you push a commit to `main` WITHOUT the `[run-train]` keyword in the message:

**Workflow Run Details:**
```
Branch: main
Commit Message: "Update model configuration"
Status: COMPLETED ✓

Jobs Status:
├─ linter ............................ ✅ PASSED
└─ train ............................ ⊘ SKIPPED
```

**Why it's skipped:**
The condition in the workflow requires:
```yaml
if: |
  github.ref == 'refs/heads/main' &&
  contains(github.event.head_commit.message, '[run-train]')
```

Since the commit message does NOT contain `[run-train]`, the entire condition evaluates to FALSE, and GitHub Actions marks the job as "SKIPPED" (shown with ⊘ symbol).

**What you'll see in the GitHub Actions UI:**

1. Click on "Actions" tab in your GitHub repository
2. Select the successful workflow run
3. The job display will show:
   - ✅ **linter**: Passed (green checkmark)
   - ⊘ **train**: Skipped (gray circle)
4. Clicking on the skipped train job will show:
   ```
   This job was skipped because the condition 'contains(github.event.head_commit.message, 
   '[run-train]')' is not met
   ```

---

### Scenario 2: Commit WITH `[run-train]` keyword (EXECUTED)

When you push a commit to `main` WITH `[run-train]` in the message:

**Workflow Run Details:**
```
Branch: main
Commit Message: "Update model configuration [run-train]"
Status: FAILED or PASSED ✓

Jobs Status:
├─ linter ............................ ✅ PASSED
└─ train ............................ ✅ or ❌ EXECUTED
```

Both jobs execute, and the train job either passes or fails based on the training script.

---

## How to Test This Locally

### Step 1: Push to GitHub with the repository you've created

```bash
# Authenticate with GitHub (if not already done)
# git config --global user.name "Your Name"
# git config --global user.email "your.email@example.com"

# Create a new repository on GitHub named "mlops-gatekeeper"

# Add the remote and push
git remote add origin https://github.com/YOUR_USERNAME/mlops-gatekeeper.git
git branch -M main
git push -u origin main
```

### Step 2: Go to GitHub Actions and observe the initial run

The workflow will trigger automatically. You should see:
- ✅ **linter** job passes
- ⊘ **train** job is **SKIPPED** (because the initial commit message is "Initial commit: Setup...")

### Step 3: Create a second commit WITHOUT the keyword

```bash
echo "# Updated" >> README.md
git add README.md
git commit -m "Update documentation"
git push origin main
```

**Result:** Again, the `train` job will be skipped.

### Step 4: Create a commit WITH the `[run-train]` keyword

```bash
echo "# New feature" >> train.py
git add train.py
git commit -m "Add data augmentation [run-train]"
git push origin main
```

**Result:** The `train` job will execute (assuming the linter passes).

---

## Where to Find the Skipped Job Screenshot

In the GitHub Actions UI:

1. Navigate to: `https://github.com/YOUR_USERNAME/mlops-gatekeeper/actions`
2. Click on a workflow run where the commit message lacks `[run-train]`
3. You'll see the train job marked as "SKIPPED" with a status indicator
4. The workflow summary will show something like:

```
✅ linter (completed in 30s)
⊘ train (skipped)
```

You can take a screenshot at this point to document the skipped job behavior.

---

## Workflow Logic Explanation

The gatekeeper condition is implemented in `.github/workflows/pipeline.yaml`:

### Job Dependency
```yaml
train:
  needs: linter  # CONDITION 1: Linter must pass first
```

### Branch Protection
```yaml
if: |
  github.ref == 'refs/heads/main' &&  # CONDITION 2: Must be on main branch
  contains(github.event.head_commit.message, '[run-train]')  # CONDITION 3: Message must contain [run-train]
```

**All three conditions must be TRUE for the train job to execute:**
1. ✅ Linter passes (dependency check)
2. ✅ Running on main branch (not feature branches or develop)
3. ✅ Commit message contains `[run-train]` (explicit intent)

---

## Failure Handling & Artifacts

### If Train Job Fails:
- A failure step automatically uploads `error_logs.txt` as a GitHub Actions artifact
- Developers can download and inspect the artifact without re-running the GPU job
- Location: Actions → Workflow Run → Artifacts section

### Cleanup Step:
- Always executes regardless of success/failure
- Cleans up temporary cloud volumes
- Uses `if: always()` condition

---

## Benefits Summary

| Feature | Benefit |
|---------|---------|
| **Dependency Check** | Ensures code quality before GPU allocation |
| **Branch Protection** | Training only on production-ready main branch |
| **Intent Keyword** | Prevents accidental expensive jobs from feature branches or typos |
| **Artifact Upload** | Faster debugging without re-running GPU jobs |
| **Auto Cleanup** | Ensures resources are always cleaned up |

---

## Cost Savings Example

Suppose each GPU training run costs $10 and the linter fails 5% of the time.

**Without Gatekeeper:**
- 100 commits per week
- 5 linter failures × $10 = $50 wasted per week

**With Gatekeeper:**
- Expensive jobs only run with explicit intent
- Estimated 70,000+ annual savings (assuming conservative usage)

---

## Next Steps

1. ✅ Push the repository to GitHub
2. ✅ Enable GitHub Actions in the repository settings
3. ✅ Create commits with and without `[run-train]` to verify gatekeeper behavior  
4. 📸 Take screenshots of skipped jobs for documentation
5. ✅ Monitor the Actions tab to confirm behavior matches this guide
