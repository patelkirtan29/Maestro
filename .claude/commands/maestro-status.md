Show the status of the last Maestro run.

## Instructions

1. Check if `workspace/` directory exists. If not, tell the user no run has happened yet.

2. If `workspace/maestro_report.md` exists, read and print it.

3. List all subdirectories under `workspace/`. For each subdirectory, list the files inside it (using Bash: `find workspace/ -type f | sort`).

4. Print a summary table:
   | Project | Files | Size |
   |---------|-------|------|
   (one row per workspace subdirectory)
