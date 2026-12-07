# Agent instructions — {{PROJECT_NAME}}

## Build configuration

- Every plugin and library version lives in `gradle/libs.versions.toml`. Never
  hard-code a version in a module `build.gradle.kts`.
- AGP 9 has built-in Kotlin. Do not apply `org.jetbrains.kotlin.android`; only
  the Compose compiler plugin (`org.jetbrains.kotlin.plugin.compose`) is
  applied explicitly.
- `compileSdk` uses the minor-level DSL block because androidx stable requires
  API 37.1+. Keep `targetSdk` a deliberate decision, not a reflex bump.
- Keep `minSdk` at 26 unless there is a reason to raise it.

## Code style

- Compose UI in `app/src/main/kotlin/{{PACKAGE_PATH}}/`, one `@Composable`
  per concept, no business logic in composables.
- JVM unit tests in `app/src/test/kotlin/{{PACKAGE_PATH}}/`.
- Use Material 3 from the BOM; don't pin individual Compose library versions.
- Keep `MainActivity` thin: `setContent` and a single top-level composable.

## Workflow

- `./gradlew test` and `./gradlew assembleDebug` must pass before commit.
- Update `design.md` when a stack decision changes; keep `README.md`
  user-focused.
- Placeholder tokens are resolved by `init.py` at instantiation time; keep
  literal names out of source files in the template.
