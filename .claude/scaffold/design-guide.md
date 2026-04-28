# SA Workflow Design & Best Practices Guide

## Overview

### Prerequisites

The customer has already vetted Temporal and/or Temporal Cloud as a suitable platform for building their use case(s).

### Goals

The goals of a Workflow design session are to:
- Ensure the customer is using the Temporal primitives correctly and aligned with our best practices
- Answer specific customer questions on Workflow design
- Advise on any gotchas or potential issues with the Workflow
- Build customer confidence on their path to production with Temporal

### Non-Goals

- Discover or Confirm Temporal or Temporal Cloud suitability for this use case. See SA Customer Evaluation Runbook for that.
- Deep debugging or troubleshooting of production issues (enter a support ticket for that)
- Perfection: no 1-hour session will yield a perfect workflow. It will be an iterative process

## Preparation

### For the SA

The SA must be familiar with all of the Temporal concepts and primitives in this document. This document is not a replacement for the Temporal documentation, the Developer's Guide, the SDK Samples, the Community Forums, or Slack. Rather, this document highlights (and references) knowledge from those sources that is relevant to Workflow Design and Best Practices.

This guide should help the SA focus on key Workflow design elements and usage of Temporal primitives in a Workflow. However, it will take time for you to review and become familiar with all of the topics. Take that time. Read the docs. Play with the samples. Shadow your fellow SAs. Contribute back to this doc with your newly acquired knowledge.

### For the Customer

Prior to the meeting, request that your customer provides the following:
- A description of the use case and the business process during which it runs
- A diagram of the Workflow with Activities, etc.
- Access to Workflow Execution history in the Temporal UI (if code has been written and run successfully)
- Access to code (if code has been written and customer is comfortable with sharing)

## Workflow Design

The following sections include questions, prompts and areas to guide the user throughout the design session.

### General

**What is the customer's level of experience with Temporal?**
- Is this the first Workflow they have designed or implemented?
- What is their overall comfort level with and knowledge of Temporal, its primitives, and the execution model?

**Have the customer walk through the diagram.**
- What is the business process?
- Where does Temporal fit in the overall architecture?
  - Is everything a Workflow, or is it just being used for one part of the overall system?
- What invokes the Workflow?
  - Is it a user action, a system event, or a cron/schedule?
- How often is the Workflow called?
  - What is the expected peak volume? (e.g. 10x/day? 10x/second? More? Less?)
- How long does the Workflow run?
  - Does it complete in seconds? Months? Longer?
- How many Activities, or other steps/actions, are in the Workflow?
  - Are they sequential, or do they run in parallel?
- What is done in the Activities?
  - Are Activities too granular or too broad?
  - Are there multiple steps within an Activity?

At this point, the discussion may still be high level. Perhaps your customer has attempted to steer the conversation in another direction.
- Ensure you have a good high level understanding before going too deep into the weeds.
- If your customer has immediate questions, and areas to focus on, you can follow their lead using the sections below to guide your review of their Workflows, Activities, Signals, Queries, etc... as needed.
- If they bring you deep into code, you can pull back out (if you need to) by asking to view the workflow history in the UI, or revisit the diagram

**Gut check for Use Case and Design**

- Is this an appropriate use-case for Temporal?
  - Almost anything can be a valid use case, but watch out for:
    - Extreme low latency, e.g. high-frequency algo trading where milliseconds matter
    - Synchronous read-only operations, i.e. if you just need to query records out of a DB, you don't need Temporal.
    - Big data passing through Temporal. Temporal is a control-plane, it should not be used for the data-plane.

- Indicators of a good design
  - Workflow determinism
  - Activity idempotency
  - Appropriate management of the Event History size
  - Understanding and consideration of Temporal limits and Cloud limits
  - Appropriate use of timeouts and retry options

- Indicators of a sub-optimal design
  - DIY state management
    - Are they unnecessarily persisting status or entities to a database?
      - It is valid/necessary to persist data for historical, reporting or aggregate query purposes
    - Are they sending messages (via Kafka, RabbitMQ, etc.) for the purpose of choreography to other components in the system? (perhaps those should be Workflows as well)
  - Misuse of Child Workflows
  - Misuse of Local Activities
  - Misuse of Search Attributes

### Common Design Questions

**When to use Local Activity (vs. Activity)?**
- Use regular Activities unless your use case requires very high throughput and large Activity fan-outs of very short-lived Activities.
- Reference:
  - Best practices for Local Activities
  - Community forum: Local Activity vs Activity
  - Slide deck: Workflow Latency: Regular Activities vs Local Activities

**When to use Child Workflow (vs. Activity)?**
- When in doubt, use an Activity
- Reference:
  - Best practices for Child Workflows
  - Docs: When to use a Child Workflow versus an Activity

**Can a WF communicate with another WF?**
- Yes, via Nexus sync operations
- Yes. Can be done with:
  - Signals
  - Queries
  - Updates
- You can Signal from a Workflow and Query/Update through an Activity within a Workflow.

**Can a WF communicate with another WF in a different Namespace?**
- Yes, via Nexus
- Old Way -- Yes through an Activity as follows:
  - Create a new Temporal Client
  - Use that Client within an Activity to Signal, Query or Update the WF in another Namespace

**How to handle large payloads?**
- Pass references to data
  - Consider Temporal Large Payload Codec (from DataDog) to automatically replace data with reference
    - Some caution using a Large Payload Codec
      - Causes a remote access for every payload
      - Do it explicitly on a case-by-case basis (Don't do this implicitly)
      - Lots of remote writes/reads can affect workflow performance.
    - Consider moving the work into activities
      - The first activity takes the ID and gets the data and continues the workflow
      - The last activity takes the results, stores it and returns an ID
      - Challenge is knowing which bits of data are needed inside the workflow logic
- Store data on local disk and use sticky Activities
- Consider a broader Activity that gathers AND processes data within a single Activity
- Reference:
  - Best practices for Activity Input and Outputs

**How to handle large Workflow History?**
- Use Continue-As-New at or before the WARN levels (10mb or 10k events)
  - Note that Cloud users will *not* see the default warning, as it is emitted on the server side, however they can obtain WF history length through the SDK.
  - Also, the SDKs now contain a "suggestContinueAsNew()" API that can be used to determine when to CAN.
    - Java - `Workflow.getInfo().isContinueAsNewSuggested()`
    - Go - `GetContinueAsNewSuggested()` from GetWorkflowInfo
    - Python - `is_continue_as_new_suggested` from Workflow.info
    - TypeScript - `workflowInfo().continueAsNewSuggested`
    - Dotnet - `Workflow.ContinueAsNewSuggested`
- Use Child Workflows to partition the work
- Reference:
  - Best practices for WF Event History

**How to run Activities / Child WFs in parallel and aggregate results?**
- All executions by the API (e.g. Execute Activity, Execute Child WF) return some form of a Promise, Future, or Awaitable (depending on the SDK).
- This is by default asynchronous invocation. To run execs in parallel, just don't block on getting the result of a promise
- Gather the promises in an array and when appropriate, iterate over the array and Get the results from the promises

**When to use Worker-specific Activity Task Queues?**
- Use Worker-specific Activity Task Queues for:
  - Special purpose hardware or capabilities for workers (e.g. GPUs)
  - Activities that need to run on the same worker
    - Such as when workers need to access local filesystem files.
    - Such as when workers need to run on a machine with elevated access.
    - Such as when workers need to run on a machine with differentiated hardware, such as GPUs.
  - Rate-limiting
- Reference:
  - Best practices on Activity specific task queues

**When to use a schedule vs a timer?**
- Use timers when:
  - Your delay is relative (e.g. wait 2 days)
  - Your delay happens inside a Workflow Execution
  - Would exceed 200 schedule actions per second (default is 10)
- Use schedules when:
  - Your delay is for an entire Workflow Execution
  - Your delay is for a set time (e.g. 3pm Wednesdays)
  - Your delay is recurring (though you can limit schedule runs to a single execution)

**Can I intentionally let a task queue backlog grow by underprovisioning workers for some period of time?**
- Yes, **BUT**... be aware that Temporal does not guarantee FIFO. Task processing currently prioritizes sync match over async match. Therefore a task on the backlog may be processed after a newer task is scheduled (when the newer task is able to sync match). [Issue 2517 will provide config alternative when implemented]

## Best Practices

### Workflows

**Do they understand Workflow Determinism requirements?**
- A Workflow Definition can (and will) be executed many times. Any re-execution must follow the same execution path for a given input to the Workflow Definition.
- Have they encountered non-determinism errors (NDEs)?
  - Are they unit testing using the Replayer with past Workflow histories?
  - If NDEs occur due to code changes, see the Versioning section.
- Ref: community post about determinism

**Do they understand the Event History?**
- A single execution has limits on the size of the Event History. Are they at risk of hitting the limits?
  - Is there a strategy to use Continue-As-New within a single workflow or use Child Workflows to partition the work across multiple Workflows?
- Temporal scales out incredibly well. Partition work *across* Workflows rather than performing too much work *within* a single Workflow.

**Do they set Workflow Id to a meaningful business identifier (or not)?**
- Are they leveraging Workflow Id uniqueness constraints for running Workflows?
- Do they explicitly set a Workflow Id Reuse Policy for closed Workflows? If so, why?
- A Workflow Id cannot be reused for Open Workflows.
  - It can effectively act as an idempotency key in designs where the Workflow may be started more than once.
- Do not reuse the same Workflow Id with high frequency as it can result in server performance issues [ref]
- In addition, the Workflow *Run Id* can change during a Workflow Execution (e.g. during Retry).
  - Do *not* rely on Run Id for any logical choices in a Workflow, as this will lead to non-determinism issues.

**Do they explicitly set any Workflow Timeout options?**
- Generally, the defaults for Workflow Timeouts are sufficient. We do *not recommend changing the defaults*.
  - Workflow Execution Timeout and Workflow Run Timeout default to infinite
  - Workflow Task Timeout defaults to 10 seconds
    - Potential reasons to increase WFT timeout:
      - Time consuming data converters
      - Large WF history
    - Maximum value is 120 seconds
    - Can be overridden at a namespace level via Dynamic Config via a support ticket
    - Monitor CPU & Garbage Collection (if applicable) and the following SDK metrics
      - `workflow_task_execution_latency`
      - `request_failure` on the API `RespondWorkflowTaskCompleted`
    - Possible causes of Workflow Task Timeouts include
      - CPU going over 100%
      - Starting a ton of async activities and combined inputs go over 4 MB
      - Returning more than 2 MB of data
    - Workflow tasks will retry with a backoff until a maximum retry interval of 10 minutes is reached [ref]
- If you need to timeout a Workflow, use explicit Timers within the Workflow, rather than setting exec or run timeouts.

**Do they understand Workflow Failure / error / exception handling?**
- Any error that is **not** a Temporal Failure will fail the WF Task, which will be retried indefinitely until it succeeds
  - The exception is the Go SDK, where `error` fails the WF and `panic` fails the WFT

**Do they set a Workflow Retry policy?**
- Why do they?
  - This is generally not recommended.
  - By design, a Workflow should not fail due to intermittent issues

### Child Workflows

**Do they use Child Workflows?**
- **Do** use Child Workflows strategically to:
  - Partition large workloads into smaller chunks to stay under history size limits
  - Target specific hosts (eg TaskQueue) due to security, workload profile, or other *strategic* reasons
  - Extract behavior to simplify or explicitly define team ownership (eg Shared Kernel)
- **Do not** use Child Workflows to:
  - Organize code
    - Use standard features of your programming language (e.g. packages, objects, structs, etc.) for code organization and modularity
  - Reduce cost
    - Child WFs will result in more events and actions than just using an Activity within the main WF (and on cloud Child WF counts as 2 actions)
- When to use a Child Workflow versus an Activity
  - **When in doubt, use an Activity**
- Valid reasons to use a Child Workflow
- As of July 2025, starting hundreds of child workflow per parent can cause multi-minute delays

**How many Child WFs are being started by a Parent?**
- A single Parent SHOULD NOT start more than 1000 Children (per docs)
  - **Note** that this is *not* a hardcoded limit though, but rather a code-smell.
  - See thread where this "limit" was clarified as being *guidance*, not *absolute*.
  - Also see discussion where an alternative is proposed to remove the code-smell.
  - Alternatives are proposed in related threads.

**Do the Parent and Child WF need to share state?**
- If so, they can only communicate via Signals
  - Local state cannot be shared

**Does the Parent need to wait on the Child Workflow result?**
- Review the Parent Close Policy configuration

### Activities

**Do they understand Activity Idempotency as a best practice?**
- An Activity Definition may be executed multiple times during failure scenarios.
  - An Activity will only be executed *once* if it is successful, but has *at-least-once* semantics due to potential failure during execution
- We recommend using idempotency keys
- See https://temporal.io/blog/idempotency-and-durable-execution

**Are Activities short-term or long-running?**
- Are timeouts set appropriately for the Activity duration?
- There is not a firm definition of "short" (perhaps a few minutes or less?)
- "Long" running activities should Heartbeat
  - Use a short Heartbeat Timeout value
  - Heartbeat frequently
  - Include custom information/payload on the Heartbeat
    - For saving progress.
  - Do they understand that Heartbeats are Throttled by the SDK?
  - An activity is a unit of failure detection (through timeouts), retries and visibility. It is OK to pack multiple operations in a single activity if you are OK with specifying a single timeout for all of them together and retrying them together. It also makes troubleshooting harder as it is less clear at which point the process is having issues. (source: Max in community slack channel)
- OK but what about *really long running (months)?*
  - See excellent thread in slack
  - Heartbeats, signal-back-to workflow pattern, async completion

**What are the Input and Output sizes for Activity Payloads?**
- Is there risk of reaching the 2MB Blob Size Limit for Payloads?
  - Or the History total size limit of 50MB?
- Should they only pass references to the data, rather than the actual data?
- Should they use sticky Activity queues (also known as "Worker-specific Activities") to allow for the data to be stored locally and shared across Activities?
- Are they compressing the payloads via a Data Converter?
  - Compression is recommended by default.

**Is the Activity performing any polling?**
- What is the best practice for a polling activity?
- If polling interval is frequent, perform polling within the Activity using iteration
- If polling interval is infrequent, then perform polling by using Retry Options
- Can they use a Signal or Async Activity Completion approach instead?

**Is the Activity listening on a port or socket?**
- The listening process should be run outside the Workflow.
  - Use Signal or SignalWithStart to start the Workflow from the listening process.

**What are the Activity Timeout settings?**
- Schedule-To-Start should generally *not* be set (default is infinity), but `temporal_activity_schedule_to_start_latency` metric should be monitored. Schedule-to-start should only be used if workflow wants to take action in case worker(s) are busy or otherwise unavailable, for example when using host-specific task queues.
- Either Start-To-Close or Schedule-To-Close **must** be set.
  - Setting Start-To-Close is **strongly** recommended
    - This timer resets on each retry
  - Schedule-To-Close default is infinity
    - This timer is inclusive of all retries (i.e. it does **not** reset on each retry)
- Each Activity should be individually considered for its own optimal timeout settings
  - One does not simply use the same Timeout settings for every Activity in a WF
- Do they know Activity Timeout is enforced on the server side?
  - Timeout setting should be **greater** than the longest potential time in which the Activity would complete under normal circumstances.
  - Or in other words they should have **shorter** timeout enforced on the worker side with upstream actions that may take longer to complete, e.g. DB write, API requests. If not this will lead to duplicate actions, and other resource contention when Activity Retry kicks in.
- The 4 Types of Activity timeouts

**Do Activity Tasks run on Workers separate from the Workflow Tasks?**
- Do they require optimized compute resources or hardware? (e.g. CPU/Mem, GPUs)

**Do sequential Activities run on the same Worker (i.e. are they sticky)?**
- Are there large payloads that are used by multiple Activities that can't or shouldn't go through Temporal?

**Do they use Local Activities?**
- **We recommend using regular Activities unless your use case requires very high throughput and large Activity fan outs of very short-lived Activities.**
- How long is the Local Activity expected to run?
  - Should not run for more than a few seconds, *inclusive of retries*
- With LA, they lose the ability to rate limit & route tasks to workers
- Reference: Local Activity vs Activity
- Reference: Regular Activities vs Local Activities

**What is the Activity Retry policy?**
- Each Activity should be individually considered for its own optimal retry settings.
- Do they use the default policy or set a custom policy?
- Do they configure any specific Non-Retryable errors?
- Reference: https://docs.temporal.io/encyclopedia/detecting-activity-failures
- Reference: https://temporal.io/blog/failure-handling-in-practice

**Do they understand Activity Failure / error / exception handling?**
- If an Activity Execution fails, the error is returned to the Workflow, which decides how to handle it.
- Reference: https://docs.temporal.io/references/failures

**Would an Activity need to receive Cancellation?**
- If so, the Activity *must* Heartbeat (or be a Local Activity in Core-based SDKs only).

**Do they use too many Activities, or too few?**
- Guidance here: https://temporal.io/blog/how-many-activities-should-i-use-in-my-temporal-workflow

### Signals

**Do they use Signals?**
- If not, should they be?
  - Do they have a need to update the state of a Workflow during its execution?
- If so, what is sending the Signal?
  - Is it another Workflow or a Temporal Client in another application?

**Do they understand that Signals are...**
- Recorded in the Event History (i.e. they will be replayed when a Workflow is replayed)
- Delivered to a Workflow as part of the next scheduled Workflow Task
  - Therefore, there may be some latency in delivery, depending on the current Workflow Task completing and the next being scheduled
- Delivered in the order they are received
- A single workflow can only handle a few signals per second (<=5/sec) and flooding with signals will result in not being able to continue-as-new / eventually hitting event limits of workflow history.

**Are they checking the return value or exceptions from sending a Signal?**
- A Signal call can give errors/throw exceptions:
  - A workflow execution doesn't exist
  - A workflow execution is closed
- See Problems When Sending a Signal, and SDK-specific info, for example Java:
  - The Client can't contact the server: You'll receive a `WorkflowServiceException` on which the cause is a `StatusRuntimeException` and status of UNAVAILABLE (after some retries).
  - The Workflow does not exist: You'll receive a `WorkflowNotFoundException`.

**Are Signal handlers idempotent and deterministic?**
- It is possible (though unlikely) that a Signal could be delivered more than once (reference).
- Signal-handling code is Workflow code; therefore, it must adhere to the constraints of Workflow code (e.g. determinism)

**Is there a high rate or volume of Signals?**
- The recommended guidance is to limit signals to <=5 per second sustained for optimal workflow performance
  - The theoretical limit is tied to database latency (1/database_latency), so ~20/sec with 50ms latency
- All updates to a workflow are performed under a single lock, and workflows need resources for other operations beyond just signal processing - executing workflow tasks, activities, etc., which all require database updates,
  - so a high volume of Signals or Updates can prevent workflow progress
- Is the total *volume* of Signals a concern for exceeding the Event History size limits?
  - A single Workflow Execution is limited to 10000 Signals received in Temporal Cloud
- Does the Workflow receiving the Signal also use Continue-As-New?
  - Is there potential for the *rate* of Signals to be too fast for Continue-As-New to be successfully invoked?
    - In order for CAN to run there must be a moment (~100ms) when there are no unhandled Signals in the Workflow
      - If the workflow cannot continue-as-new then the event history size increases until a WorkflowExecutionTerminated occurs with reason: Workflow History Size/count exceeds limit
- Signals briefly lock a workflow execution, many signals to the same workflow can cause latency and limit throughput

**Do Signal handlers invoke Activities?**
- This should be avoided. Try to limit the scope of the Signal handler to updating the Workflow state. Let the Workflow code react to state changes to invoke Activities.

### Queries

**Do they use Queries?**
- If not, should they be?
  - Are they manually storing or exporting Workflow state elsewhere during execution? Why?

**Do they understand that Queries are...**
- A synchronous operation
- Available for both *running* and *completed* Workflows?
  - Note: a Worker must be running and listening on the Task Queue

**Do Query handlers perform read-only operations?**
- Queries must never mutate the state of a Workflow

### Update

**Do they use Update?**
- The Update handler function must be idempotent and deterministic
- The handler function runs as part of the Workflow code and is subject to Workflow code constraints

**Do they perform Validation on the Update request?**
- This is optional (although recommended)
  - Validation function cannot mutate the Workflow state
    - Validators have the same basic restrictions as Queries
- Updates that are rejected due to Validation are not recorded in the event history.

**Is it ok to invoke activities within the Update Handler?**
- From Maxim:
  - Beside Java, it's ok to invoke activities within the update handler. I advise Java due to how the system thread is per handler level.

**Do they use Early Return to reduce latency?**
- See Temporal Interactive Latency Options for techniques

### Workers & Task Queues

**How many Workers do they run?**
- Run at least 2 for high availability

**Do Workers register all Workflows and Activities that can be dispatched on the Task Queue?**
- All Workers listening to a given Task Queue must have identical registrations of Activities and/or Workflows

**Do any Activities run on unique Task Queues?**
- Reasons to do so:
  - Rate-limiting
  - Activities that need to run on the same worker
  - Special purpose workers, e.g. GPUs
  - Differing priority for the work - if/until priority is added as a feature

**Do they configure rate-limiting for a Worker or Task Queue?**
- Worker-side rate limiting
  - `maxConcurrentWorkflowTaskExecutionSize`, `maxConcurrentActivityExecutionSize` and `maxConcurrentLocalActivityExecutionSize` define the number of total available slots for that Worker
  - **`maxWorkerActivitiesPerSecond`**
- Server-side rate limiting
  - `maxTaskQueueActivitiesPerSecond`
    - Must set the *same* value in each Worker that connects to the TQ

**Do they require strict ordering for Tasks?**
- Task Queues **do not** have any ordering guarantees
  - For example, Tasks *across* separate WF executions may be executed in an order different than they were received.
  - However, the order of executing *within* a single WF is fully controlled by the WF logic.
  - Also, Signals for a single WF execution will always be delivered in the order they were received.

**Can multiple workflows share one Task Queue? When should multiple task queues be used?**
- You can use multiple workflows per task queue
- Reasons to use multiple queues:
  - Multiple deployment units (services).
  - Rate limiting and flow control.
  - Routing to specific hosts.
  - More info in community post from Maxim.

### Timers

**What is the duration set for a timer or sleep?**
- The shortest reliable duration is 1 second
  - Anything less than one second may not be reliable

### Schedules

**Do they use Schedules?**
- How are they creating and managing the Schedule?
  - SDK or CLI or Web UI?

**How many Schedules will they have?**
- Will many run at the same time?
  - Consider setting **Jitter** to offset execution, so they do not all run at once
- What is the potential total Actions Per Second across all Schedules in a namespace?
  - Temporal Cloud has a default limit of 10 (and can be raised to 100 with a short turnaround - a couple of business days)
    - If greater than 100, then the request to raise may take longer and should involve a discussion with Temporal engineering

**Are they using Schedules to achieve "delayed start"?**
- As of 2024-02-20, Start Delay is an experimental feature available in Go, Java and Python, and this should be considered.
- Alternatively, they should use a normal Workflow with a timer/sleep at the beginning (instead of a Schedule with a run limit of 1).
  - A normal Workflow will be cheaper for them, and easier to scale.

**Will they need to Pause and/or Backfill Schedules?**
- Will they allow Backfills to run in parallel (AllowAll overlap policy) or sequentially (BufferAll)?
  - There is currently a (undocumented) limit of 1000 on the number of executions that can be Buffered. They will need to batch or partition Backfill executions to stay under this limit.

**What is the configured Overlap Policy?**
- The default is Skip (i.e. nothing happens; the Workflow Execution is not started)

**Do executions depend on Last Completion Result?**
- If their Overlap Policy allows overlaps, ensure they understand that the last completion means the run that successfully completed when the new run was started (and there may have been other executions started and currently running)

### Cron Jobs

**Do they use Cron Jobs?**
- Why?
  - Suggest using Schedules instead

**Are they aware of Cron limitations?**
- A Cron Workflow should not call Continue As New, as the cron schedule will be dropped/lost

### Side Effects

**Do they use Side Effects?**
- If there is *any* chance the Side Effect could fail, use an Activity instead.
- Side Effects are not implemented in Core SDKs. Use local activities instead.

### Data Converter

**Do they use a custom Data Converter?**
- Why?
  - For encryption, compression, custom serialization, etc?
  - Compression is recommended
- If used for encryption, is there a way to rotate keys?
- Search Attribute values are *not* processed through a custom Data Converter.

**Are they using datetime/duration data types as input or return parameters?**
- The challenge with datetime/duration data types is that some languages like Python and Go don't know how to natively serialize them. And JSON doesn't support datetime/duration data type. That means it is up to every JSON library to determine if they implement a custom serialization for datetime/duration data types.
- If you are using Python or Go, and/or plan on using multiple languages, you will need to implement your own custom Data Converter. This will require a common format that each SDK can convert back to its native datetime/duration data type.

**What latency is added by the custom Data Converter or Payload Codec?**
- Do these functions execute in the Workflow context, and contribute to Workflow Task Execution?
  - Could they result in timeouts?

### Visibility

**Do they use Search Attributes?**
- These should be used for operational purposes only, and **not part of any business logic** in the Workflows
  - For Workflows, use Queries or store the data in external datastore
- They should not contain sensitive data, (e.g. PII, etc.) as SA values are not encoded by Data Converters or Payload Codecs
- Are they storing too much data in Search Attributes?
  - Is the data related to the execution of the Workflow?
  - Are they going to be querying this data in the UI or the CLI?
- Are they aware that Search Attribute updates are eventually consistent, i.e. there will be a delay (~1-2 seconds) before the value is updated in the Visibility data store

**Do they use Memos?**
- These are *eventually consistent*. The data may not be up-to-date when retrieved through the describe or list workflow operations.
- Reference: Memo vs Search Attributes vs Visibility Records

**Do they use any of the Visibility APIs within their app?**
- These are *eventually consistent*. The data may not be up-to-date.

### Versioning

**Do they (plan to) use Workflow Versioning (aka Patch Versioning) APIs within their app?**
- Do they need to, or can they use **Worker** Versioning instead?
  - *Don't recommend yet as it is pre-release and the API is changing*
  - Worker Versioning replaces **Task Queue** Versioning - where you would have recommended TQ Versioning in the past, suggest Worker Versioning now.
- When do they plan to remove the Versions / Patches?
  - Never let the Versions / Patches accumulate indefinitely, it will lead to difficult to maintain code.
- How long do the Workflows run for?
  - They should have a plan to remove the Version/Patches after a finite period of time, e.g. 2 weeks or 30 days.
  - Long-running Workflows need to keep patches in place until they either terminate or execute a Continue-As-New. Patches also need to be kept around if you plan on Querying them after they are closed. Patches should only be removed once the retention period has expired.
  - For short running workflows, suggest **Worker** Versioning instead

**Do they test Version changes using the Workflow Replayer?**
- WorkflowReplayer in Go, Java
- worker.runReplayHistory in TypeScript
- replay_workflow in Python

### Continue As New

**Do they use Continue As New?**
- With CAN just remember
  - Timers won't be carried on, you have to calculate the remaining time and pass it to the new CAN execution, and there, schedule the timers.
  - If Child Workflows are not started with parentClosePolicy ABANDON they will be terminated (or REQUEST_CANCEL depending on the parentClosePolicy) when the parent workflow closes
  - Ensure you wait for pending activities to complete (completed/failed..) before CAN
  - Use Workflow.isEveryHandlerFinished() to ensure signals and update handlers have finished executing before CAN

### Interceptors

Use Interceptors to change workflow and activity behavior at the worker level.
For example, if you want some code that runs before every workflow starts, put that in a WorkflowInterceptor named "execute_workflow".
Powerful, advanced, can cause confusing behavior if people forget they have interceptors enabled.
- Blog that's pretty good
- Java Workflow Interceptor docs

See Mike's Github Project - https://github.com/temporalio/temporal-interceptor-seed

### Sessions/Worker-Specific Task Queues

Sessions are only available only in Go
- Note that when you use sessions, if the worker process dies, unless all the session activities have been processed, retry will call all of the session related activities again.

Worker Specific Task Queues available in every SDK
- Use these to task Activities to specific workers

### Storage Optimization (Long Running Workflows)

See Cost Optimization - Storage, and in particular the section on Continue As New.

## Appendix

### 1. Best Practices Checklist

**Workflows**
- Do they understand Workflow Determinism requirements?
- Do they understand the Event History?
- Do they set Workflow Id to a meaningful business identifier (or not)?
- Do they explicitly set any Workflow Timeout options?
- Do they understand Workflow Failure / error / exception handling?
- Do they set a Workflow Retry policy?

**Child Workflows**
- Do they use Child Workflows?
- How many Child WFs are being started by a Parent?
- Do the Parent and Child WF need to share state?
- Does the Parent need to wait on the Child Workflow result?

**Activities**
- Do they understand Activity Idempotency as a best practice?
- Are Activities short-term or long-running?
- What are the Input and Output sizes for Activity Payloads?
- Is the Activity performing any polling?
- Is the Activity listening on a port or socket?
- What are the Activity Timeout settings?
- Do Activity Tasks run on Workers separate from the Workflow Tasks?
- Do sequential Activities run on the same Worker (i.e. are they sticky)?
- Do they use Local Activities?
- What is the Activity Retry policy?
- Do they understand Activity Failure / error / exception handling?
- Would an Activity need to receive Cancellation?
- Do they use too many Activities, or too few?

**Signals**
- Do they use Signals?
- Do they understand that Signals are...
- Are Signal handlers idempotent and deterministic?
- Is there a high rate or volume of Signals?
- Do Signal handlers invoke Activities?

**Queries**
- Do they use Queries?
- Do they understand that Queries are...
- Do Query handlers perform read-only operations?

**Update**
- Do they use Update?
- Do they perform Validation on the Update request?
- Is it ok to invoke activities within the Update Handler?

**Workers & Task Queues**
- How many Workers do they run?
- Do Workers register all Workflows and Activities that can be dispatched on the Task Queue?
- Do any Activities run on unique Task Queues?
- Do they configure rate-limiting for a Worker or Task Queue?
- Do they require strict ordering for Tasks?
- Can multiple workflows share one Task Queue? When should multiple task queues be used?

**Timers**
- What is the duration set for a timer or sleep?

**Schedules**
- Do they use Schedules?
- How many Schedules will they have?
- Are they using Schedules to achieve "delayed start"?
- Will they need to Pause and/or Backfill Schedules?
- What is the configured Overlap Policy?
- Do executions depend on Last Completion Result?

**Cron Jobs**
- Do they use Cron Jobs?
- Are they aware of Cron limitations?

**Side Effects**
- Do they use Side Effects?

**Data Converter**
- Do they use a custom Data Converter?
- Are they using datetime/duration data types as input or return parameters?
- What latency is added by the custom Data Converter or Payload Codec?

**Visibility**
- Do they use Search Attributes?
- Do they use Memos?
- Do they use any of the Visibility APIs within their app?

**Versioning**
- Do they (plan to) use Workflow Versioning (aka Patch Versioning) APIs within their app?
- Do they test Version changes using the Workflow Replayer?

### 2. Useful Links

- SDK Features Matrix
- Temporal 102 deck, covers a lot of topics, with diagrams that are discussed above
- Temporal Python Troubleshooting Guide
- Notes for Code Reviews - the Code Review companion guide
