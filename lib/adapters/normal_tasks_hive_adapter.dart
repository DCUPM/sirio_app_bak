import 'package:hive/hive.dart';
import 'package:prueba_adobe/adapters/user_task_info_adapter.dart';
part 'normal_tasks_hive_adapter.g.dart';

@HiveType(typeId: 6)
class NormalTaskHive extends HiveObject {
  @HiveField(0)
  int id;

  @HiveField(1)
  String cabecera;

  @HiveField(2)
  String cuerpo;

  @HiveField(3)
  DateTime fecha;

  @HiveField(4)
  int puntos;

  @HiveField(5)
  int estado; // Use the actual enum value (1 for ACTIVE, etc.)

  @HiveField(6)
  int periodicidad;

  @HiveField(7)
  Map<int, UserTaskInfo> users; // Map of user IDs to UserTaskInfo

  NormalTaskHive({
    required this.id,
    required this.cabecera,
    required this.cuerpo,
    required this.fecha,
    required this.puntos,
    required this.estado,
    required this.periodicidad,
    required this.users,
  });

  factory NormalTaskHive.fromJson(Map<String, dynamic> json) {
    final users = (json['users'] as Map<String, dynamic>).map((key, value) {
      return MapEntry(int.parse(key), UserTaskInfo.fromJson(value));
    });

    return NormalTaskHive(
      id: json['id'] ?? -1,
      cabecera: json['cabecera'] ?? '',
      cuerpo: json['cuerpo'] ?? '',
      fecha: DateTime.parse(json['fecha']),
      puntos: json['puntos'] ?? 0,
      estado: json['estado'] ?? 0,
      periodicidad: json['periodicidad'] ?? 0, // Default to none
      users: users,
    );
  }
}