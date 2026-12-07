# {{PROJECT_NAME}}

An opinionated Android / Jetpack Compose starter. Kotlin 2.5.0 with AGP 9.4.1
and Gradle 9.8.1 (a fully tested combination), Material 3, and a version
catalog as the single source of truth for dependency versions.

## Use this template

1. Click **Use this template** on GitHub and create your repository.
2. Clone it and instantiate the placeholders:

   ```sh
   python init.py myapp --package com.example.myapp --app-name "My App"
   ```

   `--module` is used only to derive a default package if you omit
   `--package`. Run `python init.py --help` for all options, or add
   `--dry-run` to preview.

3. Open the instantiated directory in Android Studio and let Gradle sync.

### Tokens

Tokens are written as a double-braced name (for example, the first name below).

| Token | Meaning | Default |
|-|-|-|
| `PROJECT_NAME` | Gradle project slug | `NAME` argument |
| `PACKAGE_NAME` | application id / Kotlin package | derived from `--module` |
| `PACKAGE_PATH` | package as directory path | `{{PACKAGE_NAME}}` with dots replaced |
| `NAMESPACE` | Android namespace | same as `{{PACKAGE_NAME}}` |
| `APP_NAME` | launcher label | title-cased slug |
| `{{COPYRIGHT_HOLDER}}`, `{{YEAR}}` | license fields | GitHub user, current year |

## Layout

```
app/src/main/kotlin/{{PACKAGE_PATH}}/   Compose UI entrypoint
app/src/test/kotlin/{{PACKAGE_PATH}}/   JVM unit tests
gradle/libs.versions.toml               all plugin + library versions
gradle/wrapper/                         Gradle 9.8.1
```

## Develop

```sh
./gradlew test            # JVM unit tests
./gradlew assembleDebug   # debug APK
```

## License

MIT — see [LICENSE](LICENSE).
