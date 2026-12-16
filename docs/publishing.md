# Publishing paveljee/dryscala

This is the upstream maintainer's guide. A contributor needs only the [development instructions](../CONTRIBUTING.md). The two administration commands use your GitHub CLI login. They do not store credentials or create a personal access token in the repository.

## Updating the existing repository

For a supplied full release TGZ, skip initial setup and [apply the update](#next-update-from-a-supplied-package). The version in the command must match your downloaded file. Review the source diff and the benchmark evidence before merging. The first-time setup below records the original 1.0.0 launch.

## First public release

Start in an empty working directory. Use a current Git, GitHub CLI, Bash and Python 3.9 or later. On macOS, Homebrew users can install the developer tools with `brew install git gh python mise`. For Native, install Xcode Command Line Tools with `xcode-select --install` if needed. Linux Native builds need Clang, a linker and development headers. A standalone Scala CLI works in place of mise.

1. **Unpack and inspect.** Use the complete source TGZ, not the drop-in. The public version starts at 1.0.0 because this is the first release of the DryScala interface.

   ```bash
   tar -xzf ~/Downloads/dryscala-1.0.0.tgz
   cd dryscala
   shasum -a 256 -c MANIFEST.sha256
   ./dev version-check
   ```

   On Linux, `sha256sum -c MANIFEST.sha256` also works. The manifest checks file integrity. Use the separately provided archive hash or release attestation to establish which package you received. Review the workflows, scripts, ownership and license before publishing.

2. **Verify locally.** With mise, trust the configuration after inspecting it. The first run fetches toolchain dependencies.

   ```bash
   mise trust mise.toml
   mise install
   mise run ci
   ```

   Without mise, put Scala CLI 1.19.0 on PATH and run `./dev ci --native`. Omit `--native` if the host lacks Native tools. The release workflow runs Native tests on Linux.

3. **Initialize Git and authenticate.** Git should have your intended public author name and email. For HTTPS, use

   ```bash
   git init -b main
   git add -A
   git diff --cached --check
   git status --short
   git commit -m "Initial public release of DryScala v1.0.0"
   gh auth login --hostname github.com --git-protocol https --web --scopes workflow
   gh auth setup-git
   gh api user --jq .login
   ```

   Confirm the account is paveljee. If already authenticated, check `gh auth status` and, for an OAuth login missing workflow access, run `gh auth refresh -h github.com -s workflow`. The repository should contain .github/, tools, sources, fixture tests, docs, the license and the launchers. The lib/, dist/ and private cache directories must stay ignored.

4. **Create and configure the public repository.** Run exactly one of the following paths.

   For a new repository, run `bash tools/github.sh create`. This creates a public empty remote and sets origin. If paveljee/dryscala already exists and is empty, use

   ```bash
   git remote add origin https://github.com/paveljee/dryscala.git
   bash tools/github.sh configure
   ```

   Skip `git remote add` if origin already points there. If a previous creation stopped during configuration, fix the setting and rerun `configure`. For a nonempty remote use a reviewed pull request instead of overwriting history.

   Both paths check Actions availability, enable immutable releases and private vulnerability reporting, add topics and enable squash merging and automatic deletion of merged branches. They do not push code. With restricted Actions policies, allow GitHub's own actions and jdx/mise-action. Keep the default token read-only. The Release job explicitly requests contents write, attestations write and OIDC permissions. No repository secret, deploy key, external registry or paid release service is configured. Leave the publishing opt-in variable unset on upstream.

5. **Push and verify publication.** The first push to main triggers the release. Do not create a tag manually.

   ```bash
   git push -u origin main
   gh run list --workflow ci.yml --branch main
   gh run watch --exit-status
   gh release view "v$(cat VERSION)"
   ```

   The run may take a moment to appear. Select the run for the pushed commit. In GitHub Settings, verify main is the default branch. The CI badge reflects actual GitHub runs and can be unknown until the first run completes.

6. **Protect main after its first successful run.**

   ```bash
   bash tools/github.sh protect
   ```

   This creates an active branch ruleset for main. It blocks force pushes and deletion, requires a pull request, resolved review threads and an up-to-date successful Verify check from GitHub Actions. It requires zero additional approvals so the sole human maintainer can merge their own reviewed PRs. Increase that count and enable code-owner approval when another reviewer is available. Review Settings → Rules → Rulesets after applying. The helper leaves a same-named existing ruleset alone.

## What CI does

PRs, merge groups and pushes to main validate the version and workflow, rebuild twice, compare JARs and test on Linux x64 and ARM64. Both platforms run Scala Native tests and check an offline rebuild. Verify requires both platforms. macOS verification is opt-in.

An initial push or a main push changing VERSION starts the release job after Verify. It downloads the staged Linux artifacts, verifies their exact names and checksums, creates provenance attestations for public releases, tags the tested commit and publishes release notes from CHANGELOG.md. No repository code is checked out in the write-enabled job. Forks test without publishing unless the fork owner explicitly enables DRYSCALA_PUBLISH=true as an Actions variable.

| Asset | Purpose |
|---|---|
| dryscala-VERSION.tgz | Full repository, including ignored local build output for immediate use |
| dryscala-VERSION-dropin.tgz | Minimal launcher, ready-built plugin, usage guide and license |
| dryscala-VERSION.jar | Direct scalac integration |
| SHA256SUMS | Digests of all three assets |

Use the named assets for prebuilt binaries. GitHub's automatic source archives contain only committed files. Check the publisher and digests after release.

```bash
v=$(cat VERSION)
dest=$(mktemp -d)
gh release download "v$v" -D "$dest"
(cd "$dest" && shasum -a 256 -c SHA256SUMS)
gh attestation verify "$dest/dryscala-$v.jar" --repo paveljee/dryscala
```

## Next update from a supplied package

The example below starts from 2.0.0. For a repository still on 1.0.0, first apply the previously supplied 2.0.0 TGZ using the same steps and let CI publish v2.0.0. Then repeat from the updated main branch for 2.1.0. The updater and release checks expect one version step at a time. A standalone installation can use the latest archive directly.

Use a trusted, complete source TGZ from the next release. Give the maintainer the current main commit and source archive when requesting an update. A full update is a snapshot. It can replace or remove project files. Review the diff carefully, especially workflow and tooling changes. The helper starts a new branch from your clean checkout and ignores packaged binaries. No incoming scripts run during application.

```bash
git switch main
git pull --ff-only
./dev update ~/Downloads/dryscala-2.1.0.tgz
git add -A
git diff --cached --stat
git diff --cached
```

Run `mise run ci` or `./dev ci --native` for a local check. The update helper ignores the incoming binaries. Rebuild before calling `bin/dryscala` in the updated checkout.

After review, commit and open the pull request.

```bash
git commit -m "Release v$(cat VERSION)"
bash tools/github.sh pr
gh pr checks --watch
```

Merge the reviewed PR on GitHub. CI handles the tag, assets, checksums, attestation and release. No manual rebuilding or uploading is needed. Ordinary changes that leave VERSION alone run verification without publishing.

## Next update from a developer branch

Make the change on a topic branch. Run `./dev bump patch`, `./dev bump minor` or `./dev bump major` once and replace the changelog placeholder. This updates VERSION and the compiler's generated version source. Run the gate and open a PR. The public contract includes the compiler ID and flags, diagnostic codes, supported compiler version, launcher commands, exit behavior and default blocking policy.

- Patch covers backward-compatible repairs.
- Minor adds backward-compatible functionality.
- Major covers incompatible changes, including new default blocking rules for previously accepted code.

Maintainers classify compatibility. CI validates stable X.Y.Z syntax, the matching changelog, source identity and one numerical increment from the last stable tag. This project publishes stable versions only.

## Recovery

If checks fail, fix the cause and rerun CI. If a fix on main kept the pending version unchanged, use Actions → CI → Run workflow on main or `gh workflow run ci.yml --ref main`. An existing published release is never replaced. If a draft remains, inspect its assets and tag before removing an incomplete draft. If an existing tag points at a different commit, preserve it and choose a new version. Do not move published tags. For branch rule, token or organization restrictions, inspect the failed step and grant only the required access.

## Optional macOS verification

CI requires Linux x64 and ARM64 builds, including Native tests. Release
assets are staged on Linux x64. The **Verify** check gates releases.
Keep it required in branch protection.

To run additional macOS JVM checks, set the repository Actions variable
`DRYSCALA_MACOS` to `true` under Settings → Secrets and variables → Actions
→ Variables. Remove it or set it to `false` to disable the job. The optional
job runs independently of Verify and Release, so its failure does not block
publication. Remove any separately required macOS status check from branch
protection if one was configured.

## Linux ARM64

The required Linux ARM64 job uses GitHub's `ubuntu-24.04-arm` runner.
On Apple Silicon, run the same checks inside an ARM64 Linux VM such as Lima
with JDK 21, Scala CLI 1.19.0 and Clang installed.

```bash
./dev ci --native
```

Linux Native executables run inside the VM. macOS Native builds need a
macOS host.
