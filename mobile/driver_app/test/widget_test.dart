import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';

import 'package:halal_driver/app.dart';

void main() {
  testWidgets('App boots', (WidgetTester tester) async {
    await tester.pumpWidget(const ProviderScope(child: HalalDriverApp()));
    await tester.pump();
    expect(find.byType(ProviderScope), findsOneWidget);
  });
}
