# Design — {{PROJECT_NAME}}

## Status

Template / scaffold. The app renders one line of text; no features implemented.

## Scope

Give an Android project a clean first day: Compose + Material 3 wired up, a
version catalog, a JVM test, a Gradle wrapper, and CI that tests and assembles
the debug APK. No navigation, networking, or persistence layers — add them when
the actual project needs them.

## Decisions

|Decision|Choice|Why|
|-|-|-|
|Stack|Kotlin 2.5.0 + AGP 9.4.1 + Gradle 9.8.1|newest combination inside JetBrains/Google tested ranges|
|Kotlin plugin|built-in via AGP + Compose compiler plugin only|AGP 9 no longer needs `org.jetbrains.kotlin.android`|
|UI|Jetpack Compose, Material 3, BOM 2026.12.00|declarative UI, one synchronized version for Compose libs|
|`compileSdk`|37.2 via minor-level DSL|androidx stable requires 37.1+; locally installed platform is 37.2|
|`targetSdk`|36|Play policy floor; raising it is a tested decision|
|`minSdk`|26|covers the vast majority of devices without extra compatibility work|
|Versions|`gradle/libs.versions.toml`|single place to upgrade, works with Dependabot|
|Placeholders|double-brace `TOKEN` values substituted by `init.py`|works with GitHub's "Use this template" flow|

## Non-goals

- Navigation, dependency injection, and networking libraries.
- Signing, publishing, and Play Store automation.
- Instrumented UI tests (a JVM unit test is enough for a starter).
