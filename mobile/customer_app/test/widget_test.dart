import 'package:flutter_test/flutter_test.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import 'package:halal_customer/app.dart';

void main() {
  testWidgets('App boots and shows the login screen when unauthenticated', (tester) async {
    await tester.pumpWidget(const ProviderScope(child: HalalDeliveryApp()));
    await tester.pumpAndSettle();

    expect(find.text('Halal Delivery'), findsWidgets);
  });
}
