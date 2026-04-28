"""
Placeholder dynamic scenarios workflow for {{display_name}}.

The wizard rewrites or removes this file in Phase 4 based on the
scenarios the architect chose. Banking reference:
workflows/python/src/banking_workflows/account_transfer_workflow_scenarios.py
"""
from datetime import timedelta
from temporalio import workflow
from temporalio.common import RetryPolicy

with workflow.unsafe.imports_passed_through():
    from .activities import GenericActivities
    from .shared_objects import WorkflowInput, WorkflowOutput, WorkflowStatus


@workflow.defn(dynamic=True)
class GenericWorkflowScenarios:
    """Routes to scenario-specific behavior based on workflow type name.

    `dynamic=True` registers this class as the catch-all handler for any
    workflow type name that doesn't match a statically-registered class
    (e.g., GenericWorkflow). Scenario routing below is case-sensitive and
    intentionally narrow; unknown scenario names raise ValueError so a
    typo in the caller surfaces as a failed workflow rather than silent
    misrouting.
    """

    def __init__(self) -> None:
        self._status = WorkflowStatus(step="pending")

    @workflow.run
    async def run(self, args: list) -> WorkflowOutput:
        self._status = WorkflowStatus(step="running")
        scenario = workflow.info().workflow_type
        input = WorkflowInput.model_validate(args[0]) if args else WorkflowInput(payload={})

        if scenario == "happy-path":
            return await self._happy_path(input)
        if scenario == "transient-failure":
            return await self._transient_failure(input)
        if scenario == "business-rejection":
            return await self._business_rejection(input)

        raise ValueError(f"Unknown scenario: {scenario}")

    async def _happy_path(self, input: WorkflowInput) -> WorkflowOutput:
        self._status = WorkflowStatus(step="running", progress=0.5)
        await workflow.execute_activity(
            GenericActivities.do_step,
            input.payload,
            start_to_close_timeout=timedelta(seconds=10),
        )
        self._status = WorkflowStatus(step="done", progress=1.0)
        return WorkflowOutput(result={"ok": True})

    async def _transient_failure(self, input: WorkflowInput) -> WorkflowOutput:
        self._status = WorkflowStatus(step="running", progress=0.5)
        await workflow.execute_activity(
            GenericActivities.do_step,
            input.payload,
            start_to_close_timeout=timedelta(seconds=10),
            retry_policy=RetryPolicy(maximum_attempts=5),
        )
        self._status = WorkflowStatus(step="done", progress=1.0)
        return WorkflowOutput(result={"ok": True})

    async def _business_rejection(self, input: WorkflowInput) -> WorkflowOutput:
        self._status = WorkflowStatus(step="rejected")
        # Wizard fills in a real saga compensation here.
        return WorkflowOutput(result={"rejected": True})

    @workflow.query
    def status(self) -> WorkflowStatus:
        return self._status
