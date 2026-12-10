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

## CPU-bound pure-Python results

I measured the same total workload of 5,000,000 increments.

- Sequential time: 0.061 seconds
- Threaded time with 4 workers: 0.103 seconds

The threaded version was slower because under CPython, the GIL prevents multiple threads from executing pure-Python bytecode at the same instant, and thread scheduling adds overhead

This result applies to this particular test. It does not mean threads never help: for I/O bound tasks, threads can overlap waiting time.

## Sequential vs Concurrent Async results

Sequential async: 5 requests in 5.073 seconds
Concurrent async: 5 requests in 1.034 seconds

## Timeout test results

I chose a 2-second timeout because a 1-second timeout was too short to allow a call to finish; this trades away reliability when a response arrives later.
