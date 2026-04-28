---
name: design-review
description: Perform a Temporal workflow design review against best practices. Analyzes all code in the current working directory for adherence to design best practices. Optionally includes cost optimization analysis when explicitly requested.
---

# Temporal Design Review

You are performing a design review of a Temporal workflow or application.

## Reference Documents

- **SA Workflow Design Best Practices**: `.claude/scaffold/design-guide.md`
- **Workflow Cost Optimization Strategies**: `.claude/scaffold/cost-optimization.md`

## Instructions

Use the SA Workflow Design Best Practices document to perform the design review. Read it with the Read tool before beginning your analysis.

### Scope

Analyze all code in the current working directory. Use Glob and Read to discover and read all relevant source files in the project. Determine where best practices are and are not being followed.

### Cost Optimization

If cost optimization analysis is **explicitly requested** by the user, use the Workflow Cost Optimization Strategies document to analyze cost optimization options. If it is **NOT explicitly requested**, do not include cost optimization advice or strategies.

### Clarifying Questions

If something is unclear in the design or code, ask clarifying questions.

### Alternative Design Recommendations

If another design would solve the business problem better, recommend that design in a separate section titled "## Alternative Design Recommendation".

### Diagramming

When the review benefits from a diagram, render an ASCII or Mermaid diagram inline. Do not invoke the /diagram skill (not assumed installed).

## Output Structure

Structure your review as follows:

1. **Overview** — Brief summary of the design/code being reviewed, with an ASCII or Mermaid diagram of the current design
2. **Best Practices Followed** — What the design gets right
3. **Best Practices Not Followed** — Where the design deviates, with specific recommendations
4. **Clarifying Questions** (if any)
5. **Alternative Design Recommendation** (if applicable) — Include an ASCII or Mermaid diagram of the recommended design
6. **Cost Optimization Analysis** (only if explicitly requested)
