import '../entities/Announcement.dart';

abstract class IAnnouncementRepository {
  Future<List<Announcement>> getMyAnnouncements();
  Future<Announcement> createAnnouncement({
    required String type,
    required String title,
    required String content,
    String? externalUrl,
    String? expiresAt,
  });
  Future<String?> registerClick(String announcementId);
}
