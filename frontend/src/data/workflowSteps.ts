import type { Step } from "../types";

/**
 * Drives the WorkflowDiagram. The wizard rewrites this array in Phase 4
 * with the activities from the chosen workflow.
 */
export const workflowSteps: Step[] = [
  { key: "step_one", label: "Step One", service: "Worker", icon: "▶" },
  { key: "done", label: "Done", service: "Workflow", icon: "✓" },
];
