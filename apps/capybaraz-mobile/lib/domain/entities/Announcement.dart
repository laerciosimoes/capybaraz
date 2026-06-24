class Announcement {
  final String id;
  final String professionalId;
  final String type;
  final String title;
  final String content;
  final String? externalUrl;
  final String status;
  final int clickCount;
  final DateTime createdAt;

  const Announcement({
    required this.id,
    required this.professionalId,
    required this.type,
    required this.title,
    required this.content,
    this.externalUrl,
    required this.status,
    required this.clickCount,
    required this.createdAt,
  });

  factory Announcement.fromJson(Map<String, dynamic> json) => Announcement(
        id: json['id'] as String,
        professionalId: json['professional_id'] as String,
        type: json['type'] as String,
        title: json['title'] as String,
        content: json['content'] as String,
        externalUrl: json['external_url'] as String?,
        status: json['status'] as String,
        clickCount: json['click_count'] as int? ?? 0,
        createdAt: DateTime.parse(json['created_at'] as String),
      );

  bool get isActive => status == 'ACTIVE';
}
