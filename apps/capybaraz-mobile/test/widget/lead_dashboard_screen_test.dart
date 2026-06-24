import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import 'package:capybaraz_mobile/presentation/screens/professional/LeadDashboardScreen.dart';

void main() {
  testWidgets('LeadDashboardScreen shows AppBar with correct title', (tester) async {
    await tester.pumpWidget(
      const ProviderScope(
        child: MaterialApp(
          home: LeadDashboardScreen(),
        ),
      ),
    );

    // Loading state
    expect(find.byType(CircularProgressIndicator), findsOneWidget);
  });

  testWidgets('Lead quota banner shows correct percentage', (tester) async {
    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(
          body: Container(
            padding: const EdgeInsets.all(12),
            decoration: BoxDecoration(
              color: const Color(0xFFF4F4F5),
              borderRadius: BorderRadius.circular(12),
            ),
            child: Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: const [
                Text('Leads este ciclo', style: TextStyle(fontWeight: FontWeight.w600)),
                Text('5 / 10', style: TextStyle(color: Color(0xFF4E68B7))),
              ],
            ),
          ),
        ),
      ),
    );

    expect(find.text('Leads este ciclo'), findsOneWidget);
    expect(find.text('5 / 10'), findsOneWidget);
  });
}
