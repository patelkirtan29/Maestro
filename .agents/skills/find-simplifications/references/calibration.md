# Calibration patterns

Generic patterns for judging a candidate that an unused-symbol search cannot settle.

- **Producerless or consumerless fields.** A key written but never read (or read but never written) is dead even when tests and serializers mention it. Delete the declaration, forwarding, and the tests that only assert it. A working extension point that nothing in the repo uses is different: keep it if it is a deliberate external entry point.
- **Distinctions with no consumer action.** Several internal states that all lead to the same user-visible status can collapse to one. Do not collapse states that record durable facts (start and end markers, crash-repair data) just because one viewer ignores them.
- **General versus explicit.** A used feature can still cost more than the outcome needs. State the loss as plainly as the deletion; "fewer tests" or "smaller code" alone never justifies losing data or required behavior.
- **Assumptions at the consuming operation.** A default that grew shared storage or sync logic can become a required argument at the call that needs it. Do not move a check past the place that must enforce it.
- **Derive at use.** Replace a copied buffer or cache with a read of the authoritative source when the consumer only needs the value at one moment. Capture-time and read-time guarantees differ; name which one is required.
- **Composition owners.** Check what actually launches or resolves a file before trusting names like demo, example, or helper. A smaller file count is not a gain if the config and lifecycle glue remains.
- **Past rejections are scoped.** Revisit one only with new evidence against the failed premise, and measure implementation, glue, tests, and supported behavior together.
