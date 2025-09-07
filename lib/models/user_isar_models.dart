import 'dart:typed_data';
import 'package:isar/isar.dart';

part 'user_isar_models.g.dart';
/// -> dart run build_runner build ->
/// -> flutter pub run build_runner build --delete-conflicting-outputs

@embedded
class UserProfile {
  late int id;

  late String nombre;
  late String apellidos;
  late String dniNiePasaporte;
  late DateTime fechaNacimiento;
  @ignore
  late Uint8List profilePicture;
  @enumerated
  late Hogar hogar;
  @enumerated
  late Tipo tipo;
  late int user;

  UserProfile();

  factory UserProfile.fromJson(Map<String, dynamic> json, {int? parentId}) {
    return UserProfile()
      ..id = parentId ?? json['id'] ?? -1
      ..nombre = json['nombre'] ?? ''
      ..apellidos = json['apellidos'] ?? ''
      ..dniNiePasaporte = json['dni_nie_pasaporte'] ?? ''
      ..fechaNacimiento = json['fecha_nacimiento'] != null
          ? DateTime.parse(json['fecha_nacimiento'])
          : DateTime(0000)
      ..profilePicture = Uint8List(0) // Update when profile pictures are handled
      ..hogar = json['hogar'] != null ? Hogar.values[json['hogar']] : Hogar.mechu
      ..tipo = json['tipo'] != null ? Tipo.values[json['tipo']] : Tipo.nna
      ..user = json['user'] ?? -1;
  }
}

@collection
class User {
  Id id = Isar.autoIncrement;

  late String accessToken;
  late String refreshToken;
  late int userId;
  late String username;
  late String email;
  @Embedded()
  UserProfile? profile;
  late DateTime dateJoined;

  User();

  factory User.fromJson(Map<String, dynamic> json) {
    final userJson = Map.of(json['user']);
    final profileJson = userJson['profile'] != null
        ? Map<String, dynamic>.from(userJson['profile'] as Map)
        : null;
    return User()
      ..id = userJson['pk'] ?? -1
      ..accessToken = json['access'] ?? ''
      ..refreshToken = json['refresh'] ?? ''
      ..userId = userJson['pk'] ?? -1
      ..username = userJson['username'] ?? ''
      ..email = userJson['email'] ?? ''
      ..profile = profileJson != null
          ? UserProfile.fromJson(profileJson, parentId: userJson['pk'] ?? -1)
          : null
      ..dateJoined = userJson['date_joined'] != null
          ? DateTime.parse(userJson['date_joined'])
          : DateTime(0);
  }
}

enum Hogar {
  pili,
  mechu,
}

enum Tipo {
  nna,
  tutor,
}

extension HogarExtension on Hogar {
  String get name {
    switch (this) {
      case Hogar.pili:
        return 'Pili Bergé';
      case Hogar.mechu:
        return 'Mechu Herrero';
    }
  }
}

extension TipoExtension on Tipo {
  String get name {
    switch (this) {
      case Tipo.nna:
        return 'NNA';
      case Tipo.tutor:
        return 'Tutor';
    }
  }
}
