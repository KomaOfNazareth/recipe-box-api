# Sequential Baseline vs Threaded update

## Sequential baseline

| Calls | Total elapsed time |
| ---: | ---: |
| 1 | 1.004 seconds |
| 3 | 3.031 seconds |
| 5 | 5.046 seconds |

### Why duration increases with number of calls

Duration increases because each request must finish before the next request begins, so the waiting times accumulate

### Why saving this baseline matters before changing how the program executes

This matters because we want to know if there's a material improvement in processing time post-updates

## Async update

| Calls | Total elapsed time |
| ---: | ---: |
| 1 | 1.019 seconds |
| 3 | 1.022 seconds |
| 5 | 1.036 seconds |

### Why calls stay near 1 sec

Worker threads can wait on different requests at the same time, so the total duration is close to the longest individual request rather than the combined sum of all request waits
