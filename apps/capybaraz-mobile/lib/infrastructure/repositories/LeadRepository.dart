import '../../domain/entities/Lead.dart';
import '../../domain/ports/ILeadRepository.dart';
import '../network/ApiClient.dart';

class LeadRepository implements ILeadRepository {
  final ApiClient _client;

  const LeadRepository({required ApiClient client}) : _client = client;

  @override
  Future<LeadDashboard> getLeadDashboard({String? statusFilter, String? cursor}) async {
    final params = <String, dynamic>{};
    if (statusFilter != null) params['status_filter'] = statusFilter;
    if (cursor != null) params['cursor'] = cursor;

    final response = await _client.dio.get('/leads', queryParameters: params);
    final data = response.data as Map<String, dynamic>;

    return LeadDashboard(
      leads: (data['leads'] as List).map((e) => Lead.fromJson(e as Map<String, dynamic>)).toList(),
      nextCursor: data['next_cursor'] as String?,
      hasMore: data['has_more'] as bool? ?? false,
      usedThisCycle: data['used_this_cycle'] as int,
      cycleLimit: data['cycle_limit'] as int?,
    );
  }

  @override
  Future<void> markContacted(String leadId) async {
    await _client.dio.patch('/leads/$leadId', data: {'status': 'CONTACTED'});
  }
}
