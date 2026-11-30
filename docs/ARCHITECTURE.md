# Architecture

## Current architecture

CHEEKU INFINITY has two intentionally separate tracks. They share the repository and its development standards, but the original-project workspace does not depend on cloning or importing the upstream projects in the reference catalogue.

### 1. Reference catalogue and source manager

1. Catalogue: project IDs, names, upstream URLs, default branches, types and setup notes.
2. CLI: list, filter, inspect, clone, update, status, audit and doctor commands.
3. Local source area: requested upstream repositories are cloned into `sources/<id>/` and retain their own Git history.
4. Safety boundary: updates validate the expected Git remote and branch, reject dirty working trees, and use fast-forward-only pulls.

### 2. Original project workspace

1. Project index: `projects/README.md` describes the 16 original project briefs.
2. Project specifications: each `projects/<project-id>/README.md` defines purpose, scope, ownership, current status and milestones.
3. Independent implementation: source code, tests, documentation and release metadata are added project by project.
4. Verification: a project is not described as implemented or production-ready until its behavior is tested and documented.

The workspace entries are specifications/scaffolds. They are not copies of their similarly categorized upstream projects and are not yet a unified runtime.

## Data flow

~~~text
                     CHEEKU INFINITY
                            |
             +--------------+--------------+
             |                             |
      Reference catalogue          Original workspace
             |                             |
       Python CLI                    Project index
             |                             |
       Git source manager          Project specifications
             |                             |
       sources/<id>/               projects/<id>/
             |                             |
       Upstream-owned code          Independently authored
       and Git history               code and tests
~~~

The CLI does not proxy, rewrite or merge upstream repositories. It does not start services, execute install scripts or grant agent permissions. The original workspace does not gain rights to upstream code, trademarks, branding or assets merely because a related project appears in the catalogue.

## Future integration design

Any future shared tooling or adapters should be opt-in and use explicit configuration, least-privilege credentials, process isolation, inspectable logs, cancellation and confirmation for destructive actions. A catalogue entry or project specification does not mean that an integration is implemented.
