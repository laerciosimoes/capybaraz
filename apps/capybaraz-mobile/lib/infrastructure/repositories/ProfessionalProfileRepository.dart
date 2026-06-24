import '../../domain/entities/ProfessionalProfile.dart';
import '../network/ApiClient.dart';

class ProfessionalProfileRepository {
  final ApiClient _client;

  const ProfessionalProfileRepository({required ApiClient client}) : _client = client;

  Future<ProfessionalProfile> register({
    required List<String> specialties,
    required String credentialNumber,
    required String credentialBody,
    required String credentialState,
    String? website,
    String? linkedin,
  }) async {
    final response = await _client.dio.post('/professionals/register', data: {
      'specialties': specialties,
      'credential_number': credentialNumber,
      'credential_body': credentialBody,
      'credential_state': credentialState,
      if (website != null) 'website': website,
      if (linkedin != null) 'linkedin': linkedin,
    });
    return ProfessionalProfile.fromJson(response.data as Map<String, dynamic>);
  }

  Future<ProfessionalProfile?> getMyProfile(String userId) async {
    try {
      final response = await _client.dio.get('/professionals/$userId');
      return ProfessionalProfile.fromJson(response.data as Map<String, dynamic>);
    } catch (_) {
      return null;
    }
  }
}
