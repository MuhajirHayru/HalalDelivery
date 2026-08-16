import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:intl/intl.dart';

import '../../core/models/misc_models.dart';
import '../../core/providers.dart';
import '../../theme/app_theme.dart';
import '../feature_providers.dart';

class TicketDetailPage extends ConsumerStatefulWidget {
  const TicketDetailPage({super.key, required this.ticketId});

  final int ticketId;

  @override
  ConsumerState<TicketDetailPage> createState() => _TicketDetailPageState();
}

class _TicketDetailPageState extends ConsumerState<TicketDetailPage> {
  final _reply = TextEditingController();
  bool _sending = false;

  @override
  void dispose() {
    _reply.dispose();
    super.dispose();
  }

  Future<void> _send() async {
    final body = _reply.text.trim();
    if (body.isEmpty) return;
    setState(() => _sending = true);
    try {
      await ref.read(riderRepositoryProvider).sendTicketMessage(widget.ticketId, body);
      _reply.clear();
      ref.invalidate(ticketProvider(widget.ticketId));
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text('Could not send: $e')));
      }
    } finally {
      if (mounted) setState(() => _sending = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final ticket = ref.watch(ticketProvider(widget.ticketId));

    return Scaffold(
      appBar: AppBar(title: const Text('Ticket')),
      body: ticket.when(
        loading: () => const Center(child: CircularProgressIndicator()),
        error: (e, _) => Center(
          child: Padding(
            padding: const EdgeInsets.all(24),
            child: Text('$e', textAlign: TextAlign.center, style: const TextStyle(color: Colors.grey)),
          ),
        ),
        data: (t) => Column(
          children: [
            Padding(
              padding: const EdgeInsets.fromLTRB(16, 12, 16, 4),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    children: [
                      Expanded(
                        child: Text(t.subject ?? 'Ticket', style: const TextStyle(fontWeight: FontWeight.w800, fontSize: 16)),
                      ),
                      _StatusChip(status: t.status),
                    ],
                  ),
                  if (t.createdAt != null)
                    Padding(
                      padding: const EdgeInsets.only(top: 2),
                      child: Text('Opened ${DateFormat('MMM d, yyyy').format(t.createdAt!)}', style: const TextStyle(color: Colors.grey, fontSize: 12)),
                    ),
                ],
              ),
            ),
            const Divider(),
            Expanded(
              child: ListView(
                padding: const EdgeInsets.all(16),
                children: [
                  _Bubble(text: t.message ?? '', byCustomer: true, time: t.createdAt),
                  for (final message in t.messages) _messageBubble(message),
                ],
              ),
            ),
            if (t.status == 'RESOLVED' || t.status == 'CLOSED')
              Container(
                width: double.infinity,
                color: const Color(0xFFEDF5EF),
                padding: const EdgeInsets.all(12),
                child: const Text(
                  'This ticket is resolved. Open a new ticket if you need more help.',
                  textAlign: TextAlign.center,
                  style: TextStyle(color: AppTheme.brandGreen, fontWeight: FontWeight.w600, fontSize: 13),
                ),
              )
            else
              SafeArea(
                child: Padding(
                  padding: const EdgeInsets.fromLTRB(12, 8, 12, 8),
                  child: Row(
                    children: [
                      Expanded(
                        child: TextField(
                          controller: _reply,
                          maxLines: 3,
                          minLines: 1,
                          decoration: const InputDecoration(hintText: 'Write a reply…'),
                        ),
                      ),
                      const SizedBox(width: 8),
                      IconButton.filled(
                        onPressed: _sending ? null : _send,
                        icon: _sending
                            ? const SizedBox(width: 18, height: 18, child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white))
                            : const Icon(Icons.send),
                      ),
                    ],
                  ),
                ),
              ),
          ],
        ),
      ),
    );
  }

  Widget _messageBubble(SupportMessage message) {
    final byCustomer = message.senderRole == 'RIDER' || message.senderRole == 'CUSTOMER';
    return _Bubble(text: message.body ?? '', byCustomer: byCustomer, time: message.createdAt);
  }
}

class _Bubble extends StatelessWidget {
  const _Bubble({required this.text, required this.byCustomer, this.time});
  final String text;
  final bool byCustomer;
  final DateTime? time;

  @override
  Widget build(BuildContext context) {
    return Align(
      alignment: byCustomer ? Alignment.centerRight : Alignment.centerLeft,
      child: Container(
        constraints: const BoxConstraints(maxWidth: 300),
        margin: const EdgeInsets.only(bottom: 10),
        padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
        decoration: BoxDecoration(
          color: byCustomer ? AppTheme.brandGreen : Colors.white,
          borderRadius: BorderRadius.only(
            topLeft: const Radius.circular(16),
            topRight: const Radius.circular(16),
            bottomLeft: Radius.circular(byCustomer ? 16 : 4),
            bottomRight: Radius.circular(byCustomer ? 4 : 16),
          ),
          border: byCustomer ? null : Border.all(color: const Color(0xFFE2E4E0)),
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              text,
              style: TextStyle(color: byCustomer ? Colors.white : const Color(0xFF1A1C1A), fontSize: 14),
            ),
            if (time != null)
              Padding(
                padding: const EdgeInsets.only(top: 4),
                child: Text(
                  DateFormat('h:mm a').format(time!),
                  style: TextStyle(fontSize: 10, color: byCustomer ? Colors.white60 : Colors.grey),
                ),
              ),
          ],
        ),
      ),
    );
  }
}

class _StatusChip extends StatelessWidget {
  const _StatusChip({required this.status});
  final String? status;

  @override
  Widget build(BuildContext context) {
    final (label, color) = switch (status) {
      'RESOLVED' => ('Resolved', AppTheme.brandGreen),
      'CLOSED' => ('Closed', Colors.grey),
      _ => ('Open', const Color(0xFF2E5E9E)),
    };
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
      decoration: BoxDecoration(color: color.withValues(alpha: 0.1), borderRadius: BorderRadius.circular(20)),
      child: Text(label, style: TextStyle(color: color, fontSize: 11, fontWeight: FontWeight.w700)),
    );
  }
}
