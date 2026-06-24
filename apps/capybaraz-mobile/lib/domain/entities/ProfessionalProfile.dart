class ProfessionalProfile {
  final String id;
  final String userId;
  final List<String> specialties;
  final String credentialNumber;
  final String credentialBody;
  final String credentialState;
  final String verificationStatus;
  final String subscriptionTier;
  final String? website;
  final String? linkedin;
  final DateTime? verifiedAt;
  final DateTime createdAt;

  const ProfessionalProfile({
    required this.id,
    required this.userId,
    required this.specialties,
    required this.credentialNumber,
    required this.credentialBody,
    required this.credentialState,
    required this.verificationStatus,
    required this.subscriptionTier,
    this.website,
    this.linkedin,
    this.verifiedAt,
    required this.createdAt,
  });

  bool get isVerified => verificationStatus == 'VERIFIED';
  bool get isPending => verificationStatus == 'PENDING';
  bool get hasActiveSubscription => subscriptionTier != 'NONE';

  factory ProfessionalProfile.fromJson(Map<String, dynamic> json) {
    return ProfessionalProfile(
      id: json['id'] as String,
      userId: json['user_id'] as String,
      specialties: List<String>.from(json['specialties'] as List),
      credentialNumber: json['credential_number'] as String,
      credentialBody: json['credential_body'] as String,
      credentialState: json['credential_state'] as String,
      verificationStatus: json['verification_status'] as String,
      subscriptionTier: json['subscription_tier'] as String,
      website: json['website'] as String?,
      linkedin: json['linkedin'] as String?,
      verifiedAt: json['verified_at'] != null ? DateTime.parse(json['verified_at'] as String) : null,
      createdAt: DateTime.parse(json['created_at'] as String),
    );
  }
}
