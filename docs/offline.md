# Offline development

Keep a copy of the exact source release alongside a **private** toolchain snapshot for each OS and CPU architecture. A source archive contains no dependency cache. A snapshot contains only the native Scala CLI launcher, the project’s Coursier caches and, optionally, the mise executable.

## Prepare on a connected machine

Use a clean project cache. DryScala defaults to `.dryscala-local/` and respects `DRYSCALA_HOME` for a dedicated alternative. Avoid pointing it at shared or private repositories. Cached URLs, artifacts and metadata can be sensitive. Keep the snapshot out of Git and public releases.

With mise, use the version pinned in [toolchain.py](../tools/toolchain.py) so its executable can be included.

```bash
mise install
mise exec -- ./dev ci --native
mise exec -- ./dev freeze --with-mise
```

With the pinned standalone Scala CLI on PATH, no mise installation is necessary.

```bash
./dev ci --native
./dev freeze
```

Omit `--native` for JVM-only work. The snapshot covers only dependencies fetched during warm-up. If you set `COURSIER_REPOSITORIES` for a mirror, use the same repository URLs when restoring. Stop builds before freezing. Copy the resulting TGZ and matching SHA-256 file from `.dryscala-archives/` to trusted storage. Move the previous pair aside before freezing again.

## Restore into a fresh checkout of that release

Use a compatible machine with Python 3 and Bash installed locally. Native builds also need Clang and the platform SDK. Keep the source and these system prerequisites separately. Set `kit` to the local path of your snapshot.

```bash
kit=/path/to/snapshot.tgz
(cd "$(dirname "$kit")" && shasum -a 256 -c "$(basename "$kit").sha256") &&
  tar -xzf "$kit" &&
  DRYSCALA_HOME="$PWD/.dryscala-local" ./dev --offline build
```

Linux users can substitute `sha256sum -c` for `shasum -a 256 -c`. Verify the sidecar through a trusted channel. Extract only a trusted kit into a directory with no existing `.dryscala-local/`.

For a snapshot with mise, the helper links the relocated Scala CLI to the archived mise using private mise directories. It disables automatic installs, enables offline mode and passes `DRYSCALA_OFFLINE=1` to DryScala. No system mise or global activation is needed.

```bash
./tools/offline-mise run build
./tools/offline-mise run offline
```

Unset any previous `DRYSCALA_HOME` override before running these commands. The second command runs the full suite including Native. Without mise, use `./dev --offline ci --native`. Scala CLI’s experimental offline flag disables dependency downloads. Other programs retain their normal network access. Test the restored kit before archiving it. If a dependency is missing, repeat warm-up and freeze on a connected host.

## Optional external benchmarks

The [benchmark runner](benchmarks.md) uses separate pinned inputs. After running `python3 tools/benchmark.py --prepare`, archive `.dryscala-local/benchmark/` separately along with a compatible JDK 21. Restore the directory under the same cache root or under `$DRYSCALA_HOME`. The runner checks each SHA-256 digest on every run.
