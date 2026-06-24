import '../entities/Post.dart';
import '../entities/Comment.dart';

class FeedPage {
  final List<Post> posts;
  final String? nextCursor;
  final bool hasMore;

  const FeedPage({required this.posts, this.nextCursor, required this.hasMore});
}

abstract class IPostRepository {
  Future<List<Post>> getFeedPreview();
  Future<FeedPage> getFeed({String? cursor, int limit = 20});
  Future<Post> getPost(String postId);
  Future<Post> createPost({required String type, required String content, String? title});
  Future<void> likePost(String postId);
  Future<void> unlikePost(String postId);
  Future<Comment> addComment(String postId, String content);
}
