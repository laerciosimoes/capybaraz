import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../../application/notifiers/FeedNotifier.dart';
import '../../../domain/entities/Answer.dart';
import '../../../domain/entities/Comment.dart';
import '../../../domain/entities/Post.dart';
import '../../../infrastructure/repositories/AnswerRepository.dart';
import '../../../composition_root/AppProviders.dart';

class PostDetailScreen extends ConsumerStatefulWidget {
  final String postId;
  final bool isProfessional;

  const PostDetailScreen({
    super.key,
    required this.postId,
    this.isProfessional = false,
  });

  @override
  ConsumerState<PostDetailScreen> createState() => _PostDetailScreenState();
}

class _PostDetailScreenState extends ConsumerState<PostDetailScreen> {
  Post? _post;
  List<Comment> _comments = [];
  List<Answer> _answers = [];
  bool _loading = true;
  String? _error;
  final _commentController = TextEditingController();
  final _answerController = TextEditingController();
  bool _commenting = false;
  bool _answering = false;

  @override
  void initState() {
    super.initState();
    _loadPost();
  }

  @override
  void dispose() {
    _commentController.dispose();
    _answerController.dispose();
    super.dispose();
  }

  Future<void> _loadPost() async {
    final repo = ref.read(postRepositoryProvider);
    try {
      final post = await repo.getPost(widget.postId);
      setState(() { _post = post; _loading = false; });
    } catch (e) {
      setState(() { _error = 'Erro ao carregar post.'; _loading = false; });
    }
  }

  Future<void> _submitComment() async {
    if (_commentController.text.trim().isEmpty) return;
    setState(() => _commenting = true);
    final repo = ref.read(postRepositoryProvider);
    try {
      final comment = await repo.addComment(widget.postId, _commentController.text.trim());
      setState(() {
        _comments = [..._comments, comment];
        _commenting = false;
      });
      _commentController.clear();
    } catch (e) {
      setState(() => _commenting = false);
    }
  }

  Future<void> _submitAnswer() async {
    final content = _answerController.text.trim();
    if (content.isEmpty || _post == null) return;
    setState(() => _answering = true);
    final client = ref.read(AppProviders.apiClientProvider);
    final answerRepo = AnswerRepository(client: client);
    try {
      final answer = await answerRepo.createAnswer(
        postId: widget.postId,
        content: content,
        questionAuthorId: _post!.userId,
      );
      setState(() {
        _answers = [..._answers, answer];
        _answering = false;
      });
      _answerController.clear();
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Orientação enviada com sucesso!')),
        );
      }
    } catch (e) {
      setState(() => _answering = false);
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Erro ao enviar orientação.')),
        );
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Post'),
        backgroundColor: const Color(0xFF172554),
        foregroundColor: Colors.white,
      ),
      body: _loading
          ? const Center(child: CircularProgressIndicator())
          : _error != null
              ? Center(child: Text(_error!))
              : _buildContent(),
    );
  }

  Widget _buildContent() {
    final post = _post!;
    final typeLabel = post.type == 'QUESTION' ? 'Pergunta' : 'Dica';
    final canAnswer = widget.isProfessional && post.type == 'QUESTION';

    return Column(
      children: [
        Expanded(
          child: ListView(
            padding: const EdgeInsets.all(16),
            children: [
              Container(
                padding: const EdgeInsets.all(16),
                decoration: BoxDecoration(
                  color: Colors.white,
                  borderRadius: BorderRadius.circular(16),
                  border: Border.all(color: const Color(0xFFE4E4E7)),
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      typeLabel,
                      style: const TextStyle(fontSize: 12, color: Color(0xFF4E68B7), fontWeight: FontWeight.w600),
                    ),
                    if (post.title != null) ...[
                      const SizedBox(height: 8),
                      Text(post.title!, style: const TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
                    ],
                    const SizedBox(height: 8),
                    Text(post.content, style: const TextStyle(fontSize: 15, color: Color(0xFF3F3F46))),
                    const SizedBox(height: 12),
                    Row(
                      children: [
                        Text('♥ ${post.likesCount}', style: const TextStyle(color: Color(0xFF71717A), fontSize: 13)),
                        const SizedBox(width: 12),
                        Text('💬 ${post.commentsCount}', style: const TextStyle(color: Color(0xFF71717A), fontSize: 13)),
                        if (post.type == 'QUESTION') ...[
                          const SizedBox(width: 12),
                          Text('🩺 ${post.answersCount}', style: const TextStyle(color: Color(0xFF71717A), fontSize: 13)),
                        ],
                      ],
                    ),
                  ],
                ),
              ),

              if (_answers.isNotEmpty) ...[
                const SizedBox(height: 16),
                const Text('Orientações Profissionais', style: TextStyle(fontWeight: FontWeight.w600, fontSize: 15, color: Color(0xFF172554))),
                const SizedBox(height: 8),
                ..._answers.map((a) => Container(
                  margin: const EdgeInsets.only(bottom: 8),
                  padding: const EdgeInsets.all(12),
                  decoration: BoxDecoration(
                    color: const Color(0xFFEFF6FF),
                    borderRadius: BorderRadius.circular(12),
                    border: Border.all(color: const Color(0xFF4E68B7).withOpacity(0.3)),
                  ),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      const Text('🩺 Profissional de Saúde', style: TextStyle(fontSize: 11, color: Color(0xFF4E68B7), fontWeight: FontWeight.w600)),
                      const SizedBox(height: 4),
                      Text(a.content, style: const TextStyle(fontSize: 13)),
                    ],
                  ),
                )),
              ],

              const SizedBox(height: 16),
              Text('Comentários (${_comments.length})', style: const TextStyle(fontWeight: FontWeight.w600, fontSize: 15)),
              const SizedBox(height: 8),
              ..._comments.map((c) => Container(
                margin: const EdgeInsets.only(bottom: 8),
                padding: const EdgeInsets.all(12),
                decoration: BoxDecoration(
                  color: const Color(0xFFF4F4F5),
                  borderRadius: BorderRadius.circular(12),
                ),
                child: Text(c.content, style: const TextStyle(fontSize: 13)),
              )),

              if (canAnswer) ...[
                const SizedBox(height: 16),
                const Text('Enviar Orientação', style: TextStyle(fontWeight: FontWeight.w600, fontSize: 15, color: Color(0xFF172554))),
                const SizedBox(height: 8),
                TextField(
                  controller: _answerController,
                  maxLines: 4,
                  decoration: InputDecoration(
                    hintText: 'Compartilhe sua orientação profissional...',
                    filled: true,
                    fillColor: Colors.white,
                    border: OutlineInputBorder(
                      borderRadius: BorderRadius.circular(12),
                      borderSide: const BorderSide(color: Color(0xFF4E68B7)),
                    ),
                  ),
                ),
                const SizedBox(height: 8),
                Align(
                  alignment: Alignment.centerRight,
                  child: ElevatedButton(
                    onPressed: _answering ? null : _submitAnswer,
                    style: ElevatedButton.styleFrom(
                      backgroundColor: const Color(0xFF4E68B7),
                      foregroundColor: Colors.white,
                      shape: const StadiumBorder(),
                    ),
                    child: _answering
                        ? const SizedBox(width: 18, height: 18, child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white))
                        : const Text('Enviar Orientação'),
                  ),
                ),
              ],
            ],
          ),
        ),
        Container(
          padding: EdgeInsets.fromLTRB(12, 8, 12, MediaQuery.of(context).viewInsets.bottom + 8),
          decoration: const BoxDecoration(
            color: Colors.white,
            border: Border(top: BorderSide(color: Color(0xFFE4E4E7))),
          ),
          child: Row(
            children: [
              Expanded(
                child: TextField(
                  controller: _commentController,
                  decoration: InputDecoration(
                    hintText: 'Adicionar comentário...',
                    filled: true,
                    fillColor: const Color(0xFFF4F4F5),
                    border: OutlineInputBorder(
                      borderRadius: BorderRadius.circular(24),
                      borderSide: BorderSide.none,
                    ),
                    contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 10),
                  ),
                ),
              ),
              const SizedBox(width: 8),
              IconButton(
                onPressed: _commenting ? null : _submitComment,
                icon: _commenting
                    ? const SizedBox(width: 20, height: 20, child: CircularProgressIndicator(strokeWidth: 2))
                    : const Icon(Icons.send_rounded),
                color: const Color(0xFF4E68B7),
              ),
            ],
          ),
        ),
      ],
    );
  }
}
