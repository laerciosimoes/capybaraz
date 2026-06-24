import '../entities/Lead.dart';

abstract class ILeadRepository {
  Future<LeadDashboard> getLeadDashboard({String? statusFilter, String? cursor});
  Future<void> markContacted(String leadId);
}

class LeadDashboard {
  final List<Lead> leads;
  final String? nextCursor;
  final bool hasMore;
  final int usedThisCycle;
  final int? cycleLimit;

  const LeadDashboard({
    required this.leads,
    this.nextCursor,
    required this.hasMore,
    required this.usedThisCycle,
    this.cycleLimit,
  });
}
