#!/usr/bin/env python
# -*- coding: UTF-8 -*-
"""Generate flat list of resolved issues for the impact ("cool things we did") report.

Sources: KONFLUX + Performance component, SRVKP + Performance component
(any assignee), LWLP reported or assigned by the current user.
"""

import argparse
import datetime
import logging
import os
import sys

sys.path.insert(0, os.path.join(os.path.abspath(os.path.dirname(__file__)), "src"))

from jira_cli.cli import TemplateRenderer, convert_issue_adf_to_md
from jira_cli.context import (
    _create_jira_client as JiraClient,
    load_server_config,
    get_default_config_path,
    JiraQueryError,
)
from jira_cli.report.time_range import format_jql_date, parse_explicit_dates

# Base JQL per source; resolved-date window is appended in build_jql().
SOURCES = [
    'project = KONFLUX AND component = "Performance"',
    'project = SRVKP AND component = "Performance"',
    "project = LWLP AND (assignee = currentUser() OR reporter = currentUser())",
]


def build_jql(source, start, end):
    """Return JQL for one source, limited to issues resolved in [start, end]."""
    return f"{source} AND resolved >= '{start}' AND resolved <= '{end}'"


def main():
    parser = argparse.ArgumentParser(
        description=(
            "Generate flat list of resolved issues from KONFLUX/SRKP Performance "
            "and personal LWLP work for AI impact summarization."
        ),
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "--start",
        default=None,
        help="Start date in YYYY-MM-DD format (requires --end; default: 12 months ago)",
    )
    parser.add_argument(
        "--end",
        default=None,
        help="End date in YYYY-MM-DD format (requires --start; default: today)",
    )
    parser.add_argument(
        "--template",
        default="templates/impact-list.md.j2",
        help="Path to Jinja2 template for rendering",
    )

    args = parser.parse_args()

    if args.start and not args.end:
        parser.error("--start requires --end")
    if args.end and not args.start:
        parser.error("--end requires --start")

    if args.start:
        start_date, end_date = parse_explicit_dates(args.start, args.end)
    else:
        # Rolling 12 months
        end_date = datetime.date.today()
        start_date = end_date - datetime.timedelta(days=365)

    start = format_jql_date(start_date)
    end = format_jql_date(end_date)

    if not os.path.exists(args.template):
        print(
            f"Error: Template not found at {args.template}.",
            file=sys.stderr,
        )
        sys.exit(1)

    logging.basicConfig(
        level=logging.WARNING,
        format="%(levelname)s %(message)s",
        stream=sys.stderr,
    )

    try:
        server_conf = load_server_config(get_default_config_path())
    except JiraQueryError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    jira = JiraClient(
        server_conf["url"],
        server_conf["auth"]["basic_auth"]["username"],
        server_conf["auth"]["basic_auth"]["token"],
    )
    renderer = TemplateRenderer(args.template)

    issues = []
    for source in SOURCES:
        jql = build_jql(source, start, end)
        try:
            found = list(jira.search_issues(jql, maxResults=False))
        except Exception as e:
            logging.getLogger("jira_cli").error("Query failed for '%s': %s", source, e)
            continue
        issues.extend(found)

    for issue in issues:
        convert_issue_adf_to_md(issue)

    output = [f"# Resolved issues {start}..{end}"]
    output.append(renderer.render({"issues": issues}))
    print("\n".join(output))


if __name__ == "__main__":
    main()
