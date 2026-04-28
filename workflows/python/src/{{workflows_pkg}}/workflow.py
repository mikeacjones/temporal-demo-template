"""
Placeholder workflow for {{display_name}}.

This file is replaced by the wizard in Phase 4. The structure here mirrors
the patterns used in banking-app-temporal-demo so that the wizard's output
is consistent with the reference. See:
- /Users/mjones/Source/banking-app-temporal-demo/workflows/python/src/banking_workflows/account_transfer_workflow.py
"""
from datetime import timedelta
from temporalio import workflow

with workflow.unsafe.imports_passed_through():
    from .activities import GenericActivities
    from .shared_objects import WorkflowInput, WorkflowOutput, WorkflowStatus


@workflow.defn(name="GenericWorkflow")
class GenericWorkflow:
    """Placeholder workflow — replaced by wizard."""

    def __init__(self) -> None:
        self._status = WorkflowStatus(step="pending")

    @workflow.run
    async def run(self, input: WorkflowInput) -> WorkflowOutput:
        self._status = WorkflowStatus(step="step_one", progress=0.5)
        # step:step_one
        # TODO(wizard Phase 4): replace input.payload with a typed domain
        # input. The wizard rewrites both this file and shared_objects.py.
        await workflow.execute_activity(
            GenericActivities.do_step,
            input.payload,
            start_to_close_timeout=timedelta(seconds=10),
        )
        # /step:step_one
        self._status = WorkflowStatus(step="done", progress=1.0)
        return WorkflowOutput(result={"ok": True})

    @workflow.query
    def status(self) -> WorkflowStatus:
        return self._status
