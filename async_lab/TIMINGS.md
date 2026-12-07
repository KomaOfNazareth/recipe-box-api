# Sequential baseline

| Calls | Total elapsed time |
| ---: | ---: |
| 1 | 1.004 seconds |
| 3 | 3.031 seconds |
| 5 | 5.046 seconds |

## Why duration increases with number of calls

Duration increases because each request must finish before the next request begins, so the waiting times accumulate

## Why saving this baseline matters before changing how the program executes

This matters because we want to know if there's a material improvement in processing time post-updates
