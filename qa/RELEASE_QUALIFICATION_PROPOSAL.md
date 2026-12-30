# Daily Tasks — release qualification proposal (disabled)

Status: proposal only, not a workflow and not a release authorization. No production, signing, publish, application-install, build dispatch, or main-branch change is authorized by this document.

## Evidence and boundary

- The public builder's existing `.github/workflows/android-toolchain.yml` has the `private-baseline` job running only on explicit dispatch on main, behind a private-build environment. In its reproduction step, the reviewed baseline check is currently `git -C source merge-base --is-ancestor "$SOURCE_COMMIT" origin/development/build100`; it checks out the selected commit detached and verifies the historical replay input archive and recovery manifest. The currently developing source is not an ancestor of that historical baseline. The check is correctly rejecting it.
- A successfully validated release-authority metadata request does not prove installation or publication: verify the protected, authenticated channel receipt and device upgrade evidence separately. A device-tests-only candidate is never proof of a release.
- The adjacent `test_release_metadata_guard.py` is a synthetic, isolated nine-case fixture. It is not imported by the live authority or builder. No private source, APK, print-sheet data, credentials, signing keys or private build logs belong in this public draft.

## Proposed exact qualification path (requires separate review)

1. Identify the exact, fully reviewed candidate source commit and approved baseline branch internally. Establish that all required source, build scripts, dependency locks, original baseline input archive and its checksum, and recovery manifest are complete and independently traceable to that candidate. An archive or binary alone is insufficient. Verify exact source parity, not merely version text. Do not copy private source or credentials into the public repository.
2. Keep the existing protected-main-only dispatch and private-build environment restrictions. Never accept a caller-supplied arbitrary ref, turn off provenance checks, bypass review, or surface a private source checkout. Require a reviewed, immutable approval manifest on a protected revision, containing the authorized exact commit SHA, the approved ref identity, build number/version and required input digests. The values in such a manifest must be approved and non-secret; the sample below is deliberately illustrative only.
3. Before any real build, separately validate the proposed bounded candidate against this immutable manifest, fail closed for absent/mismatched values, and require the approved ref to resolve to the recorded baseline commit (or verify an immutable signed authorization with an equivalent security boundary). Maintain the ancestry relation against that approved, verified baseline and additionally require equality to the exact approved candidate. Retain the old baseline for its own historical replay, rather than silently reinterpreting it for newer inputs.
4. Illustrative check only (variables may be populated **only** by the validated protected approval manifest, not directly from dispatch inputs):

```bash
[[ "$SOURCE_COMMIT" =~ ^[0-9a-f]{40}$ ]]
[[ "$APPROVED_SOURCE_SHA" =~ ^[0-9a-f]{40}$ ]]
[[ "$APPROVED_BASELINE_SHA" =~ ^[0-9a-f]{40}$ ]]
[[ "$SOURCE_COMMIT" == "$APPROVED_SOURCE_SHA" ]]
# APPROVED_BASELINE_REF is a fixed reviewed allowlisted ref, not a free-form input.
[[ "$(git -C source rev-parse --verify "$APPROVED_BASELINE_REF^{commit}")" == "$APPROVED_BASELINE_SHA" ]]
git -C source merge-base --is-ancestor "$SOURCE_COMMIT" "$APPROVED_BASELINE_SHA"
git -C source checkout --detach "$APPROVED_SOURCE_SHA"
[[ "$(git -C source rev-parse HEAD)" == "$APPROVED_SOURCE_SHA" ]]
```

5. Do not replace historical expected input hashes merely to make a run pass. Review the newer exact replay manifest/input archive as a separate versioned provenance entry; verify the declared digests, dependency versions, the recovery checksum manifest, and reproducible unsigned build outcome. Keep encrypted artifacts and private logs behind the existing protections. Avoid private-repository or Oracle builds.
6. Verify build/version fields before execution. The current public replay pattern accepts only one-digit major/minor and exactly two-digit patch, so 1.0.100 would fail. Select one canonical numeric semantic-version grammar (limited component length, no leading zero except zero) and validate consistently in both authority and builder; compare numeric tuples, not lexicographic strings. Retain the positive, bounded integer build check and Android compatible version-code limit.
7. In the main-only release authority, integrate the independently reviewed monotonic guard *after* existing schema and immutable-request validations. Retrieve prior approved metadata from the verified immediate protected predecessor commit and compare build and numerical version strictly upward; reject duplicate APK or request digests. Missing predecessor is a distinct audited bootstrap case, not an ordinary bypass. Recheck deployed channel monotonicity independently in the authenticated publication receiver. Local synthetic tests must not be interpreted as original signature or device approval.
8. Free public QA first, using a distinct synthetic fixture with no private checkout, production environment, secrets, signing, network transactions, or publication. For any future candidate build, verify GitHub usage and explicitly approved protected workflow before dispatch. Preserve original package identity and existing data. Verify signed output by original certificate separately; never export private keys. Prepare a rollback by retaining the exact previously verified package and authenticated channel metadata.
9. Verify updated candidate installation through the real in-app updater, from the last verified version, only after authorized signing/release and with the owner's Android installation confirmation. Record exact package ID, version, original signer match, download/hash integrity, installer behavior and restart, original data intact, and independently confirmed authenticated channel receipt. Do not declare OTA complete based solely on a successful mock.

## Stop conditions

Stop if the exact source provenance cannot be proven, a new credential or paid run would be required, approval is absent, any existing protected-ref check fails, signatures or source hashes differ, or original user data could be exposed. Do not merge this branch or start any real workflow from this proposal. No automatic release trigger is added.
