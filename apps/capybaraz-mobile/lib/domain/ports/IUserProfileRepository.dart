import '../entities/UserProfile.dart';

abstract class IUserProfileRepository {
  Future<UserProfile> getMyProfile();
  Future<UserProfile> getProfileById(String userId);
  Future<UserProfile> updateProfile({
    String? displayName,
    String? bio,
    String? avatarUrl,
    List<String>? healthInterests,
    bool? isPublic,
  });
  Future<UserProfile> createProfile({
    required String displayName,
    String? bio,
    String? avatarUrl,
    List<String>? healthInterests,
  });
}
