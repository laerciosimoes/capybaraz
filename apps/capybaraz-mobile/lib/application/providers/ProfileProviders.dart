import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../domain/entities/UserProfile.dart';
import '../../infrastructure/repositories/UserProfileRepository.dart';
import '../../composition_root/AppProviders.dart';

final userProfileRepositoryProvider = Provider<UserProfileRepository>((ref) {
  final client = ref.watch(AppProviders.apiClientProvider);
  return UserProfileRepository(client: client);
});

final myProfileProvider = FutureProvider<UserProfile>((ref) async {
  final repo = ref.watch(userProfileRepositoryProvider);
  return repo.getMyProfile();
});
