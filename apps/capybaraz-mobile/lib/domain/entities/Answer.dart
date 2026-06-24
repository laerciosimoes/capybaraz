class Answer {
  final String id;
  final String postId;
  final String professionalId;
  final String content;
  final DateTime createdAt;

  const Answer({
    required this.id,
    required this.postId,
    required this.professionalId,
    required this.content,
    required this.createdAt,
  });

  factory Answer.fromJson(Map<String, dynamic> json) => Answer(
        id: json['id'] as String,
        postId: json['post_id'] as String,
        professionalId: json['professional_id'] as String,
        content: json['content'] as String,
        createdAt: DateTime.parse(json['created_at'] as String),
      );
}
