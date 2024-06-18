import 'package:hive/hive.dart';
import 'package:prueba_adobe/adapters/user_task_info_adapter.dart';
part 'punctual_tasks_hive_adapter.g.dart';

@HiveType(typeId: 8)
class PunctualTaskHive extends HiveObject {
  @HiveField(0)
  int id;

  @HiveField(1)
  String cabecera;

  @HiveField(2)
  String cuerpo;

  @HiveField(3)
  DateTime fecha;

  @HiveField(4)
  DateTime fechaFin;

  @HiveField(5)
  int puntos;

  @HiveField(6)
  int estado; // Use the actual enum value (1 for ACTIVE, etc.)

  @HiveField(7)
  String ubicacion;

  @HiveField(8)
  Map<int, UserTaskInfo> users; // Map of user IDs to UserTaskInfo

  PunctualTaskHive({
    required this.id,
    required this.cabecera,
    required this.cuerpo,
    required this.fecha,
    required this.fechaFin,
    required this.puntos,
    required this.estado,
    required this.ubicacion,
    required this.users,
  });

  factory PunctualTaskHive.fromJson(Map<String, dynamic> json) {
    final users = (json['users'] as Map<String, dynamic>).map((key, value) {
      return MapEntry(int.parse(key), UserTaskInfo.fromJson(value));
    });

    return PunctualTaskHive(
      id: json['id'] ?? -1,
      cabecera: json['cabecera'] ?? '',
      cuerpo: json['cuerpo'] ?? '',
      fecha: DateTime.parse(json['fecha']),
      fechaFin: DateTime.parse(json['fecha_fin']),
      puntos: json['puntos'] ?? 0,
      estado: json['estado'] ?? 0,
      ubicacion: json['ubicacion'] ?? '',
      users: users,
    );
  }
}