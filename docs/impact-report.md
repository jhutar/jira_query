# Impact Report ("cool things we did")

How to regenerate the short impact/brag list (year to date or custom time
range). Output is 10 bullets meant to show off completed work to a wider
audience.

## Steps

1. **Get resolved work** (default: rolling 12 months, ends today):

   ```shell
   uv run impact-report.py > /tmp/impact-report.md
   ```

   For a custom time range:

   ```shell
   uv run impact-report.py --start <start-date> --end <end-date> > /tmp/impact-report.md
   ```

   Sources covered (no PR enrichment, no comments in output):

   * KONFLUX project, Performance component, any assignee
   * SRVKP project, Performance component, any assignee
   * LWLP project, reported or assigned by the current user

   Only issues with a resolution date inside the time range are included.

2. **Summarize with an AI agent.** Feed the report file to the agent and use
   this prompt (adjust time range wording):

   > You are writing a short impact summary ("hey, we did this cool thing")
   > for a manager-level audience.
   > Read /tmp/impact-report.md (issues resolved in the last 12 months).
   >
   > Produce exactly 10 bullets, max 2 sentences each, no filler words.
   >
   > Rules:
   > - Full output is large; read it in chunks.
   > - Group issues by their epic (the `epic:KEY` marker) first, then by
   >   free-form similarity of topics, to merge related work into one bullet.
   > - Prioritize groups with the most issues or the biggest impact
   >   (story points, issue type).
   > - Each bullet states the achievement in plain language, then lists 1-3
   >   ticket links in brackets at the end, e.g.
   >   `... shipped X and Y ([KONFLUX-123](url), [SRVKP-456](url))`.
   > - Do not include ticket keys anywhere else in the bullet text.

3. **Review and adjust.** Verify ticket links and claims against the raw
   report before using the output. Save the result (e.g. as
   `docs/impact-reports/<year>-<month>.md`) so past summaries are diffable.
