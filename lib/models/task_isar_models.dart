import 'package:isar/isar.dart';

part 'task_isar_models.g.dart';
/// -> dart run build_runner build ->
/// -> flutter pub run build_runner build --delete-conflicting-outputs

@embedded
class UserTaskInfo {
  late int userId;

  late DateTime assignmentDate;
  DateTime? completionDate;

  UserTaskInfo();

  factory UserTaskInfo.fromJson(int userId, Map<String, dynamic> json) {
    return UserTaskInfo()
      ..userId = userId
      ..assignmentDate = DateTime.parse(json['assignment_date'])
      ..completionDate = json['completion_date'] != null
          ? DateTime.parse(json['completion_date'])
          : null;
  }
}

@collection
class NormalTask {
  Id id = Isar.autoIncrement;

  late String cabecera;
  late String cuerpo;
  late DateTime fecha;
  late int puntos;
  late int estado;
  late int periodicidad;
  late List<UserTaskInfo> users;

  NormalTask();

  factory NormalTask.fromJson(Map<String, dynamic> json) {
    final usersMap = json['users'] as Map<String, dynamic>?;

    final usersList = usersMap?.entries
        .map((e) => UserTaskInfo.fromJson(int.parse(e.key), e.value))
        .toList() ?? [];

    return NormalTask()
      ..id = json['pk'] ?? -1
      ..cabecera = json['cabecera'] ?? ''
      ..cuerpo = json['cuerpo'] ?? ''
      ..fecha = DateTime.parse(json['fecha'])
      ..puntos = json['puntos'] ?? 0
      ..estado = json['estado'] ?? 0
      ..periodicidad = json['periodicidad'] ?? 0
      ..users = usersList;
  }
}


@collection
class PunctualTask {
  Id id = Isar.autoIncrement;

  late String cabecera;
  late String cuerpo;
  late DateTime fecha;
  late DateTime fechaFin;
  late int puntos;
  late int estado;
  late String ubicacion;
  late List<UserTaskInfo> users;

  PunctualTask();

  factory PunctualTask.fromJson(Map<String, dynamic> json) {
    final usersMap = json['users'] as Map<String, dynamic>?;

    final usersList = usersMap?.entries
        .map((e) => UserTaskInfo.fromJson(int.parse(e.key), e.value))
        .toList() ?? [];

    return PunctualTask()
      ..id = json['id'] ?? -1
      ..cabecera = json['cabecera'] ?? ''
      ..cuerpo = json['cuerpo'] ?? ''
      ..fecha = DateTime.parse(json['fecha'])
      ..fechaFin = DateTime.parse(json['fecha_fin'])
      ..puntos = json['puntos'] ?? 0
      ..estado = json['estado'] ?? 0
      ..ubicacion = json['ubicacion'] ?? ''
      ..users = usersList;
  }
}


@collection
class Event {
  Id id = Isar.autoIncrement;

  late String cabecera;
  late String cuerpo;
  late DateTime fecha;
  late DateTime fechaFin;
  late int limiteIntegrantes;
  late String ubicacion;
  late int puntos;
  late int estado;
  late List<UserTaskInfo> users;

  Event();

  factory Event.fromJson(Map<String, dynamic> json) {
    final usersMap = json['users'] as Map<String, dynamic>?;

    final usersList = usersMap?.entries
        .map((e) => UserTaskInfo.fromJson(int.parse(e.key), e.value))
        .toList() ?? [];

    return Event()
      ..id = json['id'] ?? -1
      ..cabecera = json['cabecera'] ?? ''
      ..cuerpo = json['cuerpo'] ?? ''
      ..fecha = DateTime.parse(json['fecha'])
      ..fechaFin = DateTime.parse(json['fecha_fin'])
      ..limiteIntegrantes = json['limite_integrantes'] ?? 1
      ..ubicacion = json['ubicacion'] ?? ''
      ..puntos = json['puntos'] ?? 0
      ..estado = json['estado'] ?? 0
      ..users = usersList;
  }
}

