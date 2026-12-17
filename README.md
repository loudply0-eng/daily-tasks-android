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
