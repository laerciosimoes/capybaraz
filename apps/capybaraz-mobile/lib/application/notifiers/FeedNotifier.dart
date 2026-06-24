import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../domain/entities/Post.dart';
import '../../infrastructure/repositories/PostRepository.dart';
import '../../composition_root/AppProviders.dart';

class FeedState {
  final List<Post> posts;
  final bool isLoading;
  final bool isFetchingMore;
  final bool hasMore;
  final String? nextCursor;
  final String? error;

  const FeedState({
    this.posts = const [],
    this.isLoading = false,
    this.isFetchingMore = false,
    this.hasMore = true,
    this.nextCursor,
    this.error,
  });

  FeedState copyWith({
    List<Post>? posts,
    bool? isLoading,
    bool? isFetchingMore,
    bool? hasMore,
    String? nextCursor,
    String? error,
  }) {
    return FeedState(
      posts: posts ?? this.posts,
      isLoading: isLoading ?? this.isLoading,
      isFetchingMore: isFetchingMore ?? this.isFetchingMore,
      hasMore: hasMore ?? this.hasMore,
      nextCursor: nextCursor ?? this.nextCursor,
      error: error,
    );
  }
}

class FeedNotifier extends StateNotifier<FeedState> {
  final PostRepository _repo;

  FeedNotifier(this._repo) : super(const FeedState());

  Future<void> loadFirst() async {
    state = state.copyWith(isLoading: true, error: null);
    try {
      final page = await _repo.getFeed();
      state = FeedState(
        posts: page.posts,
        isLoading: false,
        hasMore: page.hasMore,
        nextCursor: page.nextCursor,
      );
    } catch (e) {
      state = state.copyWith(isLoading: false, error: 'Erro ao carregar o feed.');
    }
  }

  Future<void> loadMore() async {
    if (!state.hasMore || state.isFetchingMore) return;
    state = state.copyWith(isFetchingMore: true);
    try {
      final page = await _repo.getFeed(cursor: state.nextCursor);
      state = state.copyWith(
        posts: [...state.posts, ...page.posts],
        isFetchingMore: false,
        hasMore: page.hasMore,
        nextCursor: page.nextCursor,
      );
    } catch (e) {
      state = state.copyWith(isFetchingMore: false, error: 'Erro ao carregar mais posts.');
    }
  }

  Future<void> refresh() => loadFirst();
}

final postRepositoryProvider = Provider<PostRepository>((ref) {
  final client = ref.watch(AppProviders.apiClientProvider);
  return PostRepository(client: client);
});

final feedNotifierProvider = StateNotifierProvider<FeedNotifier, FeedState>((ref) {
  final repo = ref.watch(postRepositoryProvider);
  return FeedNotifier(repo)..loadFirst();
});
