# Architecture overview

A short public summary. The full Master Architecture is still under review.

## Input System rules

1. Accept only supported input types.
2. Validate input before it enters the queue.
3. Store accepted input in a durable queue, processed in arrival order.
4. Limit the complexity of JSON input.
