# Security

Report vulnerabilities through [GitHub private reporting](https://github.com/paveljee/dryscala/security/advisories/new). Include the affected release, compiler version, minimal reproducer and impact. Avoid posting vulnerable examples, sensitive source code or secrets in public issues.

The latest stable release receives fixes. A compiler plugin executes inside the build process. Verify release provenance and use trusted source trees. The wrapper may execute application code through its JVM command. Its offline option controls dependency resolution and provides no process isolation. Keep private toolchain snapshots out of Git.

The human maintainer reviews reports and approves fixes. There is no guaranteed response time.
