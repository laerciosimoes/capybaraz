import '../../domain/entities/UserProfile.dart';
import '../../domain/ports/IUserProfileRepository.dart';
import '../network/ApiClient.dart';

class UserProfileRepository implements IUserProfileRepository {
  final ApiClient _client;

  const UserProfileRepository({required ApiClient client}) : _client = client;

  @override
  Future<UserProfile> getMyProfile() async {
    final response = await _client.dio.get('/profile/me');
    return UserProfile.fromJson(response.data as Map<String, dynamic>);
  }

  @override
  Future<UserProfile> getProfileById(String userId) async {
    final response = await _client.dio.get('/profile/$userId');
    return UserProfile.fromJson(response.data as Map<String, dynamic>);
  }

  @override
  Future<UserProfile> updateProfile({
    String? displayName,
    String? bio,
    String? avatarUrl,
    List<String>? healthInterests,
    bool? isPublic,
  }) async {
    final body = <String, dynamic>{};
    if (displayName != null) body['display_name'] = displayName;
    if (bio != null) body['bio'] = bio;
    if (avatarUrl != null) body['avatar_url'] = avatarUrl;
    if (healthInterests != null) body['health_interests'] = healthInterests;
    if (isPublic != null) body['is_public'] = isPublic;

    final response = await _client.dio.put('/profile/me', data: body);
    return UserProfile.fromJson(response.data as Map<String, dynamic>);
  }

  @override
  Future<UserProfile> createProfile({
    required String displayName,
    String? bio,
    String? avatarUrl,
    List<String>? healthInterests,
  }) async {
    final response = await _client.dio.post('/profile', data: {
      'display_name': displayName,
      if (bio != null) 'bio': bio,
      if (avatarUrl != null) 'avatar_url': avatarUrl,
      'health_interests': healthInterests ?? [],
    });
    return UserProfile.fromJson(response.data as Map<String, dynamic>);
  }
}
