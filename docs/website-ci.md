# Website verification and Pages workflow

The repository now has one reusable local verification command and two workflow
definitions. No GitHub runner, Pages setting, DNS record, or deployment has been
created or changed by adding them. The hosted workflows have not yet been run.

## Run the complete gate locally

```sh
python3 scripts/verify-website.py
```

Prerequisites are the existing full Slug installation, SLUG_HOME set to its
absolute path, Node for the client tests, and Python 3. The script only invokes
$SLUG_HOME/target/release/slug. It does not fall back to PATH, download, build,
install, or stage any Slug/runtime/native component.

The gate runs all Slug and browser-client tests, checks/builds production and
example-host subpath sites in owned temporary output, verifies every rendered
artifact, and compares repeated hashes. It proves check is non-writing, rejects
symlink/hard-link artifacts, and exercises expected failures for a broken source
link and a broken rendered link. Temporary projects are removed by the script.
It then builds and rechecks website/dist, requiring its bytes to match the verified
production artifact. The final artifact is produced only after those gates pass.
Run one verifier/build writer at a time.

Run without -O or PYTHONOPTIMIZE: artifact checks use Python assertions. The
entrypoint rejects optimized Python rather than reporting skipped checks as
success, and explicitly enables child-process assertions. Errors stop the gate
and propagate a nonzero exit. The current canonical target is ssg.sluglang.org;
preview checks use the separate example.com/ssg config.

## Browser-client CI

.github/workflows/client.yml runs the eight client DOM/event tests on pushes and
pull requests using a disposable GitHub-hosted runner. It uses Node 22 and does
not have or install Slug. It is a client check, not a substitute for the full
Slug/site gate. Tokens have contents-read access and checkout credentials are
not persisted.

## Full website workflow

.github/workflows/website.yml is manual (workflow_dispatch) and restricted to
master. Its deploy boolean defaults to false. The prepared path uses an existing
approved installation on a trusted POSIX self-hosted runner with the slug-full
label. It requires a current Actions runner compatible with Node 24-based actions,
plus existing Python and Node commands on the runner's PATH.

An operator must first choose/provision that runner and set the repository variable
SLUG_HOME to its approved installation's absolute path. The workflow does not
register a runner, change its service environment, or install software. No pull
request code is scheduled on that self-hosted runner. The runtime choice is
still pending user selection; this is the ready existing-installation path.

The build job runs the full verifier and saves verified-website as an inspectable
artifact for seven days. Only website/dist is uploaded, including its .ssg-output
ownership marker; no installation, checkout credentials, or source tree is included.
No Pages access is needed for a deploy=false verification run.

If deploy=true is explicitly selected, a separate GitHub-hosted Linux job downloads
the current run's verified artifact with digest mismatch set to error, rechecks its
contents, reads configured Pages metadata, requires its hostname/root path to
match ssg.sluglang.org, and packages the Pages artifact. This
keeps GNU-tar packaging off the self-hosted macOS/Linux build machine. The deploy
job depends on successful packaging, uses the github-pages environment, and alone
receives Pages-write/OIDC permissions. Configure environment review/branch rules
before enabling production publication. Concurrent website runs are serialized.

All directly used actions are pinned to full commit SHAs resolved from the official
action repositories. See [GitHub's Pages workflow contract](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)
and [workflow security guidance](https://docs.github.com/en/actions/reference/security/secure-use).

## Activation still required

- Choose the CI runtime approach. No upstream Slug releases were returned by the
  release API during preparation, so no binary URL/version was assumed. A hosted
  runtime setup needs an explicitly approved pinned distribution or source build.
- For the prepared existing-runtime route, register a trusted runner with slug-full
  and configure the non-secret SLUG_HOME repository variable.
- Commit/push the reviewed workflow/source changes when requested, then run manual
  verification from master with deploy=false and inspect its uploaded artifact.
- Resolve private-repository Pages eligibility and configure Pages, the custom
  domain, DNS, and deployment environment as described in [hosting setup](github-pages.md).
- Only then explicitly dispatch deploy=true for a reviewed artifact.

The normal source-only browser check and the complete local verifier are available
now. YAML parsing, dependency/permission/trigger/pin checks, and local positive/
negative verification passed. GitHub execution, actionlint (not installed locally),
runner activation, and hosting deployment remain unverified/unperformed.
