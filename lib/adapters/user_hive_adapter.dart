import 'dart:typed_data';
import 'package:hive/hive.dart';
part 'user_hive_adapter.g.dart';
/// -> dart run build_runner build ->
/// -> flutter pub run build_runner build --delete-conflicting-outputs

@HiveType(typeId: 1)
class UserProfileHive extends HiveObject {
  @HiveField(0)
  int id;
  @HiveField(1)
  String nombre;
  @HiveField(2)
  String apellidos;
  @HiveField(3)
  String dni_nie_pasaporte;
  @HiveField(4)
  DateTime fecha_nacimiento;
  @HiveField(5)
  Uint8List profile_picture;
  @HiveField(6)
  HogarHive hogar;
  @HiveField(7)
  TipoHive tipo;
  @HiveField(8)
  int user;

  UserProfileHive({
    required this.id,
    required this.nombre,
    required this.apellidos,
    required this.dni_nie_pasaporte,
    required this.fecha_nacimiento,
    required this.profile_picture,
    required this.hogar,
    required this.tipo,
    required this.user
  });

  factory UserProfileHive.fromJson(json) {
    return UserProfileHive(
        id: json['id'] ?? -1,
        nombre: json['nombre'] ?? '',
        apellidos: json['apellidos'] ?? '',
        dni_nie_pasaporte: json['dni_nie_pasaporte'] ?? '',
        fecha_nacimiento: json['fecha_nacimiento'] != null ?
          DateTime.parse(json['fecha_nacimiento']) : DateTime(0000),
        profile_picture: Uint8List(0), // To change when pictures work
        hogar: json['hogar'] != null ?
          HogarHive.values[json['hogar']] : HogarHive.MECHU,
        tipo: json['tipo'] != null ?
          TipoHive.values[json['tipo']] : TipoHive.NNA,
        user: json['user'] ?? -1
    );
  }
}

@HiveType(typeId: 0)
class UserHive extends HiveObject{
  @HiveField(0)
  String accessToken;
  @HiveField(1)
  String refreshToken;
  @HiveField(2)
  int id;
  @HiveField(3)
  String username;
  @HiveField(4)
  String email;
  @HiveField(5)
  UserProfileHive profile;
  @HiveField(6)
  DateTime date_joined;

  UserHive({
    required this.accessToken,
    required this.refreshToken,
    required this.id,
    required this.username,
    required this.email,
    required this.profile,
    required this.date_joined
  });

  factory UserHive.fromJson(json) {
    Map userJson = Map.of(json['user']);
    Map profileJson = Map.of(userJson['profile']);
    return UserHive(
      accessToken: json['access'] ?? '',
      refreshToken: json['refresh'] ?? '',
      id: userJson['pk'] ?? -1,
      username: userJson['username'] ?? '',
      email: userJson['email'] ?? '',
      profile: UserProfileHive.fromJson(profileJson),
      date_joined: userJson['date_joined'] != null ?
        DateTime.parse(userJson['date_joined']) : DateTime(0000),
    );
  }
}

@HiveType(typeId: 2)
enum HogarHive {
  @HiveField(0)
  PILI,
  @HiveField(1)
  MECHU
}
extension HogarExtension on HogarHive {
  String get name {
    switch(this) {
      case HogarHive.PILI:
        return 'Pili Bergé';
      case HogarHive.MECHU:
        return 'Mechu Herrero';
    }
  }
}

@HiveType(typeId: 3)
enum TipoHive {
  @HiveField(0)
  NNA,
  @HiveField(1)
  TUTOR
}
extension TipoExtension on TipoHive {
  String get name {
    switch(this) {
      case TipoHive.NNA:
        return 'NNA';
      case TipoHive.TUTOR:
        return 'Tutor';
    }
  }
}
