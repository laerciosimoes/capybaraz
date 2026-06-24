import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import '../../../composition_root/AppProviders.dart';
import '../../../infrastructure/repositories/ProfessionalProfileRepository.dart';

const _credentialBodies = ['CRM', 'CRN', 'CREF', 'CRO', 'CRP', 'COREN', 'CRF', 'CFBM', 'OTHER'];
const _brStates = ['AC','AL','AP','AM','BA','CE','DF','ES','GO','MA','MT','MS','MG','PA','PB','PR','PE','PI','RJ','RN','RS','RO','RR','SC','SP','SE','TO'];

class ProfessionalRegistrationScreen extends ConsumerStatefulWidget {
  const ProfessionalRegistrationScreen({super.key});

  @override
  ConsumerState<ProfessionalRegistrationScreen> createState() => _ProfessionalRegistrationScreenState();
}

class _ProfessionalRegistrationScreenState extends ConsumerState<ProfessionalRegistrationScreen> {
  final _specialtiesController = TextEditingController();
  final _credentialNumberController = TextEditingController();
  String _credentialBody = 'CRM';
  String _credentialState = 'SP';
  bool _loading = false;
  String? _error;

  @override
  void dispose() {
    _specialtiesController.dispose();
    _credentialNumberController.dispose();
    super.dispose();
  }

  Future<void> _submit() async {
    final specialties = _specialtiesController.text.split(',').map((s) => s.trim()).where((s) => s.isNotEmpty).toList();
    if (specialties.isEmpty) {
      setState(() => _error = 'Informe ao menos uma especialidade.');
      return;
    }
    setState(() { _loading = true; _error = null; });
    final client = ref.read(AppProviders.apiClientProvider);
    final repo = ProfessionalProfileRepository(client: client);
    try {
      await repo.register(
        specialties: specialties,
        credentialNumber: _credentialNumberController.text.trim(),
        credentialBody: _credentialBody,
        credentialState: _credentialState,
      );
      if (mounted) context.go('/assinar');
    } catch (e) {
      setState(() { _error = 'Erro ao registrar.'; _loading = false; });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Tornar-se Profissional'),
        backgroundColor: const Color(0xFF172554),
        foregroundColor: Colors.white,
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(20),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            if (_error != null) ...[
              Container(
                padding: const EdgeInsets.all(10),
                decoration: BoxDecoration(color: Colors.red.shade50, borderRadius: BorderRadius.circular(8)),
                child: Text(_error!, style: TextStyle(color: Colors.red.shade700, fontSize: 13)),
              ),
              const SizedBox(height: 12),
            ],
            TextField(
              controller: _specialtiesController,
              decoration: const InputDecoration(
                labelText: 'Especialidades (separadas por vírgula)',
                border: OutlineInputBorder(),
              ),
            ),
            const SizedBox(height: 16),
            Row(
              children: [
                Expanded(
                  child: DropdownButtonFormField<String>(
                    initialValue: _credentialBody,
                    decoration: const InputDecoration(labelText: 'Conselho', border: OutlineInputBorder()),
                    items: _credentialBodies.map((b) => DropdownMenuItem(value: b, child: Text(b))).toList(),
                    onChanged: (v) => setState(() => _credentialBody = v!),
                  ),
                ),
                const SizedBox(width: 12),
                SizedBox(
                  width: 80,
                  child: DropdownButtonFormField<String>(
                    initialValue: _credentialState,
                    decoration: const InputDecoration(labelText: 'UF', border: OutlineInputBorder()),
                    items: _brStates.map((s) => DropdownMenuItem(value: s, child: Text(s))).toList(),
                    onChanged: (v) => setState(() => _credentialState = v!),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 16),
            TextField(
              controller: _credentialNumberController,
              decoration: const InputDecoration(labelText: 'Número do registro', border: OutlineInputBorder()),
            ),
            const SizedBox(height: 24),
            FilledButton(
              onPressed: _loading ? null : _submit,
              style: FilledButton.styleFrom(
                backgroundColor: const Color(0xFF4E68B7),
                shape: const StadiumBorder(),
                padding: const EdgeInsets.symmetric(vertical: 14),
              ),
              child: _loading
                  ? const SizedBox(height: 18, width: 18, child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white))
                  : const Text('Enviar para análise'),
            ),
          ],
        ),
      ),
    );
  }
}
