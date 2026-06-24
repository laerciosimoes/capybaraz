class Lead {
  final String id;
  final String source;
  final String status;
  final String? postId;
  final String? announcementId;
  final String cycleStart;
  final DateTime createdAt;

  const Lead({
    required this.id,
    required this.source,
    required this.status,
    this.postId,
    this.announcementId,
    required this.cycleStart,
    required this.createdAt,
  });

  factory Lead.fromJson(Map<String, dynamic> json) => Lead(
        id: json['id'] as String,
        source: json['source'] as String,
        status: json['status'] as String,
        postId: json['post_id'] as String?,
        announcementId: json['announcement_id'] as String?,
        cycleStart: json['cycle_start'] as String,
        createdAt: DateTime.parse(json['created_at'] as String),
      );

  bool get isNew => status == 'NEW';
  bool get isContacted => status == 'CONTACTED';
}
