# Execution-model decision rule

For simple or dependent work, choose synchronous execution because it is simpler and avoids concurrency overhead.
Threads are less suitable because they add complexity without useful overlap.

For independent blocking I/O, choose threads when measurement shows a meaningful time savings.
Synchronous execution is less suitable because waiting times add up.

For CPU-bound pure-Python work, choose processes as the direction to investigate because separate processes can execute CPU work independently of the GIL.
Threading is less suitable because the GIL prevents parallel execution of pure-Python bytecode.
