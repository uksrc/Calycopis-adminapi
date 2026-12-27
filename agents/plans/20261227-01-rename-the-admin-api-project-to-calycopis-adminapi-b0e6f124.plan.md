<!-- b0e6f124-0a8c-4826-aec4-4711b5a21941 -->
---
todos:
  - id: "schema"
    content: "Rename the schema files and replace the Cecrops component prefix with Admin"
    status: completed
  - id: "codegen"
    content: "Rename the Maven artifacts, Python distribution and module, and Java packages"
    status: completed
  - id: "wrappers-tests"
    content: "Update the Python wrappers and the schema and client tests for the new names"
    status: completed
  - id: "build-config"
    content: "Rename the version variables, config keys, temp paths and build scripts"
    status: completed
  - id: "ci"
    content: "Update the CI repo condition, artifact names and publish variable"
    status: completed
  - id: "docs"
    content: "Update the README, AGENTS.md, rule note and live project links"
    status: completed
  - id: "verify"
    content: "Build the schema and packages, run the tests and check for stale live references"
    status: completed
  - id: "deliver"
    content: "Commit, open the pull request and publish the renamed packages"
    status: pending
isProject: false
---
# Plan: Rename the admin API project to Calycopis-adminapi

Date: 2026-12-27
Scope: `Calycopis-adminapi` — the schema, generated Java and Python packages, Python wrappers, tests, build scripts, configuration, CI and live documentation. No admin API operation, field, media type or behaviour changes; the broker update is a separate follow-up plan.
Branch: `20261227-zrq-adminapi-rename`.

## Goal

Remove the remaining `cecrops` names from the project so that the repository, schema, generated packages, build variables and CI all use `Calycopis-adminapi`.

Success means:

 * the schema entry point is `schema/v1.0/calycopis-adminapi.yaml` and its shared components are in `schema/v1.0/adminapi-components.yaml`;
 * schema component and generated model names use the `Admin` prefix, for example `AdminProblemDetails`, `AdminUpdate` and `AdminComputePool`, keeping them distinct from the `Ivoa*` names imported from `Calycopis-openapi`;
 * the combined schema is `/tmp/calycopis-adminapi-1.0.0.yaml`;
 * the Maven artifacts are `net.ivoa.calycopis:calycopis-adminapi-spring` and `net.ivoa.calycopis:calycopis-adminapi-client`, and the Java packages are under `net.ivoa.calycopis.adminapi.spring` and `net.ivoa.calycopis.adminapi.client`;
 * the Python distribution is `calycopis-adminapi-client`, the import package is `calycopis_adminapi_client` and the hand-written wrapper class is `AdminClient`;
 * `config.yaml` uses an `adminapi` section and the build exports `CALYCOPIS_ADMINAPI_*` variables;
 * the CI workflow gates publishing on `uksrc/Calycopis-adminapi` and `vars.CALYCOPIS_ADMINAPI_PUBLISH`;
 * the thirteen paths, twenty-nine operations, field names, media types, `kind` values and response semantics are unchanged;
 * the schema and client tests pass from a clean checkout;
 * no live file contains `cecrops` or `Cecrops`; the historical references under `agents/plans/` and the broker's `CECROPS_CODE`, `CECROPS_REPO` and `CECROPS_HOME` variables are untouched.

## Context

 * The GitHub project was renamed from `uksrc/Calycopis-cecrops` to `uksrc/Calycopis-adminapi` on 2026-12-27. The fork and the local clone were recreated from the renamed project. The local clone is at `/Calycopis/Calycopis-adminapi`, and the container's `CECROPS_CODE` environment variable was deliberately left with its old name and now points at the new path.
 * The clone's `main` is at commit `0d10f85`, the merge of PR #5.
 * The admin API is specific to the Calycopis-broker implementation. It is not part of the IVOA ExecutionBroker standard; `Calycopis-openapi` is the public standard and is not changed by this plan.
 * The current schema has thirteen paths and twenty-nine operations. Its component and model names use the `Cecrops` prefix to keep them distinct from the `Ivoa*` models imported from `Calycopis-openapi`; the replacement prefix is `Admin`.
 * The broker is the only consumer of these generated packages. Its update is a separate follow-up plan, `20261227-01-update-broker-for-the-calycopis-adminapi-packages-66d652b6.plan.md` in the `Calycopis-broker` repository.
 * Renaming the repository disabled publishing: `.github/workflows/build-packages.yml` still checks `github.repository == 'uksrc/Calycopis-cecrops'` and `vars.CALYCOPIS_CECROPS_PUBLISH`.
 * Historical references in `agents/plans/` record the old name and stay unchanged. The broker's `CECROPS_CODE`, `CECROPS_REPO` and `CECROPS_HOME` variable names are retained by request.

## Names

| Item | Before | After |
|---|---|---|
| GitHub project | `uksrc/Calycopis-cecrops` | `uksrc/Calycopis-adminapi` |
| Schema entry point | `schema/v1.0/calycopis-cecrops.yaml` | `schema/v1.0/calycopis-adminapi.yaml` |
| Schema components | `schema/v1.0/cecrops-components.yaml` | `schema/v1.0/adminapi-components.yaml` |
| Combined schema | `calycopis-cecrops-<version>.yaml` | `calycopis-adminapi-<version>.yaml` |
| Schema/model prefix | `Cecrops*` | `Admin*` |
| Maven Spring artifact | `net.ivoa.calycopis:calycopis-cecrops-spring` | `net.ivoa.calycopis:calycopis-adminapi-spring` |
| Maven client artifact | `net.ivoa.calycopis:calycopis-cecrops-client` | `net.ivoa.calycopis:calycopis-adminapi-client` |
| Python generator artifact | `calycopis-cecrops-python-client` | `calycopis-adminapi-python-client` |
| Python distribution | `calycopis-cecrops-client` | `calycopis-adminapi-client` |
| Python module | `calycopis_cecrops_client` | `calycopis_adminapi_client` |
| Java Spring packages | `net.ivoa.calycopis.cecrops.spring.*` | `net.ivoa.calycopis.adminapi.spring.*` |
| Java client packages | `net.ivoa.calycopis.cecrops.client.*` | `net.ivoa.calycopis.adminapi.client.*` |
| Python wrapper class | `CecropsAdminClient` | `AdminClient` |
| `config.yaml` section | `openapi` | `adminapi` |
| Build variables | `CALYCOPIS_CECROPS_*` | `CALYCOPIS_ADMINAPI_*` |
| Publish switch | `CALYCOPIS_CECROPS_PUBLISH` | `CALYCOPIS_ADMINAPI_PUBLISH` |
| Maven temp directories | `.calycopis-cecrops-*` | `.calycopis-adminapi-*` |

The Maven groupId `net.ivoa.calycopis` and the package versions (`1.0.0` schema, `1.0.0.dev0` Python, `1.0.0-SNAPSHOT` Java) stay unchanged. The new coordinates are published at those versions.

## Changes

### Schema

 * Rename the two schema files, then replace every `Cecrops` component name with `Admin` in both files, including every `$ref` and discriminator mapping.
 * This renames `CecropsProblemDetails`, `CecropsUpdate`, the pool, allocation, identity and policy schemas and their create and update variants. The API title stays `Calycopis admin web-service API`.
 * `CecropsAdminIdentity` becomes `AdminIdentity`, not `AdminAdminIdentity`, to avoid duplicating the prefix. This is the only component renamed beyond the plain prefix substitution.
 * Do not change paths, operation ids, parameters, field names, media types, status codes, `kind` values or response semantics. Changing a schema component name changes generated identifiers, not the JSON payloads.

### Generated packages

 * `codegen/java/spring/pom.xml` — artifactId `calycopis-adminapi-spring`, `calycopis.spring.package` `net.ivoa.calycopis.adminapi.spring`.
 * `codegen/java/client/pom.xml` — artifactId `calycopis-adminapi-client`, `calycopis.client.package` `net.ivoa.calycopis.adminapi.client`.
 * `codegen/python/client/pom.xml` — artifactId `calycopis-adminapi-python-client`, `calycopis.project.name` `calycopis-adminapi-client`, `calycopis.package.name` `calycopis_adminapi_client`.
 * Generated output under `*/target/` is not committed.

### Wrappers, tests and rules

 * `codegen/python/client/wrappers/admin_client.py` — import from `calycopis_adminapi_client`, rename `CecropsAdminClient` to `AdminClient`, and use the `Admin*` model names in imports, type hints and docstrings.
 * `codegen/python/client/wrappers/__init__.py` — export `AdminClient`.
 * `tests/python/test_client.py` — use the new module, wrapper and model names.
 * `tests/schema/test_schema.py` — use `calycopis-adminapi-1.0.0.yaml` and the renamed component names; the path and operation inventory is unchanged.
 * `agents/rules/plan-documents.mdc` — its local note names the first plan as the Cecrops admin OpenAPI plan; reword it to refer to the admin API plan without the old codename.

### Build and configuration

 * `config.yaml` — rename the `openapi` section to `adminapi`.
 * `bin/versions.sh` — read `.adminapi.*`; rename the exported variables to `CALYCOPIS_ADMINAPI_SCHEMA_VERSION`, `CALYCOPIS_ADMINAPI_SCHEMA_PATH`, `CALYCOPIS_ADMINAPI_SPRING_VERSION`, `CALYCOPIS_ADMINAPI_PYTHON_VERSION` and `CALYCOPIS_ADMINAPI_SCHEMA_FILE`; the combined file becomes `calycopis-adminapi-<version>.yaml`; update the `GITHUB_ENV` writes.
 * `bin/buildschema.sh` — input `calycopis-adminapi.yaml` and the renamed variables.
 * `bin/buildjavaspring.sh`, `bin/buildjavaclient.sh`, `bin/buildpythonclient.sh` — variable names, the wrapper target directory `target/calycopis_adminapi_client/wrappers`, and the wheel and install paths.
 * `bin/maven-home.sh` — directories `.calycopis-adminapi-write-test` and `calycopis-adminapi-maven-home`.

### CI

 * `.github/workflows/build-packages.yml` — change all five `github.repository` conditions to `uksrc/Calycopis-adminapi`; change the publish gate to `vars.CALYCOPIS_ADMINAPI_PUBLISH`; update the variable references, combined schema name, uploaded artifact names, wheel path and jar paths.
 * Maintainer prerequisite: create the Actions variable `CALYCOPIS_ADMINAPI_PUBLISH=true` in the `uksrc/Calycopis-adminapi` repository (or its organization scope), and remove the old `CALYCOPIS_CECROPS_PUBLISH` once the new workflow is on `main`. Publishing is skipped while the new variable is absent.
 * Publishing remains limited to pushes to `main` in the uksrc repository; forks do not publish. Merging the rename publishes the new packages.

### Documentation

 * `README.md` and `AGENTS.md` — update the project name, structure, schema file names, prefix, artifact coordinates, Python package, build variables, CI repository condition and live links, including the issue links that now live in the renamed repository.
 * Update the `AIMetrics` blocks of modified files and the copyright year per the repository rules. Plan documents keep no licence header.
 * Leave the historical references under `agents/plans/` unchanged, and leave `CECROPS_CODE`, `CECROPS_REPO` and `CECROPS_HOME` alone in the broker project.

## Verification

From a clean checkout with the Isobeon submodule:

```bash
pip install -r isobeon/requirements.txt
pip install -r requirements-dev.txt
source bin/versions.sh config.yaml
bin/buildschema.sh
python -m unittest discover -s tests/schema -v
bin/buildjavaspring.sh
bin/buildjavaclient.sh
bin/buildpythonclient.sh
pip install codegen/python/client/target/dist/calycopis_adminapi_client-*.whl
python -m unittest discover -s tests/python -v
```

 * Confirm the built jars are `calycopis-adminapi-spring` and `calycopis-adminapi-client`, the wheel is `calycopis-adminapi-client`, and the import package is `calycopis_adminapi_client`.
 * Confirm the schema still has thirteen paths and twenty-nine operations, with the same paths, methods, parameters, fields and `kind` values; only names changed.
 * Search the tree, excluding `.git`, generated `target` directories and the historical `agents/plans/` files, for `cecrops`; no live reference should remain.
 * After merge, confirm the workflow publishes the new packages from `uksrc/Calycopis-adminapi` to the Nexus repositories.

## Out of scope

 * The broker update: see `20261227-01-update-broker-for-the-calycopis-adminapi-packages-66d652b6.plan.md` in `Calycopis-broker`.
 * The public `Calycopis-openapi` schema and packages, the IVOA standard work, and the demo.
 * Historical plans, and the `CECROPS_CODE`, `CECROPS_REPO` and `CECROPS_HOME` variables.

## Status

status: implemented
details: Merged as [PR #6](https://github.com/uksrc/Calycopis-adminapi/pull/6) in merge commit [`6a7fb71`](https://github.com/uksrc/Calycopis-adminapi/commit/6a7fb7155ffd0c64c95644e9ce7c840c8a469a7a); implementation commit [`c0f9a46`](https://github.com/uksrc/Calycopis-adminapi/commit/c0f9a46947e2bb91e93b1c3b4cf5d1c9a3a03c53) and status commit [`5e35759`](https://github.com/uksrc/Calycopis-adminapi/commit/5e3575928e2a3d22a0445994438911d4bd42a80a). The CI publish re-run published the Spring server stubs, Java client and Python wheel to the UKSRC Nexus. No plan items remain open; the broker update is the follow-up plan.

## AIMetrics

```text
AIMetrics: [
    {
    "timestamp": "2026-12-27T05:53:38",
    "name": "@deepseek-ai/dsh",
    "version": "0.2.2-rc.5",
    "model": "deepseek-flash",
    "contribution": {
      "value": 100,
      "units": "%"
      }
    },
    {
    "timestamp": "2026-12-27T06:04:29",
    "name": "@deepseek-ai/dsh",
    "version": "0.2.2-rc.5",
    "model": "deepseek-flash",
    "contribution": {
      "value": 2,
      "units": "%"
      }
    },
    {
    "timestamp": "2026-12-27T06:12:46",
    "name": "@deepseek-ai/dsh",
    "version": "0.2.2-rc.5",
    "model": "deepseek-flash",
    "contribution": {
      "value": 8,
      "units": "%"
      }
    },
    {
    "timestamp": "2026-12-27T06:19:28",
    "name": "@deepseek-ai/dsh",
    "version": "0.2.2-rc.5",
    "model": "deepseek-flash",
    "contribution": {
      "value": 4,
      "units": "%"
      }
    },
    {
    "timestamp": "2026-12-27T06:46:25",
    "name": "@deepseek-ai/dsh",
    "version": "0.2.2-rc.5",
    "model": "deepseek-flash",
    "contribution": {
      "value": 3,
      "units": "%"
      }
    }
  ]
```
