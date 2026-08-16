import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:intl/intl.dart';

import '../../core/models/misc_models.dart';
import '../../core/providers.dart';
import '../../theme/app_theme.dart';
import '../feature_providers.dart';

class SupportPage extends ConsumerStatefulWidget {
  const SupportPage({super.key});

  @override
  ConsumerState<SupportPage> createState() => _SupportPageState();
}

class _SupportPageState extends ConsumerState<SupportPage> {
  Future<void> _openNewTicket() async {
    final result = await showModalBottomSheet<({String subject, String message})>(
      context: context,
      isScrollControlled: true,
      backgroundColor: Colors.white,
      shape: const RoundedRectangleBorder(borderRadius: BorderRadius.vertical(top: Radius.circular(24))),
      builder: (_) => const _NewTicketSheet(),
    );
    if (result == null) return;
    try {
      await ref.read(riderRepositoryProvider).createTicket(subject: result.subject, message: result.message);
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('Ticket created. Our team will reply soon.')));
      }
      ref.invalidate(ticketsProvider);
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text('Could not create ticket: $e')));
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final tickets = ref.watch(ticketsProvider);

    return Scaffold(
      appBar: AppBar(title: const Text('Support')),
      floatingActionButton: FloatingActionButton.extended(
        onPressed: _openNewTicket,
        icon: const Icon(Icons.add),
        label: const Text('New ticket'),
      ),
      body: tickets.when(
        loading: () => const Center(child: CircularProgressIndicator()),
        error: (e, _) => Center(
          child: Padding(
            padding: const EdgeInsets.all(24),
            child: Text('$e', textAlign: TextAlign.center, style: const TextStyle(color: Colors.grey)),
          ),
        ),
        data: (list) {
          if (list.isEmpty) {
            return const Center(
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  Icon(Icons.support_agent, size: 56, color: Color(0xFFCCD4CC)),
                  SizedBox(height: 12),
                  Text('No tickets yet', style: TextStyle(fontWeight: FontWeight.w600)),
                  SizedBox(height: 4),
                  Text('Reach out and we\'ll help.', style: TextStyle(color: Colors.grey)),
                ],
              ),
            );
          }
          return RefreshIndicator(
            onRefresh: () async => ref.invalidate(ticketsProvider),
            child: ListView.separated(
              padding: const EdgeInsets.fromLTRB(16, 16, 16, 88),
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
        leading: CircleAvatar(
          backgroundColor: const Color(0xFFEDF5EF),
          child: Icon(
            switch (ticket.category) {
              'PAYMENT' => Icons.payments_outlined,
              'DELIVERY' => Icons.local_shipping,
              _ => Icons.support_agent,
            },
            color: AppTheme.brandGreen,
          ),
        ),
        title: Text(ticket.subject ?? 'Support ticket', style: const TextStyle(fontWeight: FontWeight.w700)),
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
        trailing: _StatusChip(status: ticket.status),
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

class _NewTicketSheet extends StatefulWidget {
  const _NewTicketSheet();

  @override
  State<_NewTicketSheet> createState() => _NewTicketSheetState();
}

class _NewTicketSheetState extends State<_NewTicketSheet> {
  final _subject = TextEditingController();
  final _message = TextEditingController();
  String? _category;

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
      child: Column(
        mainAxisSize: MainAxisSize.min,
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Text('New support ticket', style: Theme.of(context).textTheme.titleLarge?.copyWith(fontWeight: FontWeight.w800)),
          const SizedBox(height: 16),
          DropdownButtonFormField<String>(
            initialValue: _category ?? 'GENERAL',
            decoration: const InputDecoration(labelText: 'Category'),
            items: const [
              DropdownMenuItem(value: 'GENERAL', child: Text('General')),
              DropdownMenuItem(value: 'PAYMENT', child: Text('Payment / payout')),
              DropdownMenuItem(value: 'DELIVERY', child: Text('Delivery issue')),
              DropdownMenuItem(value: 'ACCOUNT', child: Text('Account')),
            ],
            onChanged: (v) => setState(() => _category = v),
          ),
          const SizedBox(height: 12),
          TextField(
            controller: _subject,
            decoration: const InputDecoration(labelText: 'Subject'),
          ),
          const SizedBox(height: 12),
          TextField(
            controller: _message,
            maxLines: 3,
            decoration: const InputDecoration(labelText: 'Describe the issue'),
          ),
          const SizedBox(height: 20),
          FilledButton(
            onPressed: () {
              if (_subject.text.trim().isEmpty || _message.text.trim().isEmpty) return;
              Navigator.pop(context, (subject: _subject.text.trim(), message: _message.text.trim()));
            },
            child: const Text('Submit'),
          ),
          const SizedBox(height: 16),
        ],
      ),
    );
  }
}
