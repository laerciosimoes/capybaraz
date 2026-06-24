class Post {
  final String id;
  final String userId;
  final String type;
  final String? title;
  final String content;
  final String status;
  final int likesCount;
  final int commentsCount;
  final int answersCount;
  final bool hasProfessionalAnswer;
  final double feedScore;
  final DateTime createdAt;
  final DateTime updatedAt;

  const Post({
    required this.id,
    required this.userId,
    required this.type,
    this.title,
    required this.content,
    required this.status,
    required this.likesCount,
    required this.commentsCount,
    required this.answersCount,
    required this.hasProfessionalAnswer,
    required this.feedScore,
    required this.createdAt,
    required this.updatedAt,
  });

  factory Post.fromJson(Map<String, dynamic> json) {
    return Post(
      id: json['id'] as String,
      userId: json['user_id'] as String,
      type: json['type'] as String,
      title: json['title'] as String?,
      content: json['content'] as String,
      status: json['status'] as String,
      likesCount: (json['likes_count'] as num).toInt(),
      commentsCount: (json['comments_count'] as num).toInt(),
      answersCount: (json['answers_count'] as num).toInt(),
      hasProfessionalAnswer: json['has_professional_answer'] as bool,
      feedScore: (json['feed_score'] as num).toDouble(),
      createdAt: DateTime.parse(json['created_at'] as String),
      updatedAt: DateTime.parse(json['updated_at'] as String),
    );
  }
}
