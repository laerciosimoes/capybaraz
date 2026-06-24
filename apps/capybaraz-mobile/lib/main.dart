import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'composition_root/AppProviders.dart';

void main() {
  runApp(const ProviderScope(child: CapybarazApp()));
}

class CapybarazApp extends ConsumerWidget {
  const CapybarazApp({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final router = ref.watch(AppProviders.routerProvider);
    return MaterialApp.router(
      title: 'Capybaraz',
      routerConfig: router,
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(seedColor: const Color(0xFF172554)),
        useMaterial3: true,
        fontFamily: 'Aldrich',
      ),
    );
  }
}
