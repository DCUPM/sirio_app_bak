import 'package:hive/hive.dart';
import 'package:prueba_adobe/adapters/user_task_info_adapter.dart';
part 'events_hive_adapter.g.dart';

@HiveType(typeId: 7)
class EventHive extends HiveObject {
  @HiveField(0)
  final int id;

  @HiveField(1)
  String cabecera;

  @HiveField(2)
  String cuerpo;

  @HiveField(3)
  DateTime fecha;

  @HiveField(4)
  DateTime fechaFin;

  @HiveField(5)
  int limiteIntegrantes;

  @HiveField(6)
  String ubicacion;

  @HiveField(7)
  int puntos;

  @HiveField(8)
  int estado; // Use the actual enum value (0 for INACTIVO, etc.)

  @HiveField(9)
  Map<int, UserTaskInfo> users; // Map of user IDs to UserTaskInfo

  EventHive({
    required this.id,
    required this.cabecera,
    required this.cuerpo,
    required this.fecha,
    required this.fechaFin,
    required this.limiteIntegrantes,
    required this.ubicacion,
    required this.puntos,
    required this.estado,
    required this.users,
  });

  factory EventHive.fromJson(Map<String, dynamic> json) {
    final users = (json['users'] as Map<String, dynamic>).map((key, value) {
      return MapEntry(int.parse(key), UserTaskInfo.fromJson(value));
    });

    return EventHive(
      id: json['id'] ?? 0,
      cabecera: json['cabecera'] ?? '',
      cuerpo: json['cuerpo'] ?? '',
      fecha: DateTime.parse(json['fecha']),
      fechaFin: DateTime.parse(json['fecha_fin']),
      limiteIntegrantes: json['limite_integrantes'] ?? 1, // Default to 1
      ubicacion: json['ubicacion'] ?? '',
      puntos: json['puntos'] ?? 0,
      estado: json['estado'] ?? 0, // Default to INACTIVO
      users: users,
    );
  }
}