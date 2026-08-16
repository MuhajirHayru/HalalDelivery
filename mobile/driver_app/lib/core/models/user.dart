import 'json_helpers.dart';

class User {
  const User({
    required this.id,
    required this.email,
    this.phone,
    this.fullName,
    this.avatar,
    this.role,
    this.status,
    this.isVerified = false,
  });

  final int id;
  final String email;
  final String? phone;
  final String? fullName;
  final String? avatar;
  final String? role;
  final String? status;
  final bool isVerified;

  String get displayName => (fullName != null && fullName!.isNotEmpty) ? fullName! : email;

  factory User.fromJson(Map<String, dynamic> json) {
    return User(
      id: toInt(json['id']),
      email: (json['email'] as String?) ?? '',
      phone: json['phone'] as String?,
      fullName: json['full_name'] as String?,
      avatar: json['avatar'] as String?,
      role: json['role'] as String?,
      status: json['status'] as String?,
      isVerified: toBool(json['is_verified']),
    );
  }

  Map<String, dynamic> toJson() => {
        'id': id,
        'email': email,
        'phone': phone,
        'full_name': fullName,
        'avatar': avatar,
        'role': role,
        'status': status,
        'is_verified': isVerified,
      };
}
