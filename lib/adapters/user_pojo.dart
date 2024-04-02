import 'dart:typed_data';

class UserProfile {
  int? id;
  String? nombre;
  String? apellidos;
  String? dni_nie_pasaporte;
  DateTime? fecha_nacimiento;
  Uint8List? profile_picture;
  Hogar? hogar;
  Tipo? tipo;
  int? user;

  UserProfile({
    this.id,
    this.nombre,
    this.apellidos,
    this.dni_nie_pasaporte,
    this.fecha_nacimiento,
    this.profile_picture,
    this.hogar,
    this.tipo,
    this.user
  });
  
  factory UserProfile.fromJson(json) {
    return UserProfile(
      id: json['id'],
      nombre: json['nombre'],
      apellidos: json['apellidos'],
      dni_nie_pasaporte: json['dni_nie_pasaporte'],
      fecha_nacimiento: DateTime.parse(json['fecha_nacimiento']),
      profile_picture: null,
      hogar: Hogar.values[json['hogar']],
      tipo: Tipo.values[json['tipo']],
      user: json['user']
    );
  }
}

class User {
  String? accessToken;
  String? refreshToken;
  int? id;
  String? username;
  String? email;
  UserProfile? profile;
  DateTime? date_joined;

  User({
    this.accessToken,
    this.refreshToken,
    this.id,
    this.username,
    this.email,
    this.profile,
    this.date_joined
  });

  factory User.fromJson(json) {
    Map userJson = Map.of(json['user']);
    Map profileJson = Map.of(userJson['profile']);
    String dateJoined = userJson['date_joined'] ?? DateTime.now();
    return User(
      accessToken: json['access'],
      refreshToken: json['refresh'],
      id: userJson['pk'],
      username: userJson['username'],
      email: userJson['email'],
      profile: UserProfile.fromJson(profileJson),
      date_joined: DateTime.parse(dateJoined),
    );
  }
}

enum Hogar {
  PILI,
  MECHU
}
extension HogarExtension on Hogar {
  String get name {
    switch(this) {
      case Hogar.PILI:
        return 'Pili Bergé';
      case Hogar.MECHU:
        return 'Mechu Herrero';
    }
  }
}

enum Tipo {
  NNA,
  TUTOR
}
extension TipoExtension on Tipo {
  String get name {
    switch(this) {
      case Tipo.NNA:
        return 'NNA';
      case Tipo.TUTOR:
        return 'Tutor';
    }
  }
}
