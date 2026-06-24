import '../entities/Answer.dart';

abstract class IAnswerRepository {
  Future<Answer> createAnswer({
    required String postId,
    required String content,
    required String questionAuthorId,
  });

  Future<List<Answer>> getAnswersForPost(String postId);
}
