import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../core/repositories_providers.dart';
import '../../theme/app_theme.dart';
import '../feature_providers.dart';

class AddressesPage extends ConsumerStatefulWidget {
  const AddressesPage({super.key});

  @override
  ConsumerState<AddressesPage> createState() => _AddressesPageState();
}

class _AddressesPageState extends ConsumerState<AddressesPage> {
  Future<void> _addAddress() async {
    final result = await showModalBottomSheet<Map<String, String>>(
      context: context,
      isScrollControlled: true,
      backgroundColor: Colors.white,
      shape: const RoundedRectangleBorder(borderRadius: BorderRadius.vertical(top: Radius.circular(24))),
      builder: (_) => const _AddAddressSheet(),
    );
    if (result == null) return;
    try {
      await ref.read(ordersRepositoryProvider).createAddress(
            label: result['label'] ?? 'Home',
            street: result['street'],
            city: result['city'],
          );
      ref.invalidate(addressesProvider);
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text('Could not add address: $e')));
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final addresses = ref.watch(addressesProvider);

    return Scaffold(
      appBar: AppBar(title: const Text('Saved addresses')),
      floatingActionButton: FloatingActionButton.extended(
        onPressed: _addAddress,
        icon: const Icon(Icons.add),
        label: const Text('Add address'),
      ),
      body: addresses.when(
        loading: () => const Center(child: CircularProgressIndicator()),
        error: (e, _) => Center(child: Text('$e', style: const TextStyle(color: Colors.grey))),
        data: (list) {
          if (list.isEmpty) {
            return const Center(child: Text('No saved addresses yet.', style: TextStyle(color: Colors.grey)));
          }
          return ListView.separated(
            padding: const EdgeInsets.all(16),
            itemCount: list.length,
            separatorBuilder: (_, _) => const SizedBox(height: 10),
            itemBuilder: (_, i) {
              final address = list[i];
              return Card(
                child: ListTile(
                  leading: Icon(address.isDefault ? Icons.home : Icons.location_on_outlined, color: AppTheme.brandGreen),
                  title: Text(address.label ?? 'Address', style: const TextStyle(fontWeight: FontWeight.w600)),
                  subtitle: Text(address.displayAddress, maxLines: 2, overflow: TextOverflow.ellipsis),
                  trailing: IconButton(
                    icon: const Icon(Icons.delete_outline, color: Color(0xFFC62828)),
                    onPressed: () async {
                      final confirmed = await showDialog<bool>(
                        context: context,
                        builder: (ctx) => AlertDialog(
                          title: const Text('Delete address?'),
                          actions: [
                            TextButton(onPressed: () => Navigator.pop(ctx, false), child: const Text('Cancel')),
                            FilledButton(
                              style: FilledButton.styleFrom(backgroundColor: const Color(0xFFC62828)),
                              onPressed: () => Navigator.pop(ctx, true),
                              child: const Text('Delete'),
                            ),
                          ],
                        ),
                      );
                      if (confirmed == true) {
                        await ref.read(ordersRepositoryProvider).deleteAddress(address.id);
                        ref.invalidate(addressesProvider);
                      }
                    },
                  ),
                ),
              );
            },
          );
        },
      ),
    );
  }
}

class _AddAddressSheet extends StatefulWidget {
  const _AddAddressSheet();

  @override
  State<_AddAddressSheet> createState() => _AddAddressSheetState();
}

class _AddAddressSheetState extends State<_AddAddressSheet> {
  final _label = TextEditingController(text: 'Home');
  final _street = TextEditingController();
  final _city = TextEditingController();

  @override
  void dispose() {
    _label.dispose();
    _street.dispose();
    _city.dispose();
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
          Text('Add address', style: Theme.of(context).textTheme.titleLarge?.copyWith(fontWeight: FontWeight.w800)),
          const SizedBox(height: 16),
          TextField(
            controller: _label,
            decoration: const InputDecoration(labelText: 'Label', helperText: 'e.g. Home, Work'),
          ),
          const SizedBox(height: 12),
          TextField(controller: _street, decoration: const InputDecoration(labelText: 'Street / area')),
          const SizedBox(height: 12),
          TextField(controller: _city, decoration: const InputDecoration(labelText: 'City')),
          const SizedBox(height: 20),
          FilledButton(
            onPressed: () => Navigator.pop(context, {
              'label': _label.text.trim(),
              'street': _street.text.trim(),
              'city': _city.text.trim(),
            }),
            child: const Text('Save address'),
          ),
          const SizedBox(height: 16),
        ],
      ),
    );
  }
}
