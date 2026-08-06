# capybaraz-mobile

## Commands

```bash
cd apps/capybaraz-mobile
flutter pub get
flutter run          # requires a connected device or emulator
flutter test
```

## Coding Rules

Flutter 3.x + Riverpod 2.x. One class per file rule applies to Dart as well. Use `StateNotifier` for state, `GoRouter` for navigation, `Dio` for HTTP. No BLoC.
