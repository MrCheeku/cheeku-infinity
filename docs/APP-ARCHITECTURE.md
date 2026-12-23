# Cheeku Infinity application architecture

## Product model

The product exposes 32 catalogue entries across two naming suites. The repository's workspace manifest maps those entries to 16 canonical Python modules. The application therefore keeps 32 stable discoverable IDs but implements 16 shared capability engines.

## Runtime

- React + TypeScript + Vite provide the UI and browser runtime.
- Capacitor packages the same built UI for Android.
- Browser-native APIs provide local HTML parsing, timing, file selection and SHA-256 verification.
- IndexedDB/local storage are the persistence boundary; no backend is required for the local tools.
- A service worker caches the app shell and same-origin resources.

## Capability engines

The 16 engines are implemented under `app/src/engines/`. Paired catalogue entries point to the same engine ID. Engine inputs are bounded and validated before processing.

## Platform-specific boundaries

- The browser cannot reproduce arbitrary Python callable benchmarks. TimeBench exposes explicit built-in workloads and documents that distinction.
- HashFetch cannot silently act as an unrestricted background download manager. It records HTTPS jobs and verifies a user-selected local file.
- ProxyPilot generates configuration only; server deployment remains an external operation.
- PermitDock is a metadata and consent registry, not an extension loader.
- KeySweep scans supplied text in this first browser implementation; filesystem traversal requires a separately permissioned native adapter.

## Security principles

- Never execute uploaded or generated code.
- Treat all imported JSON, HTML, text and files as untrusted.
- Enforce byte, row, item and string limits.
- Do not embed API keys, passwords, signing material or private endpoints in the app.
- Do not transmit tool input or user records to a server.
- Make export/import explicit and validate schemas before applying imported data.

## Verification

Application CI runs TypeScript typechecking, Vitest engine tests, a production web build and a Capacitor Android debug build. A release must additionally pass the existing Python CI, device testing, accessibility review and protected signing workflow.
