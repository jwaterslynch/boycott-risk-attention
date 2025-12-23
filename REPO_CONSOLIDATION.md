# Repository Consolidation Complete

## Status: ✅ Complete

All files have been consolidated to the external drive, and the old location now points to it via symlink.

## Repository Location

**Canonical location:**
```
/Volumes/Jules Hardrive/active_projects/boycott-risk-attention
```

**Symlink (for compatibility):**
```
/Users/julianwaterslynch/Code/boycott-risk-attention
→ /Volumes/Jules Hardrive/active_projects/boycott-risk-attention
```

Both paths now point to the same repository.

## What Was Done

1. **Consolidated files:**
   - Used `rsync --ignore-existing` to copy any missing files from old location
   - Preserved all existing files on external drive

2. **Created symlink:**
   - Removed old `/Users/julianwaterslynch/Code/boycott-risk-attention` directory
   - Created symlink pointing to external drive location

3. **Verified:**
   - ✅ 29 scripts found
   - ✅ 24 processed files found
   - ✅ Symlink working correctly
   - ✅ All key files present

## For Cursor

When giving instructions to Cursor, use:

```
You are working in /Volumes/Jules Hardrive/active_projects/boycott-risk-attention 
(also symlinked as /Users/julianwaterslynch/Code/boycott-risk-attention). 
All code and data live in this repo.
```

Or simply:
```
You are working in /Volumes/Jules Hardrive/active_projects/boycott-risk-attention
```

## Verification

From terminal:
```bash
# Both commands show the same files
cd "/Users/julianwaterslynch/Code/boycott-risk-attention"
ls scripts/

cd "/Volumes/Jules Hardrive/active_projects/boycott-risk-attention"
ls scripts/
```

Both should show the same 29 scripts.

## Next Steps

1. **Open in Cursor:**
   - File → Open Folder → `/Volumes/Jules Hardrive/active_projects/boycott-risk-attention`

2. **Review classifier samples:**
   - Open `data/processed/boycott_classifier_samples.csv`
   - Mark false positives/negatives
   - Document findings

3. **Continue analysis:**
   - All scripts and data are in the consolidated repo
   - Everything points to the external drive location

