import '../../domain/entities/Post.dart';
import '../../domain/entities/Comment.dart';
import '../../domain/ports/IPostRepository.dart';
import '../network/ApiClient.dart';

class PostRepository implements IPostRepository {
  final ApiClient _client;

  const PostRepository({required ApiClient client}) : _client = client;

  @override
  Future<List<Post>> getFeedPreview() async {
    final response = await _client.dio.get('/feed/preview');
    final data = response.data as Map<String, dynamic>;
    return (data['posts'] as List).map((e) => Post.fromJson(e as Map<String, dynamic>)).toList();
  }

  @override
  Future<FeedPage> getFeed({String? cursor, int limit = 20}) async {
    final params = <String, dynamic>{'limit': limit};
    if (cursor != null) params['cursor'] = cursor;
    final response = await _client.dio.get('/feed', queryParameters: params);
    final data = response.data as Map<String, dynamic>;
    return FeedPage(
      posts: (data['posts'] as List).map((e) => Post.fromJson(e as Map<String, dynamic>)).toList(),
      nextCursor: data['next_cursor'] as String?,
      hasMore: data['has_more'] as bool? ?? false,
    );
  }

  @override
  Future<Post> getPost(String postId) async {
    final response = await _client.dio.get('/posts/$postId');
    return Post.fromJson(response.data as Map<String, dynamic>);
  }

  @override
  Future<Post> createPost({required String type, required String content, String? title}) async {
    final body = <String, dynamic>{'type': type, 'content': content};
    if (title != null) body['title'] = title;
    final response = await _client.dio.post('/posts', data: body);
    return Post.fromJson(response.data as Map<String, dynamic>);
  }

  @override
  Future<void> likePost(String postId) async {
    await _client.dio.post('/posts/$postId/likes');
  }

  @override
  Future<void> unlikePost(String postId) async {
    await _client.dio.delete('/posts/$postId/likes');
  }

  @override
  Future<Comment> addComment(String postId, String content) async {
    final response = await _client.dio.post(
      '/posts/$postId/comments',
      data: {'content': content},
    );
    return Comment.fromJson(response.data as Map<String, dynamic>);
  }
}
