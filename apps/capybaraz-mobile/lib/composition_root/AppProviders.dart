import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import '../infrastructure/network/ApiClient.dart';
import '../presentation/screens/auth/LoginScreen.dart';
import '../presentation/screens/auth/RegisterScreen.dart';
import '../presentation/screens/feed/FeedScreen.dart';
import '../presentation/screens/posts/PostDetailScreen.dart';
import '../presentation/screens/posts/PostComposerScreen.dart';
import '../presentation/screens/profile/ProfileScreen.dart';

const String _apiBaseUrl = String.fromEnvironment(
  'API_BASE_URL',
  defaultValue: 'http://localhost:80/api/capybaraz',
);

class AppProviders {
  AppProviders._();

  static final apiClientProvider = Provider<ApiClient>((ref) {
    return ApiClient(baseUrl: _apiBaseUrl);
  });

  static final routerProvider = Provider<GoRouter>((ref) {
    return GoRouter(
      initialLocation: '/feed',
      routes: [
        GoRoute(
          path: '/feed',
          builder: (context, state) => const FeedScreen(),
        ),
        GoRoute(
          path: '/login',
          builder: (context, state) => const LoginScreen(),
        ),
        GoRoute(
          path: '/cadastro',
          builder: (context, state) => const RegisterScreen(),
        ),
        GoRoute(
          path: '/perfil',
          builder: (context, state) => const ProfileScreen(),
        ),
        GoRoute(
          path: '/posts/:id',
          builder: (context, state) => PostDetailScreen(postId: state.pathParameters['id']!),
        ),
        GoRoute(
          path: '/publicar',
          builder: (context, state) => const PostComposerScreen(),
        ),
      ],
    );
  });
}
