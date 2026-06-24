import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import '../../../application/notifiers/FeedNotifier.dart';
import '../../../domain/entities/Post.dart';

class FeedScreen extends ConsumerWidget {
  const FeedScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final state = ref.watch(feedNotifierProvider);

    return Scaffold(
      backgroundColor: const Color(0xFFF4F4F5),
      appBar: AppBar(
        title: const Text('Capybaraz', style: TextStyle(fontWeight: FontWeight.bold)),
        backgroundColor: const Color(0xFF172554),
        foregroundColor: Colors.white,
        actions: [
          IconButton(
            icon: const Icon(Icons.person_outline),
            onPressed: () => context.push('/perfil'),
          ),
        ],
      ),
      body: RefreshIndicator(
        onRefresh: () => ref.read(feedNotifierProvider.notifier).refresh(),
        child: state.isLoading
            ? const Center(child: CircularProgressIndicator())
            : state.error != null && state.posts.isEmpty
                ? Center(
                    child: Column(
                      mainAxisSize: MainAxisSize.min,
                      children: [
                        Text(state.error!),
                        const SizedBox(height: 12),
                        FilledButton(
                          onPressed: () => ref.read(feedNotifierProvider.notifier).refresh(),
                          child: const Text('Tentar novamente'),
                        ),
                      ],
                    ),
                  )
                : NotificationListener<ScrollNotification>(
                    onNotification: (n) {
                      if (n is ScrollEndNotification &&
                          n.metrics.pixels >= n.metrics.maxScrollExtent - 200) {
                        ref.read(feedNotifierProvider.notifier).loadMore();
                      }
                      return false;
                    },
                    child: ListView.separated(
                      padding: const EdgeInsets.all(12),
                      itemCount: state.posts.length + (state.isFetchingMore ? 1 : 0),
                      separatorBuilder: (_, __) => const SizedBox(height: 8),
                      itemBuilder: (context, i) {
                        if (i == state.posts.length) {
                          return const Center(
                            child: Padding(
                              padding: EdgeInsets.all(16),
                              child: CircularProgressIndicator(),
                            ),
                          );
                        }
                        return _PostCard(
                          post: state.posts[i],
                          onTap: () => context.push('/posts/${state.posts[i].id}'),
                        );
                      },
                    ),
                  ),
      ),
      floatingActionButton: FloatingActionButton(
        backgroundColor: const Color(0xFF4E68B7),
        foregroundColor: Colors.white,
        onPressed: () => context.push('/publicar'),
        child: const Icon(Icons.edit_outlined),
      ),
    );
  }
}

class _PostCard extends StatelessWidget {
  final Post post;
  final VoidCallback onTap;

  const _PostCard({required this.post, required this.onTap});

  @override
  Widget build(BuildContext context) {
    final typeLabel = post.type == 'QUESTION' ? 'Pergunta' : 'Dica';
    final typeColor = post.type == 'QUESTION' ? const Color(0xFF1D4ED8) : const Color(0xFF166534);

    return GestureDetector(
      onTap: onTap,
      child: Container(
        padding: const EdgeInsets.all(16),
        decoration: BoxDecoration(
          color: Colors.white,
          borderRadius: BorderRadius.circular(16),
          border: Border.all(color: const Color(0xFFE4E4E7)),
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Container(
                  padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
                  decoration: BoxDecoration(
                    color: typeColor.withOpacity(0.1),
                    borderRadius: BorderRadius.circular(12),
                  ),
                  child: Text(
                    typeLabel,
                    style: TextStyle(color: typeColor, fontSize: 11, fontWeight: FontWeight.w600),
                  ),
                ),
                if (post.hasProfessionalAnswer) ...[
                  const SizedBox(width: 8),
                  const Text(
                    '✓ Prof.',
                    style: TextStyle(color: Color(0xFF4E68B7), fontSize: 11, fontWeight: FontWeight.w600),
                  ),
                ],
              ],
            ),
            if (post.title != null) ...[
              const SizedBox(height: 8),
              Text(post.title!, style: const TextStyle(fontWeight: FontWeight.w600, fontSize: 15)),
            ],
            const SizedBox(height: 6),
            Text(
              post.content,
              maxLines: 3,
              overflow: TextOverflow.ellipsis,
              style: const TextStyle(color: Color(0xFF52525B), fontSize: 13),
            ),
            const SizedBox(height: 10),
            Row(
              children: [
                _Stat(icon: '♥', count: post.likesCount),
                const SizedBox(width: 12),
                _Stat(icon: '💬', count: post.commentsCount),
                if (post.type == 'QUESTION') ...[
                  const SizedBox(width: 12),
                  _Stat(icon: '🩺', count: post.answersCount),
                ],
              ],
            ),
          ],
        ),
      ),
    );
  }
}

class _Stat extends StatelessWidget {
  final String icon;
  final int count;

  const _Stat({required this.icon, required this.count});

  @override
  Widget build(BuildContext context) {
    return Text('$icon $count', style: const TextStyle(color: Color(0xFF71717A), fontSize: 12));
  }
}
