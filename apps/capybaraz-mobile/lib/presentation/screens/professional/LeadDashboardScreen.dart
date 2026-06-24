import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../../infrastructure/repositories/LeadRepository.dart';
import '../../../domain/entities/Lead.dart';
import '../../../domain/ports/ILeadRepository.dart';
import '../../../composition_root/AppProviders.dart';

class LeadDashboardScreen extends ConsumerStatefulWidget {
  const LeadDashboardScreen({super.key});

  @override
  ConsumerState<LeadDashboardScreen> createState() => _LeadDashboardScreenState();
}

class _LeadDashboardScreenState extends ConsumerState<LeadDashboardScreen> {
  LeadDashboard? _dashboard;
  bool _loading = true;
  String? _error;
  String? _activeFilter;

  @override
  void initState() {
    super.initState();
    _loadLeads();
  }

  Future<void> _loadLeads({String? statusFilter}) async {
    setState(() { _loading = true; _error = null; });
    final client = ref.read(AppProviders.apiClientProvider);
    final repo = LeadRepository(client: client);
    try {
      final data = await repo.getLeadDashboard(statusFilter: statusFilter);
      setState(() { _dashboard = data; _loading = false; });
    } catch (e) {
      setState(() { _error = 'Erro ao carregar leads.'; _loading = false; });
    }
  }

  Future<void> _markContacted(String leadId) async {
    final client = ref.read(AppProviders.apiClientProvider);
    final repo = LeadRepository(client: client);
    try {
      await repo.markContacted(leadId);
      setState(() {
        final leads = _dashboard!.leads.map((l) => l.id == leadId
            ? Lead(
                id: l.id,
                source: l.source,
                status: 'CONTACTED',
                postId: l.postId,
                announcementId: l.announcementId,
                cycleStart: l.cycleStart,
                createdAt: l.createdAt,
              )
            : l).toList();
        _dashboard = LeadDashboard(
          leads: leads,
          nextCursor: _dashboard!.nextCursor,
          hasMore: _dashboard!.hasMore,
          usedThisCycle: _dashboard!.usedThisCycle,
          cycleLimit: _dashboard!.cycleLimit,
        );
      });
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Erro ao atualizar lead.')),
        );
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Meus Leads'),
        backgroundColor: const Color(0xFF172554),
        foregroundColor: Colors.white,
      ),
      body: _loading
          ? const Center(child: CircularProgressIndicator())
          : _error != null
              ? Center(child: Text(_error!))
              : _buildContent(),
    );
  }

  Widget _buildContent() {
    final d = _dashboard!;
    final limit = d.cycleLimit;

    return RefreshIndicator(
      onRefresh: () => _loadLeads(statusFilter: _activeFilter),
      child: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          _buildQuotaBanner(d.usedThisCycle, limit),
          const SizedBox(height: 16),
          _buildFilterRow(),
          const SizedBox(height: 12),
          if (d.leads.isEmpty)
            const Padding(
              padding: EdgeInsets.only(top: 40),
              child: Center(child: Text('Nenhum lead encontrado.', style: TextStyle(color: Colors.grey))),
            )
          else
            ...d.leads.map((lead) => _buildLeadCard(lead)),
        ],
      ),
    );
  }

  Widget _buildQuotaBanner(int used, int? limit) {
    final isUnlimited = limit == null;
    final pct = isUnlimited ? 0.0 : (used / limit).clamp(0.0, 1.0);
    final isNearLimit = !isUnlimited && pct >= 0.8;

    return Container(
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: isNearLimit ? const Color(0xFFFFFBEB) : const Color(0xFFF4F4F5),
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: isNearLimit ? const Color(0xFFF59E0B) : const Color(0xFFE4E4E7)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              const Text('Leads este ciclo', style: TextStyle(fontWeight: FontWeight.w600, fontSize: 14)),
              Text(
                isUnlimited ? '$used (ilimitado)' : '$used / $limit',
                style: TextStyle(
                  fontWeight: FontWeight.w600,
                  fontSize: 13,
                  color: isNearLimit ? const Color(0xFFB45309) : const Color(0xFF4E68B7),
                ),
              ),
            ],
          ),
          if (!isUnlimited) ...[
            const SizedBox(height: 8),
            ClipRRect(
              borderRadius: BorderRadius.circular(4),
              child: LinearProgressIndicator(
                value: pct,
                backgroundColor: const Color(0xFFE4E4E7),
                color: isNearLimit ? const Color(0xFFF59E0B) : const Color(0xFF4E68B7),
                minHeight: 6,
              ),
            ),
          ],
        ],
      ),
    );
  }

  Widget _buildFilterRow() {
    final filters = [
      (null, 'Todos'),
      ('NEW', 'Novos'),
      ('CONTACTED', 'Contactados'),
    ];

    return SingleChildScrollView(
      scrollDirection: Axis.horizontal,
      child: Row(
        children: filters.map(((String?, String) f) {
          final isActive = _activeFilter == f.$1;
          return Padding(
            padding: const EdgeInsets.only(right: 8),
            child: FilterChip(
              label: Text(f.$2),
              selected: isActive,
              onSelected: (_) {
                setState(() => _activeFilter = f.$1);
                _loadLeads(statusFilter: f.$1);
              },
              selectedColor: const Color(0xFF172554),
              labelStyle: TextStyle(color: isActive ? Colors.white : Colors.black),
            ),
          );
        }).toList(),
      ),
    );
  }

  Widget _buildLeadCard(Lead lead) {
    final sourceLabel = lead.source == 'ANSWER' ? 'Resposta a pergunta' : 'Clique em anúncio';

    return Card(
      margin: const EdgeInsets.only(bottom: 8),
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
      child: Padding(
        padding: const EdgeInsets.all(12),
        child: Row(
          children: [
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    children: [
                      Container(
                        padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 2),
                        decoration: BoxDecoration(
                          color: lead.isNew ? const Color(0xFFEFF6FF) : const Color(0xFFF0FDF4),
                          borderRadius: BorderRadius.circular(12),
                        ),
                        child: Text(
                          lead.isNew ? 'Novo' : 'Contactado',
                          style: TextStyle(
                            fontSize: 11,
                            fontWeight: FontWeight.w600,
                            color: lead.isNew ? const Color(0xFF1D4ED8) : const Color(0xFF15803D),
                          ),
                        ),
                      ),
                      const SizedBox(width: 6),
                      Text(sourceLabel, style: const TextStyle(fontSize: 11, color: Color(0xFF71717A))),
                    ],
                  ),
                  const SizedBox(height: 4),
                  Text(
                    '${lead.createdAt.day.toString().padLeft(2, '0')}/${lead.createdAt.month.toString().padLeft(2, '0')}/${lead.createdAt.year}',
                    style: const TextStyle(fontSize: 12, color: Color(0xFF71717A)),
                  ),
                ],
              ),
            ),
            if (lead.isNew)
              TextButton(
                onPressed: () => _markContacted(lead.id),
                style: TextButton.styleFrom(foregroundColor: const Color(0xFF4E68B7)),
                child: const Text('Contactar', style: TextStyle(fontSize: 12)),
              ),
          ],
        ),
      ),
    );
  }
}
