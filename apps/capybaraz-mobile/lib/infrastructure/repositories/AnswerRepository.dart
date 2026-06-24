import '../../domain/entities/Answer.dart';
import '../../domain/ports/IAnswerRepository.dart';
import '../network/ApiClient.dart';

class AnswerRepository implements IAnswerRepository {
  final ApiClient _client;

  const AnswerRepository({required ApiClient client}) : _client = client;

  @override
  Future<Answer> createAnswer({
    required String postId,
    required String content,
    required String questionAuthorId,
  }) async {
    final response = await _client.dio.post(
      '/posts/$postId/answers',
      data: {'content': content, 'question_author_id': questionAuthorId},
    );
    return Answer.fromJson(response.data as Map<String, dynamic>);
  }

  @override
  Future<List<Answer>> getAnswersForPost(String postId) async {
    final response = await _client.dio.get('/posts/$postId/answers');
    final list = response.data as List;
    return list.map((e) => Answer.fromJson(e as Map<String, dynamic>)).toList();
  }
}
