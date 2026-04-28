# Cost Optimization

This guide provides strategies for optimizing Temporal Cloud costs while maintaining workflow reliability and observability.

## Overview

Temporal Cloud uses consumption-based pricing with two primary cost components: Actions and Storage. Optimization opportunities vary significantly based on your workload characteristics -- workflows with high signal volume face different cost drivers than long-running workflows with large payloads.

**Important**: Build workflows following best practices first, then optimize based on observed costs. Premature optimization can compromise observability and create operational challenges.

Every optimization involves tradeoffs. This guide helps you make informed decisions about where and how to optimize based on your specific requirements.

## Common Anti-Patterns

Avoid these patterns that either inflate costs unnecessarily or create problems through aggressive optimization:

**Premature Activity consolidation**: Combining Activities before understanding failure modes reduces observability and retry control. Activities should be split based on failure boundaries and retry requirements, not cost optimization alone. See "How many Activities should I use in my Temporal Workflow" for a decision framework.

**Inappropriate use of Local Activities**: Using local activities for all operations without understanding their failure semantics and limitations. Local activities don't provide worker-level isolation and have different retry behavior. See Local Activities documentation for guidance.

**Missing Continue-As-New**: Long-running workflows that don't implement Continue-As-New accumulate large event histories, increasing storage costs and impacting performance. Workflows running days or weeks or processing thousands of events require Continue-As-New.

**Unconfigured retry policies**: Allowing default retry policies for all activities can drive excessive retries on expensive operations. Expensive external API calls and rate-limited services need tailored retry policies.

**Large payloads in workflow history**: Passing multi-megabyte payloads through workflows when external storage (S3, blob storage) is more appropriate. Use compression or the claim check pattern for large data.

**Over-optimization at the expense of observability**: Aggressively optimizing costs without maintaining sufficient visibility for debugging and operational needs. Balance cost reduction with your team's observability requirements.

## Understanding Cost Drivers

Temporal Cloud pricing consists of Actions and Storage. See the Pricing documentation for current rates.

### Cost Distribution

For most workloads, Actions represent 70-90% of total costs. Storage typically accounts for 10-30%. Focus optimization efforts based on what's driving your costs:

**High Actions costs generally indicate**:
- Many activities per workflow
- Frequent signals, queries, or updates
- Long-running activities with heartbeats
- High activity retry rates
- Extensive query usage

**High Storage costs generally indicate**:
- Large payloads in workflow inputs, outputs, or activity results
- Long retention periods with high workflow volume
- Long-running workflows without Continue-As-New
- Workflows accumulating large event histories

### Optimization Priority

1. **Actions optimization**: Usually provides the largest cost reduction opportunity
2. **Active Storage optimization**: Relevant for long-running workflows or large payloads
3. **Retained Storage optimization**: Relevant for high volume combined with long retention periods

## Actions Optimization

Actions encompass workflow operations, activity executions, signals, queries, and other interactions with Temporal. Each represents a unit of consumption.

### Activity Granularity

Activity granularity is a fundamental architectural decision that impacts both costs and observability. More activities provide better visibility and retry control but increase the action count. Fewer activities reduce costs but limit observability.

For detailed discussion of this tradeoff, see "How many Activities should I use in my Temporal Workflow?"

### Child Workflows vs Activities

Child Workflows cost 2 Actions compared to an Activity's 1 Action. See Child Workflows documentation for detailed comparison of capabilities and use cases.

### Retry Policies

Each activity retry counts as 1 Action. Default retry policies can be aggressive, which is appropriate for most operations but costly for expensive external operations. Consider limiting maximum attempts, increasing initial intervals, and using larger backoff coefficients for expensive operations while maintaining standard retry behavior for normal operations. Refer to the blog post on "Mastering Workflow retry logic for resilient applications" for additional guidance.

### Local Activities

A Local Activity is an Activity Execution that executes in the same process as the Workflow Execution that spawns it. Therefore, multiple Local Activities that run back-to-back only count as a single billable action, whereas each regular Activity counts as a billable action. However, there are tradeoffs to converting regular Activities to Local Activities. Review the docs or reach out to your account team to learn more.

**If you answer yes to any of the following, you should probably stick with regular Activities**:
- Will your task take more than 10 seconds?
- Is it likely to fail and need retries?
- Is the work not idempotent (i.e., running it twice causes problems)?
- Do you need to handle incoming signals or updates immediately?
- Do you need separate resource management (like rate limits) for this task?

### Batching Operations

#### Search Attribute Upserts

Each `UpsertSearchAttributes` call counts as 1 Action regardless of how many attributes are updated. Batch related updates:

```go
// Multiple upserts (costly)
workflow.UpsertSearchAttributes(ctx, map[string]interface{}{"status": "processing"})
workflow.UpsertSearchAttributes(ctx, map[string]interface{}{"stage": "validation"})
workflow.UpsertSearchAttributes(ctx, map[string]interface{}{"progress": 50})

// Batched upsert (1 action)
workflow.UpsertSearchAttributes(ctx, map[string]interface{}{
    "status":   "processing",
    "stage":    "validation",
    "progress": 50,
})
```

#### Signal Handling

Where feasible, implement deduplication logic client-side or aggregate data into fewer signals. Use `SignalWithStart` instead of separate `StartWorkflow` and `SignalWorkflow` calls when initiating workflows with signals.

### Other Action Sources

**Heartbeats**: Activity heartbeats count as Actions when they reach the server. SDKs automatically throttle heartbeats to 80% of the heartbeat timeout. Adjust heartbeat timeout to only what's necessary for your use case. See Activity heartbeat documentation.

**Schedules**: Each scheduled workflow execution consumes 3 Actions.

**Queries**: Frequent queries for workflow state can accumulate Actions. For high-frequency status updates, consider a push-based approach where workflows proactively update external systems rather than clients continuously querying.

## Storage Optimization

Storage costs are divided into Active Storage (open workflows) and Retained Storage (closed workflow history during retention period). Active Storage is significantly more expensive than Retained Storage.

### Active Storage

Active Storage applies to open workflows and their event histories.

#### Continue-As-New

Continue-As-New starts a fresh workflow execution with clean history while maintaining workflow state. Essential for long-running workflows.

Use Continue-As-New for:
- Workflows running more than 24 hours continuously
- Workflows processing more than 1,000 signals, queries, or updates
- Event histories approaching 10,000 events (well before 51,200 limit)
- Workflows with indefinite duration

```go
func YourWorkflow(ctx workflow.Context, state WorkflowState) error {
    // Workflow logic

    // Check history size periodically
    info := workflow.GetInfo(ctx)
    if info.GetCurrentHistoryLength() > 9000 {
        return workflow.NewContinueAsNewError(ctx, YourWorkflow, state)
    }

    // Continue execution
}
```

See Continue-As-New documentation for detailed guidance.

**Tradeoff**: Splits workflow history across multiple executions. Implement correlation ID patterns or use consistent Workflow IDs to track related executions.

#### Payload Management

Large payloads increase storage costs and can impact performance.

**Compression**: Implement custom DataConverter with compression for moderately large payloads (100KB-1MB). See Data Converter documentation.

```go
func NewCompressedDataConverter() converter.DataConverter {
    return converter.NewCompositeDataConverter(
        converter.NewNilPayloadConverter(),
        converter.NewByteSlicePayloadConverter(),
        NewZstdPayloadConverter(), // Custom compression
        converter.NewProtoJSONPayloadConverter(),
        converter.NewJSONPayloadConverter(),
    )
}
```

**Claim Check Pattern**: For very large payloads or binary data, store data externally and pass references through workflows.

```go
// Pass reference instead of full data
type ClaimCheckInput struct {
    S3Key    string
    S3Bucket string
    Metadata map[string]string
}

// Activity retrieves from external storage
func ProcessLargeData(ctx context.Context, input ClaimCheckInput) error {
    data := s3Client.GetObject(input.S3Bucket, input.S3Key)
    result := processData(data)
    resultKey := s3Client.PutObject(input.S3Bucket, result)
    return ClaimCheckOutput{S3Key: resultKey}
}
```

**Tradeoffs**:
- Compression makes payloads less readable in Temporal UI and requires decompression tooling
- Claim check adds external dependencies, requires lifecycle management, and makes payloads invisible in Temporal UI

#### Omit Input Payloads for Local Activities

Some SDKs support explicitly omitting input payloads for local activities from workflow history. See language-specific documentation for availability and configuration.

For example, in Java: `setDoNotIncludeArgumentsIntoMarker` in `LocalActivityOptions`.

**Tradeoff**: Reduces storage but eliminates visibility into local activity inputs for debugging.

### Retained Storage

Retained Storage applies to closed workflow history during the retention period.

#### Retention Periods

Default retention is 30 days (configurable 1-90 days). Adjust based on operational and compliance requirements.

```shell
# Set retention when creating namespace
tctl namespace register --namespace my-namespace --retention 14

# Update existing namespace
tctl namespace update --namespace my-namespace --retention 14
```

**Considerations**:
- Shorter retention reduces costs but limits historical analysis
- Segment namespaces by retention requirements (production-critical: 30-90 days, production-standard: 14 days, development: 7 days)
- Audit investigation patterns before shortening retention
- Ensure compliance requirements are met

See Namespace retention documentation for configuration details.

**Tradeoff**: History is permanently deleted after retention period expires. Ensure external logging or archival for data needed long-term.

#### Workflow Export

Temporal Cloud supports exporting workflow histories to external storage for compliance while maintaining shorter retention periods. Note that workflow export costs 1 Action per export.

See Workflow Export documentation.

## Measuring and Validating

Establish baseline metrics before optimizing and validate impact after implementation.

### Baseline Metrics

Track:
- Actions consumption (per workflow, per day/month, by namespace)
- Storage consumption (Active and Retained)
- Monthly costs (total, per namespace, per workflow type)
- Observability metrics (time to debug, incident detection)

### Validation Approach

1. **Test in non-production**: Validate functional correctness before production deployment
2. **Monitor comprehensively**: Track Actions, Storage, workflow performance, and observability impact
3. **Progressive rollout**: Deploy to small percentage, validate, then expand
4. **Continuous review**: Re-evaluate optimization effectiveness quarterly as system evolves

### Success Criteria

- Cost reduced without increasing time to debug issues
- Workflow success rates maintained or improved
- No increase in production incidents due to reduced observability
- Team can effectively operate and debug workflows

### Tools

- Temporal Cloud dashboard for Actions and Storage metrics
- Workflow history for per-workflow billable Actions estimates
- Export metrics to observability platforms (Datadog, Grafana, etc.) for custom monitoring

## When to Get Help

Engage the Temporal team for workflow audits when experiencing:
- Complex workflow patterns with unclear optimization paths
- Compliance requirements limiting optimization options
- Need for custom DataConverters or advanced patterns
- Desire for expert validation of optimization strategies

Contact Temporal support to discuss optimization services.
