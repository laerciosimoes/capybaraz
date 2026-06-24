import '../../domain/entities/Announcement.dart';
import '../../domain/ports/IAnnouncementRepository.dart';
import '../network/ApiClient.dart';

class AnnouncementRepository implements IAnnouncementRepository {
  final ApiClient _client;

  const AnnouncementRepository({required ApiClient client}) : _client = client;

  @override
  Future<List<Announcement>> getMyAnnouncements() async {
    final response = await _client.dio.get('/announcements/mine');
    final list = response.data as List;
    return list.map((e) => Announcement.fromJson(e as Map<String, dynamic>)).toList();
  }

  @override
  Future<Announcement> createAnnouncement({
    required String type,
    required String title,
    required String content,
    String? externalUrl,
    String? expiresAt,
  }) async {
    final body = <String, dynamic>{'type': type, 'title': title, 'content': content};
    if (externalUrl != null) body['external_url'] = externalUrl;
    if (expiresAt != null) body['expires_at'] = expiresAt;
    final response = await _client.dio.post('/announcements', data: body);
    return Announcement.fromJson(response.data as Map<String, dynamic>);
  }

  @override
  Future<String?> registerClick(String announcementId) async {
    final response = await _client.dio.post('/announcements/$announcementId/click');
    return (response.data as Map<String, dynamic>)['external_url'] as String?;
  }
}
