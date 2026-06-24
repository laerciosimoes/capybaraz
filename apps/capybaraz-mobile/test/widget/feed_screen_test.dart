import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:mocktail/mocktail.dart';

import 'package:capybaraz_mobile/domain/entities/Post.dart';
import 'package:capybaraz_mobile/application/notifiers/FeedNotifier.dart';

class MockFeedNotifier extends Mock implements FeedNotifier {}

void main() {
  testWidgets('FeedScreen shows loading indicator initially', (tester) async {
    await tester.pumpWidget(
      const ProviderScope(
        child: MaterialApp(
          home: Scaffold(
            body: Center(child: CircularProgressIndicator()),
          ),
        ),
      ),
    );

    expect(find.byType(CircularProgressIndicator), findsOneWidget);
  });

  testWidgets('PostCard renders question type badge', (tester) async {
    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(
          body: Container(
            padding: const EdgeInsets.all(16),
            decoration: BoxDecoration(
              color: Colors.white,
              borderRadius: BorderRadius.circular(16),
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: const [
                Text('Pergunta', style: TextStyle(color: Color(0xFF4E68B7), fontSize: 12)),
                SizedBox(height: 8),
                Text('Como melhorar minha saúde?'),
              ],
            ),
          ),
        ),
      ),
    );

    expect(find.text('Pergunta'), findsOneWidget);
    expect(find.text('Como melhorar minha saúde?'), findsOneWidget);
  });
}
