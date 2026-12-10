# Execution-model decision rule

For simple or dependent work, choose synchronous execution because it is simpler and avoids concurrency overhead.
Threads are less suitable because they add complexity without useful overlap.

For independent blocking I/O, choose threads when measurement shows a meaningful time savings.
Synchronous execution is less suitable because waiting times add up.

For CPU-bound pure-Python work, choose processes as the direction to investigate because separate processes can execute CPU work independently of the GIL.
Threading is less suitable because the GIL prevents parallel execution of pure-Python bytecode.

## Async decision rules

Use asynchronous execution when that measured overlap is meaningful, because our measurements showed a concurrent async (5 requests, 1.034s) ran faster than a sequential test on the same baseline (5 requests, 5.073s). This rule applies to independent I/O-bound waits; it does not claim that async makes CPU-bound work faster.
