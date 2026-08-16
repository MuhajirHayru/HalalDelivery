import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:intl/intl.dart';

import '../../core/models/misc_models.dart';
import '../../core/repositories_providers.dart';
import '../../theme/app_theme.dart';
import '../feature_providers.dart';

class SupportPage extends ConsumerStatefulWidget {
  const SupportPage({super.key});

  @override
  ConsumerState<SupportPage> createState() => _SupportPageState();
}

class _SupportPageState extends ConsumerState<SupportPage> {
  Future<void> _newTicket() async {
    final result = await showModalBottomSheet<({String subject, String message})>(
      context: context,
      isScrollControlled: true,
      backgroundColor: Colors.white,
      shape: const RoundedRectangleBorder(borderRadius: BorderRadius.vertical(top: Radius.circular(24))),
      builder: (_) => const _NewTicketSheet(),
    );
    if (result == null) return;
    try {
      await ref.read(ordersRepositoryProvider).createTicket(
            subject: result.subject,
            message: result.message,
          );
      ref.invalidate(ticketsProvider);
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('Ticket submitted. Our team will reply soon.')));
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text('Could not submit ticket: $e')));
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final tickets = ref.watch(ticketsProvider);

    return Scaffold(
      appBar: AppBar(title: const Text('Support')),
      floatingActionButton: FloatingActionButton.extended(
        onPressed: _newTicket,
        icon: const Icon(Icons.add),
        label: const Text('New ticket'),
      ),
      body: tickets.when(
        loading: () => const Center(child: CircularProgressIndicator()),
        error: (e, _) => Center(child: Text('$e', style: const TextStyle(color: Colors.grey))),
        data: (list) {
          if (list.isEmpty) {
            return const Center(child: Text('No support tickets. Tap "New ticket" for help.', style: TextStyle(color: Colors.grey)));
          }
          return RefreshIndicator(
            onRefresh: () async => ref.invalidate(ticketsProvider),
            child: ListView.separated(
              padding: const EdgeInsets.all(16),
              itemCount: list.length,
              separatorBuilder: (_, _) => const SizedBox(height: 10),
              itemBuilder: (_, i) => _TicketTile(ticket: list[i]),
            ),
          );
        },
      ),
    );
  }
}

class _TicketTile extends StatelessWidget {
  const _TicketTile({required this.ticket});
  final SupportTicket ticket;

  @override
  Widget build(BuildContext context) {
    return Card(
      child: ListTile(
        onTap: () => context.push('/support/${ticket.id}'),
        contentPadding: const EdgeInsets.symmetric(horizontal: 14, vertical: 6),
        leading: const CircleAvatar(backgroundColor: Color(0xFFEAF3EE), child: Icon(Icons.support_agent, color: AppTheme.brandGreen)),
        title: Text(ticket.subject ?? 'Support ticket', style: const TextStyle(fontWeight: FontWeight.w600)),
        subtitle: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            if (ticket.message != null && ticket.message!.isNotEmpty)
              Text(ticket.message!, maxLines: 1, overflow: TextOverflow.ellipsis),
            if (ticket.createdAt != null)
              Padding(
                padding: const EdgeInsets.only(top: 2),
                child: Text(DateFormat('MMM d · h:mm a').format(ticket.createdAt!), style: const TextStyle(color: Colors.grey, fontSize: 11)),
              ),
          ],
        ),
        trailing: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          crossAxisAlignment: CrossAxisAlignment.end,
          children: [
            _StatusBadge(status: ticket.status),
            const SizedBox(height: 4),
            Text('${ticket.messages.length} msgs', style: const TextStyle(color: Colors.grey, fontSize: 11)),
          ],
        ),
      ),
    );
  }
}

class _StatusBadge extends StatelessWidget {
  const _StatusBadge({required this.status});
  final String? status;

  @override
  Widget build(BuildContext context) {
    final open = status == 'OPEN' || status == 'PENDING' || status == null;
    final color = open ? const Color(0xFF2E5E9E) : (status == 'RESOLVED' ? AppTheme.brandGreen : Colors.grey);
    final label = open ? 'Open' : status ?? 'Open';
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
      decoration: BoxDecoration(color: color.withValues(alpha: 0.12), borderRadius: BorderRadius.circular(20)),
      child: Text(label, style: TextStyle(color: color, fontSize: 11, fontWeight: FontWeight.w700)),
    );
  }
}

class _NewTicketSheet extends StatefulWidget {
  const _NewTicketSheet();

  @override
  State<_NewTicketSheet> createState() => _NewTicketSheetState();
}

class _NewTicketSheetState extends State<_NewTicketSheet> {
  final _subject = TextEditingController();
  final _message = TextEditingController();
  String _category = 'GENERAL';

  @override
  void dispose() {
    _subject.dispose();
    _message.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: EdgeInsets.only(bottom: MediaQuery.of(context).viewInsets.bottom, left: 20, right: 20, top: 16),
      child: SingleChildScrollView(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Text('New support ticket', style: Theme.of(context).textTheme.titleLarge?.copyWith(fontWeight: FontWeight.w800)),
            const SizedBox(height: 16),
            DropdownButtonFormField<String>(
              initialValue: _category,
              decoration: const InputDecoration(labelText: 'Category'),
              items: const [
                DropdownMenuItem(value: 'ORDER', child: Text('Order issue')),
                DropdownMenuItem(value: 'DELIVERY', child: Text('Delivery issue')),
                DropdownMenuItem(value: 'PAYMENT', child: Text('Payment issue')),
                DropdownMenuItem(value: 'ACCOUNT', child: Text('Account issue')),
                DropdownMenuItem(value: 'GENERAL', child: Text('General')),
              ],
              onChanged: (v) => setState(() => _category = v ?? 'GENERAL'),
            ),
            const SizedBox(height: 12),
            TextField(
              controller: _subject,
              decoration: const InputDecoration(labelText: 'Subject'),
            ),
            const SizedBox(height: 12),
            TextField(
              controller: _message,
              maxLines: 4,
              decoration: const InputDecoration(labelText: 'Describe the issue'),
            ),
            const SizedBox(height: 20),
            FilledButton(
              onPressed: () {
                if (_subject.text.trim().isEmpty || _message.text.trim().isEmpty) return;
                Navigator.pop(context, (subject: _subject.text.trim(), message: _message.text.trim()));
              },
              child: const Text('Submit ticket'),
            ),
            const SizedBox(height: 16),
          ],
        ),
      ),
    );
  }
}
