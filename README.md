# Daily Tasks: public builder smoke test

This public repository contains only build-verification scaffolding. It contains
no Daily Tasks application source, user data, Android package, signing material,
private credentials or update endpoint.

The workflow runs manually on the default branch using a standard GitHub-hosted
Ubuntu runner. It builds and checks a synthetic fixture in memory. No artifact,
cache, release or deployment is created. Passing only proves the public
workflow can execute the fixture. It does not build or sign the Android app.

Run the same entry point locally:

```sh
python3 -I ci/public_builder_smoke.py
```

## Android toolchain and confidential baseline replay

The workflow `.github/workflows/android-toolchain.yml` builds an actual
synthetic Android APK (no application source or user data) on standard hosted
Ubuntu runners. It checks Java compilation, D8, AAPT2 and ZIP alignment.
The synthetic APK is discarded.

The optional manual baseline replay requires an administrator-configured
environment called `private-build`, restricted to the protected main branch,
with:

- `PRIVATE_BUILD_READ_TOKEN`: a narrowly scoped, read-only credential for the
  private application repository.
- `BUILD_RECIPIENT_CERT_PEM`: a verified public CMS recipient certificate
  whose private key is controlled by the owner on the private infrastructure.

No signing key, update credential, unencrypted private app APK or private
build log belongs in the public repository. The replay is pinned to the
verified baseline input, and only its CMS-encrypted output is uploaded for
one day. The optional job is disabled for push events. Environment setup
and the actual private replay have not yet been verified.

This workflow reproduces Build 98 only. Build 100 integration, Android-device
tests, signing and private OTA publication remain separate.
