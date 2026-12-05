# CLI Reference

Install with Python 3.10+:

~~~bash
python -m pip install .
~~~

## list

~~~bash
cheeku-infinity list
cheeku-infinity list --kind skill
cheeku-infinity list --kind tool
cheeku-infinity list --kind application
cheeku-infinity list --domain research
cheeku-infinity list --json
~~~

Lists internal first-party workspaces only.

## info

~~~bash
cheeku-infinity info forgeflow
~~~

Displays a workspace's type, purpose, internal path and implementation status.

## open

~~~bash
cheeku-infinity open forgeflow
~~~

Prints the selected workspace's own README. It does not open an external repository.

## doctor

~~~bash
cheeku-infinity doctor
~~~

Checks that all registry paths and workspace README files exist.

The previous clone, update, status and upstream-audit commands were removed as part of the first-party transition.
